"""Reduce verified local return evidence under the fixed DEV design rule."""

from dataclasses import dataclass

from . import perception_return_dev_design as design
from .perception_return_batch_coverage import BatchCoverage
from .perception_site_return import ReturnStatus


@dataclass(frozen=True, slots=True)
class RootBlockCoverage:
    root: str
    repeat: str
    units: tuple[str, str]
    labels: tuple[str, str]


@dataclass(frozen=True, slots=True)
class ReturnCoverageGate:
    allocation_sha256: str
    batch_sha256: str
    cells: tuple[RootBlockCoverage, ...]
    covered_roots: tuple[str, ...]
    disposition: str


def _label(row) -> str:
    result = row.return_result
    if row.evidence != "COVERAGE_VERIFIED":
        if row.evidence not in ("TERMINAL_NOT_VERIFIED", "COVERAGE_MISSING", "COVERAGE_INVALID"):
            raise ValueError("unrecognized coverage evidence")
        if result is not None:
            raise ValueError("unverified coverage cannot carry a return result")
        return row.evidence
    native = row.assigned.native
    if (not row.assigned.attempted or row.assigned.disposition != "SEALED_LOCAL_MATCH"
            or native is None or native.native_terminal not in ("DEAD", "CENSORED")
            or result is None or result.unit_id != row.assigned.unit):
        raise ValueError("a verified result requires matching assigned terminal evidence")
    if result.status is not ReturnStatus.OBSERVED:
        if result.water is not None or result.return_tick is not None:
            raise ValueError("no paid return cannot carry a water observation")
        return result.status.name
    if (result.opportunity is None or type(result.opportunity.last_water) is not bool
            or type(result.water) is not bool or type(result.return_tick) is not int
            or type(native.native_ticks) is not int
            or not result.opportunity.index_tick < result.return_tick <= native.native_ticks):
        raise ValueError("invalid observed return")
    if result.opportunity.last_water == result.water:
        return "OBSERVED_UNCHANGED"
    return "WET_TO_DRY" if result.opportunity.last_water else "DRY_TO_WET"


def assess_return_coverage(batch: BatchCoverage) -> ReturnCoverageGate:
    """Reduce only the output of the cold paid reader; do not authenticate it here.

    Each root is one geometry and flip interval. It needs both directions
    among its two assigned phases in *each* of the two execution blocks,
    at the same root. Missing/partial evidence prevents a complete disposition.
    A positive result is DEV opportunity only; it is not permission to launch
    anything or a result on paid refusal, prediction or adaptive value.
    """
    if type(batch) is not BatchCoverage or len(batch.execution_blocks) != len(design.REPEATS):
        raise ValueError("fixed DEV coverage batch required")
    roots = tuple(f"{g[0]}/b{interval}" for g in design.GEOMETRIES
                  for interval in design.BLOCKS)
    cells = []
    for repeat, block in zip(design.REPEATS, batch.execution_blocks, strict=True):
        expected = tuple((f"{repeat}/{root}/p{phase}", f"{root}/p{phase}", repeat)
                         for root in roots for phase in (0, 1))
        actual = tuple((r.assigned.unit, r.assigned.condition, r.assigned.repeat) for r in block)
        if actual != expected:
            raise ValueError("coverage roster or block assignment differs from design")
        for i, root in enumerate(roots):
            first, second = block[2*i:2*i+2]
            cells.append(RootBlockCoverage(root, repeat, (first.assigned.unit, second.assigned.unit),
                                           (_label(first), _label(second))))
    covered = tuple(root for root in roots if all(
        set(cell.labels) == {"WET_TO_DRY", "DRY_TO_WET"}
        for cell in cells if cell.root == root))
    incomplete = {"TERMINAL_NOT_VERIFIED", "COVERAGE_MISSING",
                  "COVERAGE_INVALID", "INCOMPLETE_EVIDENCE"}
    if any(label in incomplete for cell in cells for label in cell.labels):
        disposition = "INCOMPLETE_DEV_COVERAGE"
    else:
        disposition = "DEV_COVERAGE_MET" if covered else "DEV_COVERAGE_NOT_MET"
    return ReturnCoverageGate(batch.allocation_sha256, batch.batch_sha256,
                              tuple(cells), covered, disposition)
