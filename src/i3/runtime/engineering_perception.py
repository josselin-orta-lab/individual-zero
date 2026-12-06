"""Detach existing reference-Mind evidence without another perception or debit."""

from dataclasses import dataclass

from i3.modules.mind import Mind

Cell = tuple[int, int]
_PROCESSED = frozenset(("NO_FUNDED_SCORE", "NO_FUNDED_MOTOR", "FUNDED"))


@dataclass(frozen=True, slots=True)
class RetainedPerception:
    """Pre-motor snapshot; the snapshot alone is not evidence of payment."""

    origin: Cell
    cells: tuple[tuple[Cell, bool], ...] | None


def _coordinate(key) -> Cell:
    if type(key) is not tuple or len(key) != 2 or any(type(v) is not int for v in key):
        raise ValueError("invalid native perception coordinate")
    return key


def project_retained_perception(mind: Mind, info: dict) -> RetainedPerception:
    if type(mind) is not Mind or type(info) is not dict:
        raise ValueError("exact reference decision required")
    funding = info.get("funding")
    if type(funding) is not str:
        raise ValueError("unknown reference funding status")
    origin = _coordinate(mind.pos)
    if funding == "NO_PROCESSING_BUDGET":
        return RetainedPerception(origin, None)
    if funding not in _PROCESSED:
        raise ValueError("unknown reference funding status")
    if type(mind.visible) is not tuple or len(mind.visible) != len(set(mind.visible)):
        raise ValueError("native visibility shape changed")
    try:
        cells = tuple(sorted((_coordinate(key), mind.map[key][0])
                             for key in mind.visible))
    except (KeyError, TypeError) as exc:
        raise ValueError("native visible cell was not retained") from exc
    if any(type(water) is not bool for _, water in cells):
        raise ValueError("invalid native water bit")
    return RetainedPerception(origin, cells)
