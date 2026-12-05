"""DEV reader: project retained water bits from the exact reference Mind."""
from i3.modules.mind import Mind
from .perception_frame_evidence import PendingPerceptionFrame, prepare

_PROCESSED = frozenset(("NO_FUNDED_SCORE", "NO_FUNDED_MOTOR", "FUNDED"))


def read_after_decision(mind: Mind, info: dict, *, tick_before: int,
                        epoch: int) -> PendingPerceptionFrame | None:
    """Snapshot after this decision, before its motor step; do not capture World.

    The native caller owns the call site and receipt binding. No returned data
    is read back by Mind. This does not certify fresh timing from raw inputs.
    """
    if type(mind) is not Mind or type(info) is not dict:
        raise ValueError("exact reference decision required")
    funding = info.get("funding")
    if type(funding) is not str:
        raise ValueError("unknown reference funding status")
    if funding == "NO_PROCESSING_BUDGET":
        return prepare(epoch=epoch, tick_before=tick_before, origin=mind.pos,
                       processed=False, encoded=None)
    if funding not in _PROCESSED:
        raise ValueError("unknown reference funding status")
    if type(mind.visible) is not tuple or len(mind.visible) != len(set(mind.visible)):
        raise ValueError("native visibility shape changed")
    try:
        cells = {key: mind.map[key][0] for key in mind.visible}
    except (KeyError, TypeError) as exc:
        raise ValueError("native visible cell was not retained") from exc
    return prepare(epoch=epoch, tick_before=tick_before, origin=mind.pos,
                   processed=True, encoded=cells)
