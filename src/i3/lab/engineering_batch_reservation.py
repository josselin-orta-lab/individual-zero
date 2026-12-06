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
_ATTEMPT_SQL = (
    "CREATE TABLE attempts (birth_index INTEGER PRIMARY KEY REFERENCES members(birth_index), "
    "batch_sha256 TEXT NOT NULL REFERENCES batches(sha256), identity TEXT NOT NULL)"
)
_ATTEMPT_TABLES = {**_TABLES, "attempts": _ATTEMPT_SQL}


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


def _schema(conn: sqlite3.Connection, *, create: bool) -> bool:
    app_id = conn.execute("PRAGMA application_id").fetchone()[0]
    version = conn.execute("PRAGMA user_version").fetchone()[0]
    existing = dict(conn.execute(
        "SELECT name,sql FROM sqlite_master WHERE sql IS NOT NULL"))
    if create and app_id == 0 and version == 0 and not existing:
        conn.execute(f"PRAGMA application_id={_APP_ID}")
        for sql in _TABLES.values():
            conn.execute(sql)
        return False
    if app_id != _APP_ID or (version, existing) not in ((0, _TABLES), (1, _ATTEMPT_TABLES)):
        raise PermissionError("unexpected DEV registry schema")
    return version == 1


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


def _read_batch(conn: sqlite3.Connection, expected_batch_sha256: str) -> dict:
    row = conn.execute("SELECT payload FROM batches WHERE sha256=?",
                       (expected_batch_sha256,)).fetchone()
    if row is None:
        raise PermissionError("no such committed DEV batch")
    try:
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
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        raise PermissionError("DEV batch registry invalid or corrupt") from exc


def _existing_path(directory: Path) -> Path:
    path = _db(directory)
    if not path.is_file():
        raise PermissionError("no DEV batch registry")
    return path


def inspect_batch(directory: Path, expected_batch_sha256: str) -> dict:
    """Read an existing commitment and all member keys in one snapshot."""
    _hash(expected_batch_sha256)
    path = _existing_path(directory)
    try:
        with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
            conn.execute("BEGIN")
            _schema(conn, create=False)
            return _read_batch(conn, expected_batch_sha256)
    except sqlite3.DatabaseError as exc:
        raise PermissionError("DEV batch registry invalid or corrupt") from exc


def _attempted(conn: sqlite3.Connection, batch: str, data: dict,
               *, table_exists: bool) -> tuple[int, ...]:
    if not table_exists:
        return ()
    expected = {r["birth_index"]: r["identity_sha256"] for r in data["claims"]}
    rows = conn.execute(
        "SELECT a.birth_index,a.identity,a.batch_sha256 FROM attempts a "
        "LEFT JOIN members m ON m.birth_index=a.birth_index "
        "WHERE a.batch_sha256=? OR m.batch_sha256=? ORDER BY a.birth_index", (batch, batch))
    result = []
    for index, identity, recorded_batch in rows:
        if index not in expected or expected[index] != identity or recorded_batch != batch:
            raise PermissionError("DEV attempt registry invalid or corrupt")
        result.append(index)
    return tuple(result)


def inspect_batch_attempts(directory: Path, expected_batch_sha256: str) -> tuple[int, ...]:
    """Report burned slots, not whether a separate native birth ever occurred."""
    batch = _hash(expected_batch_sha256)
    path = _existing_path(directory)
    try:
        with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
            conn.execute("BEGIN")
            table_exists = _schema(conn, create=False)
            return _attempted(conn, batch, _read_batch(conn, batch), table_exists=table_exists)
    except sqlite3.DatabaseError as exc:
        raise PermissionError("DEV attempt registry invalid or corrupt") from exc


def consume_batch_attempt(directory: Path, *, expected_batch_sha256: str,
                          claim: Reservation) -> None:
    """Burn one committed slot before any native call, with no reset or retry.

    A successful return is only local exclusion. A crash or uncertain outcome,
    including after this commit but before the native call, burns the slot:
    inspect both stores for evidence; never infer permission from missing birth
    output. Local storage must be retained, not restored to an earlier copy.
    """
    batch = _hash(expected_batch_sha256)
    if type(claim) is not Reservation:
        raise ValueError("exact native claim required")
    # Refuse to create an absent registry, even if it disappears before connect.
    path = _existing_path(directory)
    try:
        with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=rw", uri=True,
                                     isolation_level=None, timeout=5)) as conn:
            conn.execute("PRAGMA foreign_keys=ON")
            conn.execute("PRAGMA synchronous=FULL")
            conn.execute("BEGIN IMMEDIATE")
            table_exists = _schema(conn, create=False)
            data = _read_batch(conn, batch)
            if {**claim.payload(), "identity_sha256": claim.identity_sha256} not in data["claims"]:
                raise PermissionError("claim is not a member of the committed DEV batch")
            if claim.birth_index in _attempted(conn, batch, data, table_exists=table_exists):
                raise PermissionError("DEV attempt already consumed; no retry")
            if not table_exists:
                conn.execute(_ATTEMPT_SQL)
                conn.execute("PRAGMA user_version=1")
            conn.execute("INSERT INTO attempts VALUES (?, ?, ?)",
                         (claim.birth_index, batch, claim.identity_sha256))
            conn.execute("COMMIT")
    except sqlite3.DatabaseError as exc:
        raise PermissionError("DEV attempt registry storage failure; no retry on ambiguity") from exc
