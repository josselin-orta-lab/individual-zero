"""DEV reader: project retained water bits from the exact reference Mind."""
from i3.modules.mind import Mind
from i3.runtime.engineering_perception import project_retained_perception

from .perception_frame_evidence import PendingPerceptionFrame, prepare


def read_after_decision(mind: Mind, info: dict, *, tick_before: int,
                        epoch: int) -> PendingPerceptionFrame | None:
    """Snapshot after this decision, before its motor step; do not capture World.

    The native caller owns the call site and receipt binding. No returned data
    is read back by Mind. This does not certify fresh timing from raw inputs.
    """
    retained = project_retained_perception(mind, info)
    return prepare(epoch=epoch, tick_before=tick_before, origin=retained.origin,
                   processed=retained.cells is not None,
                   encoded=None if retained.cells is None else dict(retained.cells))
