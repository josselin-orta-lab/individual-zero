"""Bounded DEV buffer; no native authority, retry, or registered runtime hook."""
from .native_mind_perception_frame import read_after_decision
from .perception_frame_evidence import CHANNELS, settle


class PerceptionStepBuffer:
    """One row per observed commit, stopping this buffer on its first gap.

    This holds only a detached prefix. Native callers never consult its state
    to decide, charge, execute, or recover an action.
    """
    def __init__(self, *, max_ticks: int):
        if type(max_ticks) is not int or not 1 <= max_ticks <= 400:
            raise ValueError("DEV observation limit must be 1..400")
        self._limit = max_ticks
        self._rows = []
        self._next_epoch = 1
        self._pending = None
        self._failed_at = None
        self._reason = None

    def _fail(self, reason):
        if self._reason is None:
            self._failed_at = len(self._rows) + 1
            self._reason = reason
        self._pending = None

    def observe_decision(self, mind, info, *, tick_before):
        if self._reason is not None:
            return
        try:
            if type(tick_before) is not int or tick_before != len(self._rows):
                raise ValueError("wrong pre-step tick")
            if self._pending is not None or len(self._rows) >= self._limit:
                raise ValueError("duplicate or over-limit pending step")
            frame = read_after_decision(mind, info, tick_before=tick_before,
                                        epoch=self._next_epoch)
            self._pending = (tick_before + 1, frame)
        except Exception:
            self._fail("DECISION_OBSERVATION_FAILED")

    def observe_commit(self, *, tick, decision_accounting):
        if self._reason is not None:
            return
        try:
            if (self._pending is None or type(tick) is not int
                    or tick != self._pending[0]):
                raise ValueError("no matching native commit")
            frame = self._pending[1]
            if frame is None:
                if type(decision_accounting) is not dict or set(decision_accounting) != set(CHANNELS):
                    raise ValueError("decision accounting channels do not match")
                zero = {"paid", "requested", "unpaid"}
                for channel in CHANNELS:
                    amounts = decision_accounting[channel]
                    if (type(amounts) is not dict or set(amounts) != zero
                            or any(type(v) not in (int, float) or v != 0
                                   for v in amounts.values())):
                        raise ValueError("processing denial must not be a paid observation")
                result = None
            else:
                result = settle(frame, committed_tick=tick,
                                decision_accounting=decision_accounting)
            self._rows.append((tick, result))
            self._next_epoch += result is not None
            self._pending = None
        except Exception:
            self._fail("COMMIT_OBSERVATION_FAILED")

    def mark_interrupted(self):
        """Close the observer only, retaining the settled prefix."""
        self._fail("NATIVE_ATTEMPT_INTERRUPTED")

    def snapshot(self):
        """Immutable rows, first presentation fault, and pending-tick marker."""
        return (tuple(self._rows), self._failed_at, self._reason,
                None if self._pending is None else self._pending[0])
