"""Read-only admission of settled local DEV coverage; never executes a life."""
from dataclasses import dataclass
from pathlib import Path

from i3.runtime.birth_reservation import Reservation
from i3.runtime.engineering_step_ledger import inspect

from .perception_frame_envelope import CommittedTick
from .perception_frame_evidence import CHANNELS, SettledPerceptionFrame
from .perception_site_return import SiteReturn, classify_site_return


@dataclass(frozen=True, slots=True)
class LedgerSiteCoverage:
    native_terminal: str
    native_ticks: int
    return_result: SiteReturn


def read_site_coverage(directory: Path, claim: Reservation, *, planned_horizon: int,
                       unit_id: str, manifest_id: str, rows: tuple[CommittedTick, ...],
                       partial: bool, expected_digest: str,
                       expected_native_head: str | None = None) -> LedgerSiteCoverage:
    """Bind the detached record to a single verified terminal ledger snapshot.

    Read inputs from the frozen unit assignment and the separately recorded
    envelope digest. A local chain is not independent M11 or physical evidence.
    An open or uncertain unit cannot be counted as no return; the batch caller
    must retain those units (and missing evidence) in its own denominator.
    """
    if type(planned_horizon) is not int or not 1 <= planned_horizon <= 400:
        raise ValueError("fixed DEV horizon must be 1..400")
    view = inspect(directory, claim)
    if view["horizon"] != planned_horizon:
        raise ValueError("native horizon differs from assigned horizon")
    if expected_native_head is not None and view["head_sha256"] != expected_native_head:
        raise ValueError("coverage and terminal readback heads differ")
    terminal = view["terminal"]
    if terminal not in ("DEAD", "CENSORED"):
        raise ValueError("native coverage requires a terminal sealed unit")

    result = classify_site_return(
        unit_id=unit_id, manifest_id=manifest_id, native_head=view["head_sha256"],
        expected_steps=tuple(event["head"] for event in view["events"]),
        rows=rows, partial=partial, expected_digest=expected_digest,
    )
    for row, event in zip(rows, view["events"]):
        debit = tuple(event["receipt"]["decision_paid"][key] for key in CHANNELS)
        if row.frame is None:
            if debit != (0, 0):
                raise ValueError("missing frame for a native decision debit")
        elif type(row.frame) is not SettledPerceptionFrame or row.frame.decision_paid != debit:
            raise ValueError("frame payment differs from native receipt")
    return LedgerSiteCoverage(terminal, view["sequence"], result)
