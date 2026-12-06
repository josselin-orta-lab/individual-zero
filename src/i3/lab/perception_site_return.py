"""Detached DEV coverage labels, not a forecast or a runtime control."""
from dataclasses import dataclass
from enum import Enum

from .perception_frame_envelope import CommittedTick, verify_digest
from .perception_site_candidate import SiteOpportunity, first_opportunity


class ReturnStatus(Enum):
    INCOMPLETE_EVIDENCE = "incomplete_evidence"
    NO_OPPORTUNITY = "no_opportunity"
    NO_PAID_RETURN = "no_paid_return"
    OBSERVED = "observed"


@dataclass(frozen=True, slots=True)
class SiteReturn:
    unit_id: str
    status: ReturnStatus
    opportunity: SiteOpportunity | None = None
    return_tick: int | None = None
    water: bool | None = None


def classify_site_return(*, unit_id: str, manifest_id: str, native_head: str,
                         expected_steps: tuple[str, ...], rows: tuple[CommittedTick, ...],
                         partial: bool, expected_digest: str) -> SiteReturn:
    """Label the first later paid occupation of the site selected by the prefix.

    The caller must independently verify native receipts for the assigned unit
    and check that they cover the planned horizon or a verified terminal event.
    The digest must come from the separate evidence record, not from these rows.
    Neither a neighboring sighting nor a missing frame is a paid occupation.
    NO_PAID_RETURN says nothing about death, motion without perception, or water.
    """
    verify_digest(expected_digest, unit_id=unit_id, manifest_id=manifest_id,
                  native_head=native_head, expected_steps=expected_steps, rows=rows,
                  partial=partial)
    if partial:
        return SiteReturn(unit_id, ReturnStatus.INCOMPLETE_EVIDENCE)
    opportunity = first_opportunity(rows)
    if opportunity is None:
        return SiteReturn(unit_id, ReturnStatus.NO_OPPORTUNITY)
    for record in rows[opportunity.index_tick:]:
        if record.frame is not None and record.frame.pending.origin == opportunity.site:
            water = dict(record.frame.pending.cells)[opportunity.site]
            return SiteReturn(unit_id, ReturnStatus.OBSERVED, opportunity, record.tick, water)
    return SiteReturn(unit_id, ReturnStatus.NO_PAID_RETURN, opportunity)
