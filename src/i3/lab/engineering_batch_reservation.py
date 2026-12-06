"""Local DEV batch exclusion, not native birth permission or M11 authority."""

from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import re
import sqlite3

from i3.runtime.birth_reservation import Reservation, make_reservation
from i3.runtime.provenance import canonical

_SCHEMA = "i3-local-dev-batch-reservation/v1"
_APP_ID = 0x49334252
_DB = "i3_dev_batch_reservations.sqlite3"
_HEX = re.compile(r"[0-9a-f]{64}")
_TABLES = {
    "batches": "CREATE TABLE batches (sha256 TEXT PRIMARY KEY NOT NULL, payload TEXT NOT NULL)",
    "members": ("CREATE TABLE members (birth_index INTEGER PRIMARY KEY, life_seed INTEGER UNIQUE NOT NULL, "
                "identity TEXT UNIQUE NOT NULL, batch_sha256 TEXT NOT NULL REFERENCES batches(sha256))"),
}


def _hash(value: str) -> str:
    if type(value) is not str or not _HEX.fullmatch(value):
        raise ValueError("lowercase SHA-256 required")
    return value


def _db(directory: Path) -> Path:
    directory = Path(directory)
    path = directory / _DB
    if (directory.is_symlink() or not directory.is_dir() or path.is_symlink()
            or (path.exists() and not path.is_file())):
        raise PermissionError("regular DEV registry path required")
    return path


def _schema(conn: sqlite3.Connection, *, create: bool) -> None:
    app_id = conn.execute("PRAGMA application_id").fetchone()[0]
    existing = dict(conn.execute(
        "SELECT name,sql FROM sqlite_master WHERE sql IS NOT NULL"))
    if create and app_id == 0 and not existing:
        conn.execute(f"PRAGMA application_id={_APP_ID}")
        for sql in _TABLES.values():
            conn.execute(sql)
    elif app_id != _APP_ID or existing != _TABLES:
        raise PermissionError("unexpected DEV registry schema")


def batch_bytes(claims: tuple[Reservation, ...], *, allocation_sha256: str,
                inventory_sha256: str) -> bytes:
    """Canonical commitment; caller must independently retain its digest.

    The allocation and inventory hashes identify externally checked evidence.
    Passing a hash here does not establish that the inventory was exhaustive.
    """
    if type(claims) is not tuple or not 1 <= len(claims) <= 16:
        raise ValueError("one immutable engineering batch of at most 16 slots required")
    for c in claims:
        if type(c) is not Reservation or c != make_reservation(
                birth_index=c.birth_index, life_seed=c.life_seed, source_sha256=c.source_sha256,
                world_sha256=c.world_sha256, genome_sha256=c.genome_sha256):
            raise ValueError("exact native claim required")
        if c.life_seed >= 2**63:
            raise ValueError("signed-63-bit seed required for DEV batch")
    for field in ("birth_index", "life_seed", "identity_sha256"):
        if len({getattr(c, field) for c in claims}) != len(claims):
            raise ValueError("duplicate native allocation in batch")
    if len({c.source_sha256 for c in claims}) != 1:
        raise ValueError("batch must bind one source")
    return canonical({"schema": _SCHEMA, "allocation_sha256": _hash(allocation_sha256),
                      "inventory_sha256": _hash(inventory_sha256),
                      "claims": [{**c.payload(), "identity_sha256": c.identity_sha256}
                                 for c in claims]}).encode("ascii")


def reserve_batch(directory: Path, claims: tuple[Reservation, ...], *,
                  allocation_sha256: str, inventory_sha256: str,
                  expected_batch_sha256: str) -> str:
    """Consume only the local DEV batch, with no birth, retry, or resume path."""
    payload = batch_bytes(claims, allocation_sha256=allocation_sha256,
                          inventory_sha256=inventory_sha256)
    if sha256(payload).hexdigest() != _hash(expected_batch_sha256):
        raise ValueError("batch differs from the frozen digest")
    try:
        with closing(sqlite3.connect(_db(directory), isolation_level=None, timeout=5)) as conn:
            conn.execute("PRAGMA foreign_keys=ON")
            conn.execute("PRAGMA synchronous=FULL")
            conn.execute("BEGIN IMMEDIATE")
            try:
                _schema(conn, create=True)
                conn.execute("INSERT INTO batches VALUES (?, ?)",
                             (expected_batch_sha256, payload.decode("ascii")))
                for c in claims:
                    conn.execute("INSERT INTO members VALUES (?, ?, ?, ?)",
                                 (c.birth_index, c.life_seed, c.identity_sha256,
                                  expected_batch_sha256))
                conn.execute("COMMIT")
            except BaseException:
                conn.execute("ROLLBACK")
                raise
    except sqlite3.IntegrityError as exc:
        raise PermissionError("batch, birth index or life seed already consumed") from exc
    except sqlite3.DatabaseError as exc:
        raise PermissionError("DEV batch registry storage failure") from exc
    return expected_batch_sha256


def inspect_batch(directory: Path, expected_batch_sha256: str) -> dict:
    """Read an existing commitment and all member keys in one snapshot."""
    _hash(expected_batch_sha256)
    path = _db(directory)
    if not path.is_file():
        raise PermissionError("no DEV batch registry")
    try:
        with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
            conn.execute("BEGIN")
            _schema(conn, create=False)
            row = conn.execute("SELECT payload FROM batches WHERE sha256=?",
                               (expected_batch_sha256,)).fetchone()
            if row is None:
                raise PermissionError("no such committed DEV batch")
            raw = row[0].encode("ascii")
            if sha256(raw).hexdigest() != expected_batch_sha256:
                raise ValueError("batch digest mismatch")
            data = json.loads(raw)
            fields = ("birth_index", "life_seed", "source_sha256", "world_sha256", "genome_sha256")
            claims = tuple(make_reservation(**{k: row[k] for k in fields}) for row in data["claims"])
            if raw != batch_bytes(claims, allocation_sha256=data["allocation_sha256"],
                                  inventory_sha256=data["inventory_sha256"]):
                raise ValueError("batch claim mismatch")
            observed = set(conn.execute(
                "SELECT birth_index,life_seed,identity FROM members WHERE batch_sha256=?",
                (expected_batch_sha256,)))
            expected = {(c.birth_index, c.life_seed, c.identity_sha256) for c in claims}
            if observed != expected:
                raise ValueError("incomplete or different batch membership")
            return data
    except (sqlite3.DatabaseError, KeyError, TypeError, ValueError, AttributeError) as exc:
        raise PermissionError("DEV batch registry invalid or corrupt") from exc
