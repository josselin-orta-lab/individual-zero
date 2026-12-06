"""One DEV unit's in-memory prefix of post-seal, first-person observations."""

from math import isfinite

from i3.runtime.engineering_perception import RetainedPerception
from i3.runtime.engineering_step_ledger import RECEIPT_SCHEMA

from .perception_frame_envelope import CommittedTick, _require_hex
from .perception_frame_evidence import CHANNELS, _cell, _native_currency, prepare, settle

_STEP_SCHEMA = "i3-native-engineering-step/v1"


class NativePerceptionPrefix:
    """Consume only results from one session's step_with_perception.

    Does not run the session, read World, or prove that a receipt is authentic.
    A failed or missing observation ends this prefix; it never becomes a
    processing denial. The cold reader must verify the native chain and the
    separately retained evidence digest against the assigned unit.
    """

    def __init__(self):
        self._rows = []
        self._epoch = 0
        self._finished = False
        self._invalid = False

    @property
    def rows(self) -> tuple[CommittedTick, ...]:
        return tuple(self._rows)

    @property
    def partial(self) -> bool:
        return not self._finished or self._invalid

    def append(self, event: dict, observation: dict) -> CommittedTick:
        if self._finished or self._invalid:
            raise ValueError("observation prefix already stopped")
        try:
            row = self._convert(event, observation)
        except (ValueError, TypeError, OverflowError) as exc:
            self._invalid = True
            raise ValueError("invalid or missing sealed perception observation") from exc
        self._rows.append(row)
        self._epoch += int(row.frame is not None)
        self._finished = event["terminal"] != "OPEN"
        return row

    def _convert(self, event: dict, observation: dict) -> CommittedTick:
        tick = len(self._rows) + 1
        if (type(event) is not dict or event.get("schema") != _STEP_SCHEMA
                or type(event.get("sequence")) is not int or event["sequence"] != tick
                or event.get("terminal") not in ("OPEN", "DEAD", "CENSORED")):
            raise ValueError("out-of-order native step or invalid schema")
        head = event.get("head_sha256")
        _require_hex(head)
        if any(row.native_step_sha256 == head for row in self._rows):
            raise ValueError("native step head was repeated")
        receipt = event.get("receipt")
        if (type(receipt) is not dict or receipt.get("schema") != RECEIPT_SCHEMA
                or type(receipt.get("tick")) is not int or receipt["tick"] != tick):
            raise ValueError("native receipt does not match step")
        debit = receipt.get("decision_paid")
        if (type(debit) is not dict or set(debit) != set(CHANNELS)
                or any(type(v) not in (int, float) or not isfinite(v) or v < 0
                       for v in debit.values())):
            raise ValueError("invalid native decision debit")
        if type(observation) is not dict or set(observation) != {"retained", "decision_accounting"}:
            raise ValueError("observation unavailable")
        retained = observation["retained"]
        accounting = observation["decision_accounting"]
        if (type(retained) is not RetainedPerception or type(accounting) is not dict
                or set(accounting) != set(CHANNELS)):
            raise ValueError("invalid retained observation or decision accounting")
        _cell(retained.origin)
        frame = None
        if retained.cells is None:
            paid = tuple(_native_currency(accounting[key]) for key in CHANNELS)
            if paid != (0, 0):
                raise ValueError("denied processing did not have zero accounting")
        else:
            if type(retained.cells) is not tuple:
                raise ValueError("retained cells must be immutable")
            encoded = dict(retained.cells)
            pending = prepare(epoch=self._epoch + 1, tick_before=tick - 1,
                              origin=retained.origin, processed=True, encoded=encoded)
            if pending.cells != retained.cells:
                raise ValueError("retained cells must be unique and canonical")
            frame = settle(pending, committed_tick=tick, decision_accounting=accounting)
            paid = frame.decision_paid
        if paid != tuple(debit[key] for key in CHANNELS):
            raise ValueError("observation payment differs from native debit")
        return CommittedTick(tick, head, frame)
