"""DEV opportunity selector on an already authenticated first-person prefix.

No access to a World, action, future label or motor controller. Inputs still
require an independent seal/identity check; this module establishes no authority.
"""
from dataclasses import dataclass

from .perception_frame_envelope import CommittedTick
from .perception_frame_evidence import Cell, PendingPerceptionFrame, SettledPerceptionFrame


@dataclass(frozen=True, slots=True)
class SiteOpportunity:
    site: Cell
    index_tick: int
    perceived_epoch: int
    physical_age: int
    paid_age: int
    distance: int
    last_water: bool


def first_opportunity(rows: tuple[CommittedTick, ...]) -> SiteOpportunity | None:
    """Return at most one opportunity without consulting any later observations."""
    if type(rows) is not tuple:
        raise ValueError("immutable authenticated prefix required")
    occupied: dict[Cell, int] = {}
    seen: dict[Cell, tuple[int, int, bool]] = {}
    epoch = 0
    for tick, record in enumerate(rows, 1):
        if type(record) is not CommittedTick or type(record.tick) is not int or record.tick != tick:
            raise ValueError("non-contiguous authenticated prefix")
        f = record.frame
        if f is None:
            continue
        if type(f) is not SettledPerceptionFrame:
            raise ValueError("settled frame required")
        frame = f.pending
        epoch += 1
        if (type(frame) is not PendingPerceptionFrame
                or type(f.committed_tick) is not int
                or f.committed_tick != tick or frame.epoch != epoch
                or frame.tick_before != tick - 1):
            raise ValueError("settled chronology mismatch")
        for site, bit in frame.cells:
            seen[site] = (tick, epoch, bit)
        x, y = frame.origin
        candidates = [
            (last_direct, site, abs(x - site[0]) + abs(y - site[1]))
            for site, last_direct in occupied.items()
            if abs(x - site[0]) + abs(y - site[1]) >= 2
        ]
        if candidates:
            _, site, distance = max(candidates)
            last_tick, last_epoch, bit = seen[site]
            return SiteOpportunity(site, tick, epoch, tick - last_tick,
                                   epoch - last_epoch, distance, bit)
        occupied[frame.origin] = epoch
    return None
