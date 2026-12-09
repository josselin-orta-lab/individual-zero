"""Read all declared DEV batch and native reservations without admission.

A committed member occupies its index and seed even without a native receipt
or an attempt. A burned attempt is not evidence that a World was created.
Separate snapshots of quiescent stores do not prove global completeness.
"""

import argparse
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import sqlite3

from i3.lab import engineering_batch_reservation as batch
from i3.runtime import birth_reservation as native
from tools.i3_native_reservation_scope import canonical, collect_scope, STORE_ID

SCHEMA = "i3-dev-reservation-inventory/v1"


def inspect_batches(directory):
    """Verify every batch, member and attempt in one read-only transaction.

    Reuse the generation-owned validators rather than interpreting a second
    reservation format. The global checks also reject rows without a batch.
    """
    path = batch._existing_path(Path(directory))
    try:
        with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
            conn.execute("BEGIN")
            has_attempts = batch._schema(conn, create=False)
            if conn.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                raise PermissionError("DEV registry integrity failure")
            if conn.execute("PRAGMA foreign_key_check").fetchone() is not None:
                raise PermissionError("DEV registry orphan row")
            results = []
            for (key,) in conn.execute("SELECT sha256 FROM batches ORDER BY sha256"):
                batch._hash(key)
                data = batch._read_batch(conn, key)
                attempted = batch._attempted(conn, key, data, table_exists=has_attempts)
                results.append({"batch_sha256": key, "commitment": data,
                                "attempted_indices": list(attempted)})
            count = conn.execute("SELECT COUNT(*) FROM members").fetchone()[0]
            if count != sum(len(r["commitment"]["claims"]) for r in results):
                raise PermissionError("DEV registry incomplete membership")
            if has_attempts:
                count = conn.execute("SELECT COUNT(*) FROM attempts").fetchone()[0]
                if count != sum(len(r["attempted_indices"]) for r in results):
                    raise PermissionError("DEV registry incomplete attempts")
            return {"attempt_table_present": has_attempts, "batches": results}
    except (sqlite3.DatabaseError, KeyError, TypeError, ValueError, AttributeError) as exc:
        raise PermissionError("DEV registry invalid or corrupt") from exc


def collect_inventory(*, native_stores=(), batch_stores=()):
    """Read explicitly declared stores, preserving store-level provenance."""
    native_stores = tuple((name, Path(path)) for name, path in native_stores)
    batch_stores = tuple((name, Path(path)) for name, path in batch_stores)
    entries = ([("NATIVE", name, path, native.DB_NAME) for name, path in native_stores]
               + [("DEV_BATCH", name, path, batch._DB) for name, path in batch_stores])
    names = [name for _, name, _, _ in entries]
    if (not names or any(type(n) is not str or not STORE_ID.fullmatch(n) for n in names)
            or len(set(names)) != len(names)):
        raise ValueError("nonempty scope with distinct valid store IDs required")
    files = set()
    for kind, name, directory, filename in entries:
        db = directory / filename
        if directory.is_symlink() or db.is_symlink() or not db.is_file():
            raise PermissionError(f"{kind} store {name}: existing non-symlink database required")
        stat = db.stat()
        key = (stat.st_dev, stat.st_ino)
        if key in files:
            raise PermissionError("same local database listed twice")
        files.add(key)

    native_scope = collect_scope(native_stores) if native_stores else None
    batch_rows = []
    occupations = []
    if native_scope is not None:
        for s in native_scope["stores"]:
            occupations.extend({"store_id": s["store_id"], "kind": "NATIVE",
                                "birth_index": r["birth_index"], "life_seed": r["life_seed"],
                                "identity_sha256": r["identity_sha256"],
                                "batch_sha256": None, "attempt_recorded": None}
                               for r in s["receipts"])
    for name, path in sorted(batch_stores):
        try:
            snapshot = inspect_batches(path)
        except (OSError, ValueError, TypeError) as exc:
            raise PermissionError(f"DEV_BATCH store {name}: {exc}") from exc
        batch_rows.append({"store_id": name, "snapshot": snapshot,
                           "snapshot_sha256": sha256(canonical(snapshot)).hexdigest()})
        for b in snapshot["batches"]:
            attempts = set(b["attempted_indices"])
            occupations.extend({"store_id": name, "kind": "DEV_BATCH",
                                "birth_index": c["birth_index"], "life_seed": c["life_seed"],
                                "identity_sha256": c["identity_sha256"],
                                "batch_sha256": b["batch_sha256"],
                                "attempt_recorded": c["birth_index"] in attempts}
                               for c in b["commitment"]["claims"])
    report = {"schema": SCHEMA, "scope_origin": "OPERATOR_DECLARED",
              "inventory_coverage": "NOT_ESTABLISHED",
              "atomic_cross_store_snapshot": False,
              "native_scope": native_scope, "batch_stores": batch_rows,
              "batch_reader_sha256": sha256(Path(batch.__file__).read_bytes()).hexdigest(),
              "occupations": occupations,
              "birth_indices": sorted({r["birth_index"] for r in occupations}),
              "life_seeds": sorted({r["life_seed"] for r in occupations})}
    return {**report, "inventory_sha256": sha256(canonical(report)).hexdigest()}


def compare_inventory(allocation_payload, *, native_stores=(), batch_stores=()):
    """Use exact V2 bytes; retain all matching occupations, never authorize."""
    from i3.lab.perception_return_dev_allocation import compare_known_allocations

    inventory = collect_inventory(native_stores=native_stores, batch_stores=batch_stores)
    comparison = compare_known_allocations(
        allocation_payload, occupied_indices=frozenset(inventory["birth_indices"]),
        occupied_life_seeds=frozenset(inventory["life_seeds"]))
    claims = {r["unit"]: r["claim"] for r in json.loads(allocation_payload)["units"]}
    conflicts = [{"unit": unit, "field": field, "occupation": r}
                 for unit, field in comparison["conflicts"]
                 for r in inventory["occupations"] if r[field] == claims[unit][field]]
    return {"inventory": inventory, "comparison": comparison,
            "conflict_occupations": conflicts, "allocation_disjunction": "NOT_ESTABLISHED"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native", action="append", default=[], metavar="ID=DIRECTORY")
    parser.add_argument("--batch", action="append", default=[], metavar="ID=DIRECTORY")
    parser.add_argument("--allocation", type=Path, help="exact source-locked V2 allocation bytes")
    args = parser.parse_args(argv)
    def parse(items):
        if any("=" not in x or not x.split("=", 1)[1] for x in items):
            parser.error("stores require ID=DIRECTORY")
        return [x.split("=", 1) for x in items]

    kw = {"native_stores": parse(args.native), "batch_stores": parse(args.batch)}
    if not any(kw.values()):
        parser.error("at least one declared store is required")
    result = (compare_inventory(args.allocation.read_bytes(), **kw) if args.allocation
              else collect_inventory(**kw))
    print(canonical(result).decode("utf-8"))


if __name__ == "__main__":
    main()
