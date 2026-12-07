"""Cold DEV return-batch accounting; terminal evidence is not perception."""

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path

from i3.runtime.birth_reservation import Reservation, make_reservation
from i3.runtime.provenance import canonical

from . import perception_return_dev_allocation as v2
from . import perception_return_dev_design as v1
from .engineering_attempt_readback import LocalAttemptReadback, read_local_attempt
from .engineering_batch_reservation import inspect_batch, inspect_batch_attempts


@dataclass(frozen=True, slots=True)
class AssignedUnit:
    unit: str
    condition: str
    repeat: str
    claim: Reservation
    attempted: bool
    disposition: str
    native: LocalAttemptReadback | None


@dataclass(frozen=True, slots=True)
class ReturnBatchReadback:
    allocation_sha256: str
    batch_sha256: str
    execution_blocks: tuple[tuple[AssignedUnit, ...], ...]


def _assigned(allocation: bytes, expected_sha: str) -> tuple:
    if type(allocation) is not bytes or sha256(allocation).hexdigest() != expected_sha:
        raise ValueError("expected exact frozen allocation bytes")
    data = json.loads(allocation)
    plan = v1.manifest()
    if sha256((canonical(plan) + "\n").encode("utf-8")).hexdigest() != v2.DESIGN_SHA256:
        raise ValueError("the immutable v1 design differs")
    worlds = {row["id"]: row["world_sha256"] for row in plan["conditions"]}
    try:
        roster = []
        rows = data["units"]
        fields = ("birth_index", "life_seed", "source_sha256", "world_sha256", "genome_sha256")
        for rule, row in zip(plan["units"], rows, strict=True):
            repeat, condition = rule["repeat"], rule["condition"]
            label = f"{repeat}/{condition}"
            c = make_reservation(**{key: row["claim"][key] for key in fields})
            if (c.source_sha256 != data["source_sha256"]
                    or c.world_sha256 != worlds[condition]
                    or c.genome_sha256 != plan["genome_sha256"]
                    or c.birth_index != v2._candidate("native-index", label)
                    or c.life_seed != v2._candidate("life-seed", label)):
                raise ValueError("claim differs from frozen allocation design")
            roster.append((label, condition, repeat, c))
        expected = {"schema": v2.SCHEMA, "status": "UNRESERVED_CANDIDATES_ONLY",
                    "v1_design_sha256": v2.DESIGN_SHA256, "source_sha256": data["source_sha256"],
                    "horizon": plan["horizon"], "coverage_rule": plan["coverage_rule"],
                    "units": [{"unit": label, "condition": condition, "repeat": repeat,
                               "claim": c.payload(), "identity_sha256": c.identity_sha256}
                              for label, condition, repeat, c in roster]}
        if allocation != (canonical(expected) + "\n").encode("ascii"):
            raise ValueError("allocation has unexpected fields or representation")
    except (ValueError, KeyError, TypeError) as exc:
        raise ValueError("invalid frozen return allocation") from exc
    return tuple(roster)


def read_return_batch(batch_directory: Path, *, allocation: bytes, expected_allocation_sha256: str,
                      expected_batch_sha256: str, unit_directories: dict[str, Path],
                      expected_terminal_heads: dict[str, str]) -> ReturnBatchReadback:
    """Read stopped, isolated stores. Missing/invalid unit evidence stays assigned.

    The caller supplies immutable pre-exposure allocation bytes, an expected
    batch digest and, where available, detached expected heads. This does not
    verify custody of those heads, provide a cross-store snapshot, or authorize
    any execution. A broken batch binding invalidates the report as a whole.
    """
    roster = _assigned(allocation, expected_allocation_sha256)
    db = inspect_batch(batch_directory, expected_batch_sha256)
    if db["allocation_sha256"] != expected_allocation_sha256 or db["claims"] != [
            {**c.payload(), "identity_sha256": c.identity_sha256} for _, _, _, c in roster]:
        raise PermissionError("batch does not bind the full ordered allocation")
    attempts = set(inspect_batch_attempts(batch_directory, expected_batch_sha256))
    labels = {unit for unit, _, _, _ in roster}
    if set(unit_directories) - labels or set(expected_terminal_heads) - labels:
        raise ValueError("evidence key outside the assigned roster")
    dirs = {unit: Path(path) for unit, path in unit_directories.items()}
    roots = {Path(batch_directory).resolve()}
    for path in dirs.values():
        if path.is_symlink():
            continue  # The per-slot native reader classifies this as invalid.
        try:
            root = path.resolve()
        except (OSError, RuntimeError):
            continue  # No usable local proof at this path.
        if root in roots:
            raise ValueError("one isolated evidence directory per assigned slot")
        roots.add(root)

    rows = []
    for unit, condition, repeat, claim in roster:
        attempted = claim.birth_index in attempts
        path, native = dirs.get(unit), None
        try:
            if path is None:
                raise FileNotFoundError
            path.lstat()  # A dangling symlink is invalid, not missing.
        except FileNotFoundError:
            disposition = "UNIT_EVIDENCE_MISSING"
        except OSError:
            disposition = "UNIT_EVIDENCE_INVALID"
        else:
            try:
                native = read_local_attempt(batch_directory, path,
                                            expected_batch_sha256=expected_batch_sha256,
                                            claim=claim, planned_horizon=v1.HORIZON,
                                            expected_terminal_head=expected_terminal_heads.get(unit))
                disposition = native.disposition
            except (OSError, ValueError):
                disposition = "UNIT_EVIDENCE_INVALID"
        rows.append(AssignedUnit(unit, condition, repeat, claim, attempted, disposition, native))
    return ReturnBatchReadback(expected_allocation_sha256, expected_batch_sha256,
                               tuple(tuple(row for row in rows if row.repeat == repeat)
                                     for repeat in v1.REPEATS))
