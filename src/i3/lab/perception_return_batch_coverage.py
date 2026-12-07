"""Combine terminal and paid return evidence without reducing the DEV roster."""

from dataclasses import dataclass
from pathlib import Path

from . import perception_return_dev_design as design
from .perception_coverage_ledger import read_site_coverage
from .perception_frame_envelope import CommittedTick
from .perception_return_batch_readback import AssignedUnit, read_return_batch
from .perception_site_return import SiteReturn


@dataclass(frozen=True, slots=True)
class DetachedCoverage:
    rows: tuple[CommittedTick, ...]
    partial: bool
    expected_digest: str


@dataclass(frozen=True, slots=True)
class UnitCoverage:
    assigned: AssignedUnit
    evidence: str
    return_result: SiteReturn | None = None


@dataclass(frozen=True, slots=True)
class BatchCoverage:
    allocation_sha256: str
    batch_sha256: str
    execution_blocks: tuple[tuple[UnitCoverage, ...], ...]


def read_return_batch_coverage(
    batch_directory: Path, *, allocation: bytes, expected_allocation_sha256: str,
    expected_batch_sha256: str, unit_directories: dict[str, Path],
    expected_terminal_heads: dict[str, str], detached: dict[str, DetachedCoverage],
) -> BatchCoverage:
    """Check separately retained terminal heads and envelope digests in stopped stores.

    Return the authenticated local labels, not an aggregated claim about all
    units. Independent custody of expected digests is required of the caller;
    the reader makes no claim of external attestation, neutrality or admission.
    A verified terminal event is not itself a perception. No path starts a life.
    The detached envelope manifest identifier is the frozen allocation SHA-256.
    """
    batch = read_return_batch(
        batch_directory, allocation=allocation,
        expected_allocation_sha256=expected_allocation_sha256,
        expected_batch_sha256=expected_batch_sha256,
        unit_directories=unit_directories, expected_terminal_heads=expected_terminal_heads,
    )
    if set(detached) - {row.unit for block in batch.execution_blocks for row in block}:
        raise ValueError("coverage key outside the assigned roster")

    def read(row: AssignedUnit) -> UnitCoverage:
        if row.disposition != "SEALED_LOCAL_MATCH":
            return UnitCoverage(row, "TERMINAL_NOT_VERIFIED")
        if row.unit not in detached:
            return UnitCoverage(row, "COVERAGE_MISSING")
        proof = detached[row.unit]
        if type(proof) is not DetachedCoverage:
            return UnitCoverage(row, "COVERAGE_INVALID")
        try:
            result = read_site_coverage(
                unit_directories[row.unit], row.claim, planned_horizon=design.HORIZON,
                unit_id=row.unit, manifest_id=batch.allocation_sha256, rows=proof.rows,
                partial=proof.partial, expected_digest=proof.expected_digest,
                expected_native_head=expected_terminal_heads[row.unit],
            )
            if (result.native_terminal, result.native_ticks) != (
                    row.native.native_terminal, row.native.native_ticks):
                raise ValueError("coverage and terminal readback states differ")
        except (OSError, ValueError, TypeError):
            return UnitCoverage(row, "COVERAGE_INVALID")
        return UnitCoverage(row, "COVERAGE_VERIFIED", result.return_result)

    return BatchCoverage(batch.allocation_sha256, batch.batch_sha256,
                         tuple(tuple(read(row) for row in block)
                               for block in batch.execution_blocks))
