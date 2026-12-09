"""Read explicitly named, quiescent I3 reservation stores without admission.

The caller declares the scope. Separate local SQLite snapshots are neither an
atomic global inventory nor proof of administrative independence or freshness.
"""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re

from i3.runtime import birth_reservation as native

SCHEMA = "i3-native-reservation-scope/v1"
STORE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}\Z")


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def collect_scope(stores):
    """Preserve every verified receipt with its operator-declared store ID.

    Reject missing/corrupt stores and local aliases instead of publishing a
    partial inventory. Copies in different files remain separate observations.
    No path, reservation, birth or new database is written by this tool.
    """
    stores = tuple((name, Path(path)) for name, path in stores)
    names = [name for name, _ in stores]
    if (not names or any(type(n) is not str or not STORE_ID.fullmatch(n)
                         for n in names) or len(set(names)) != len(names)):
        raise ValueError("nonempty scope with distinct valid store IDs required")

    rows = []
    physical_files = set()
    for name, directory in sorted(stores):
        database = directory / native.DB_NAME
        try:
            if directory.is_symlink() or database.is_symlink() or not database.is_file():
                raise PermissionError("existing non-symlink database required")
            info = database.stat()
            identity = (info.st_dev, info.st_ino)
            if identity in physical_files:
                raise PermissionError("same local database listed twice")
            physical_files.add(identity)
            receipts = list(native.inspect_local_inventory(directory))
        except (OSError, ValueError, TypeError) as exc:
            raise PermissionError(f"store {name}: {exc}") from exc
        rows.append({"store_id": name, "receipt_count": len(receipts),
                     "receipts_sha256": sha256(canonical(receipts)).hexdigest(),
                     "receipts": receipts})

    report = {"schema": SCHEMA, "scope_origin": "OPERATOR_DECLARED",
              "inventory_coverage": "NOT_ESTABLISHED",
              "atomic_cross_store_snapshot": False, "stores": rows,
              "birth_indices": sorted({r["birth_index"] for s in rows for r in s["receipts"]}),
              "life_seeds": sorted({r["life_seed"] for s in rows for r in s["receipts"]}),
              "receipt_reader_sha256": sha256(Path(native.__file__).read_bytes()).hexdigest()}
    return {**report, "scope_sha256": sha256(canonical(report)).hexdigest()}


def compare_scope(stores, allocation_payload):
    """Compare exact current V2 candidate bytes, without claiming disjunction."""
    from i3.lab.perception_return_dev_allocation import compare_known_allocations

    scope = collect_scope(stores)
    comparison = compare_known_allocations(
        allocation_payload, occupied_indices=frozenset(scope["birth_indices"]),
        occupied_life_seeds=frozenset(scope["life_seeds"]))
    claims = {r["unit"]: r["claim"] for r in json.loads(allocation_payload)["units"]}
    conflicts = [{"unit": unit, "field": field, "store_id": s["store_id"],
                  "receipt_identity_sha256": r["identity_sha256"]}
                 for unit, field in comparison["conflicts"]
                 for s in scope["stores"] for r in s["receipts"]
                 if r[field] == claims[unit][field]]
    return {"scope": scope, "comparison": comparison, "conflict_receipts": conflicts,
            "allocation_disjunction": "NOT_ESTABLISHED"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--store", action="append", required=True, metavar="ID=DIRECTORY")
    parser.add_argument("--allocation", type=Path, help="exact V2 allocation bytes (optional)")
    args = parser.parse_args(argv)
    if any("=" not in item or not item.split("=", 1)[1] for item in args.store):
        parser.error("--store requires ID=DIRECTORY")
    stores = [item.split("=", 1) for item in args.store]
    report = (compare_scope(stores, args.allocation.read_bytes()) if args.allocation
              else collect_scope(stores))
    print(canonical(report).decode("utf-8"))


if __name__ == "__main__":
    main()
