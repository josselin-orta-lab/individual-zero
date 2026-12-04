"""Detached DEV frame validation; no World, Mind, policy or receipt authority."""
from dataclasses import dataclass
from math import isfinite

Cell = tuple[int, int]
CHANNELS = ("energy", "vigilance")


def _cell(value: Cell) -> Cell:
    if type(value) is not tuple or len(value) != 2 or any(type(v) is not int for v in value):
        raise ValueError("relative integer coordinate pair required")
    return value


def _counter(value: int, minimum: int) -> None:
    if type(value) is not int or value < minimum:
        raise ValueError("invalid epoch or tick")


def _native_currency(value: object) -> float:
    if type(value) is not dict or set(value) != {"requested", "paid", "unpaid"}:
        raise ValueError("native decision receipt required")
    a, b, c = (value[k] for k in ("requested", "paid", "unpaid"))
    if any(type(n) not in (int, float) or not isfinite(n) or n < 0 for n in (a, b, c)):
        raise ValueError("invalid decision amount")
    if a != b or c != 0:
        raise ValueError("decision payment did not settle")
    return float(b)


@dataclass(frozen=True, slots=True)
class PendingPerceptionFrame:
    """Immutable pending, first-person data only; never supplied to a controller."""
    epoch: int
    tick_before: int
    origin: Cell
    cells: tuple[tuple[Cell, bool], ...]

    def __post_init__(self):
        _counter(self.epoch, 1)
        _counter(self.tick_before, 0)
        origin = _cell(self.origin)
        if type(self.cells) is not tuple:
            raise ValueError("immutable frame required")
        found = set()
        for cell, water in self.cells:
            cell = _cell(cell)
            if type(water) is not bool or cell in found:
                raise ValueError("unique cell and retained water bit required")
            if sum(abs(a - b) for a, b in zip(origin, cell)) > 1:
                raise ValueError("cell outside first-person field")
            found.add(cell)
        if origin not in found:
            raise ValueError("processed frame must contain the current cell")
        if tuple(sorted(self.cells)) != self.cells:
            raise ValueError("canonical frame order required")


@dataclass(frozen=True, slots=True)
class SettledPerceptionFrame:
    pending: PendingPerceptionFrame
    committed_tick: int
    decision_paid: tuple[float, float]


def prepare(*, epoch: int, tick_before: int, origin: Cell,
            processed: bool, encoded: dict[Cell, bool] | None) -> PendingPerceptionFrame | None:
    """Input is already encoded by a verified caller, not reconstructed from World."""
    _counter(epoch, 1)
    _counter(tick_before, 0)
    _cell(origin)
    if type(processed) is not bool:
        raise ValueError("explicit processing marker required")
    if not processed:
        if encoded is not None:
            raise ValueError("no prior visibility allowed on an unprocessed frame")
        return None
    if type(encoded) is not dict:
        raise ValueError("encoded cells required for processed frame")
    for key in encoded:
        _cell(key)
    return PendingPerceptionFrame(epoch, tick_before, origin, tuple(sorted(encoded.items())))


def settle(frame: PendingPerceptionFrame, *, committed_tick: int,
           decision_accounting: dict) -> SettledPerceptionFrame:
    """Caller invokes only on verified native commit; shape is not authentication."""
    if type(frame) is not PendingPerceptionFrame:
        raise ValueError("pending processed frame required")
    _counter(committed_tick, 1)
    if committed_tick != frame.tick_before + 1:
        raise ValueError("commit does not match pending tick")
    if type(decision_accounting) is not dict or set(decision_accounting) != set(CHANNELS):
        raise ValueError("exact decision currency channels required")
    paid = tuple(_native_currency(decision_accounting[k]) for k in CHANNELS)
    if paid[0] <= 0 or paid[1] <= 0:
        raise ValueError("processed perception must have incurred positive payment")
    return SettledPerceptionFrame(frame, committed_tick, paid)
