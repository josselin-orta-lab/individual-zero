"""Detached artifact continuity, not runtime authority or native receipt authentication."""
from dataclasses import asdict, dataclass
from hashlib import sha256
import json
import re
from math import isfinite

from .perception_frame_evidence import PendingPerceptionFrame, SettledPerceptionFrame

SCHEMA = "i3-perception-frame-envelope/v1"
_HEX = re.compile(r"[0-9a-f]{64}")
_ID = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9./:_-]{0,127}")


def _require_hex(value):
    if type(value) is not str or not _HEX.fullmatch(value):
        raise ValueError("expected lowercase SHA-256")


def _digest(data):
    raw = json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return sha256(raw.encode("utf-8")).hexdigest()


@dataclass(frozen=True, slots=True)
class CommittedTick:
    tick: int
    native_step_sha256: str
    frame: SettledPerceptionFrame | None


def evidence_digest(*, unit_id, manifest_id, native_head, expected_steps, rows, partial):
    """Seal a supplied prefix; no authority to declare event ordering or liveness.

    expected_steps must come from an independent read of the native receipts for
    this assigned unit. Deriving it from rows defeats receipt binding.
    """
    if type(unit_id) is not str or not _ID.fullmatch(unit_id):
        raise ValueError("expected assigned unit identity")
    _require_hex(manifest_id)
    _require_hex(native_head)
    if type(expected_steps) is not tuple or type(rows) is not tuple or type(partial) is not bool:
        raise ValueError("immutable inputs and explicit completion required")
    if len(rows) > len(expected_steps) or (not partial and len(rows) != len(expected_steps)):
        raise ValueError("record coverage does not match expected committed ticks")
    for step in expected_steps:
        _require_hex(step)
    if len(set(expected_steps)) != len(expected_steps):
        raise ValueError("native step identifiers must include tick and identity")
    epoch = 0
    for tick, (event, native_step) in enumerate(zip(rows, expected_steps), 1):
        if (type(event) is not CommittedTick or type(event.tick) is not int
                or event.tick != tick or event.native_step_sha256 != native_step):
            raise ValueError("tick order or native step identity mismatch")
        if event.frame is not None:
            frame = event.frame
            epoch += 1
            if (type(frame) is not SettledPerceptionFrame
                    or type(frame.pending) is not PendingPerceptionFrame
                    or type(frame.committed_tick) is not int or frame.committed_tick != tick
                    or frame.pending.tick_before != tick - 1 or frame.pending.epoch != epoch):
                raise ValueError("settled frame chronology mismatch")
            paid = frame.decision_paid
            if (type(paid) is not tuple or len(paid) != 2 or any(
                    type(v) not in (int, float) or not isfinite(v) or v <= 0 for v in paid)):
                raise ValueError("settled frame currencies missing")
    return _digest([SCHEMA, unit_id, manifest_id, native_head,
                    "PARTIAL" if partial else "COMPLETE", expected_steps,
                    [asdict(event) for event in rows]])


def verify_digest(expected_digest, **kwargs):
    """Compare with a previously persisted digest, not one supplied by the artifact."""
    _require_hex(expected_digest)
    if evidence_digest(**kwargs) != expected_digest:
        raise ValueError("detached evidence does not match the stored digest")
