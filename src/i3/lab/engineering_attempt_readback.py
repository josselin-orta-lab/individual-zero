"""Cold reconciliation of explicitly supplied, quiescent local DEV stores."""

from dataclasses import dataclass
from pathlib import Path
import re

from i3.runtime import birth_reservation as birth
from i3.runtime import engineering_step_ledger as ledger

from .engineering_batch_reservation import inspect_batch, inspect_batch_attempts

_HEX = re.compile(r"[0-9a-f]{64}")


@dataclass(frozen=True, slots=True)
class LocalAttemptReadback:
    disposition: str
    native_ticks: int | None = None
    local_head_sha256: str | None = None
    native_terminal: str | None = None


def _exists(directory: Path, name: str) -> bool:
    path = directory / name
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise PermissionError("foreign native evidence path")
    return path.is_file()


def read_local_attempt(batch_directory: Path, unit_directory: Path, *,
                       expected_batch_sha256: str, claim: birth.Reservation,
                       planned_horizon: int,
                       expected_terminal_head: str | None = None) -> LocalAttemptReadback:
    """Bind the frozen claim to proof in stopped stores; never admit a retry.

    No cross-store snapshot, active writer support, independent attestation or
    perception coverage is implied. Supply the actual assigned unit directory;
    absence here does not establish absence elsewhere. A PREPARED motor or
    corrupt journal fails closed through the normal native inspector.
    """
    if type(claim) is not birth.Reservation:
        raise TypeError("exact native claim required")
    if type(planned_horizon) is not int or not 1 <= planned_horizon <= 100:
        raise ValueError("fixed native horizon must be 1..100")
    if expected_terminal_head is not None and (
            type(expected_terminal_head) is not str or not _HEX.fullmatch(expected_terminal_head)):
        raise ValueError("lowercase terminal SHA-256 required")
    unit = Path(unit_directory)
    if unit.is_symlink() or not unit.is_dir():
        raise PermissionError("existing isolated unit directory required")

    data = inspect_batch(batch_directory, expected_batch_sha256)
    if {**claim.payload(), "identity_sha256": claim.identity_sha256} not in data["claims"]:
        raise PermissionError("claim is not a member of the committed DEV batch")
    attempted = claim.birth_index in inspect_batch_attempts(batch_directory, expected_batch_sha256)
    receipts = birth.inspect_local_inventory(unit) if _exists(unit, birth.DB_NAME) else ()
    has_ledger = _exists(unit, ledger.DB_NAME)
    expected_receipt = {**claim.payload(), "identity_sha256": claim.identity_sha256,
                        "status": "RESERVED_NOT_BORN", "durable_m11": False,
                        "scientific_world_authorized": False}
    if receipts and receipts != (expected_receipt,):
        raise PermissionError("native unit directory does not bind exactly one matching claim")
    if not attempted and (receipts or has_ledger):
        raise PermissionError("native evidence without a consumed DEV attempt")
    if has_ledger and not receipts:
        raise PermissionError("native ledger without its reservation")
    if not receipts:
        result = LocalAttemptReadback("ATTEMPT_ONLY" if attempted else "NO_ATTEMPT_OBSERVED")
    elif not has_ledger:
        result = LocalAttemptReadback("NATIVE_RESERVED_NO_LEDGER")
    else:
        view = ledger.inspect(unit, claim)
        if view["horizon"] != planned_horizon:
            raise PermissionError("native horizon differs from assigned horizon")
        terminal = view["terminal"]
        result = LocalAttemptReadback(
            "NATIVE_OPEN" if terminal == "OPEN" else "SEALED_LOCAL_UNATTESTED",
            view["sequence"], view["head_sha256"], terminal,
        )
    if expected_terminal_head is not None:
        if result.native_terminal not in ("DEAD", "CENSORED") or (
                result.local_head_sha256 != expected_terminal_head):
            raise PermissionError("expected terminal head not verified")
        return LocalAttemptReadback("SEALED_LOCAL_MATCH", result.native_ticks,
                                    result.local_head_sha256, result.native_terminal)
    return result
