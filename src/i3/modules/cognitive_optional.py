"""Opt-in funding contract for fixed-work measurements; no preference policy."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Callable, Generic, TypeVar

from .body import CognitiveBudget, CognitiveWork, cognitive_cost
from .cognitive_quote import can_afford_additional_work

T = TypeVar("T")
_EVALUATION = CognitiveWork(cycles=1)


class OptionalStatus(Enum):
    EVALUATION_UNFUNDED = "evaluation_unfunded"
    MEASUREMENT_UNAFFORDABLE = "measurement_unaffordable"
    DECLINED_WHILE_AFFORDABLE = "declined_while_affordable"
    MEASURED = "measured"


@dataclass(frozen=True, slots=True)
class OptionalResult(Generic[T]):
    status: OptionalStatus
    value: T | None = None


def offer_fixed_measurement(
    budget: CognitiveBudget,
    work: CognitiveWork,
    *,
    request: Callable[[tuple, tuple[float, float]], bool],
    measure: Callable[[], T],
) -> OptionalResult[T]:
    """Pay for appraisal and, if requested, pay before any measurement.

    The caller owns eligibility and supplies an individual-owned appraisal
    restricted to admissible evidence and the quoted price. The appraisal is
    one model block. The independent measurement must execute its fixed
    declared work exactly once; this is not an envelope for dynamic costs,
    motor authority, or a mechanism to freeze a life for a speculative quote.
    """
    if type(budget) is not CognitiveBudget or type(work) is not CognitiveWork:
        raise TypeError("native budget and work required")
    if not callable(request) or not callable(measure):
        raise TypeError("appraisal and measurement functions required")
    price = cognitive_cost(budget.laws, work)
    if price[0] <= 0 or cognitive_cost(budget.laws, _EVALUATION)[0] <= 0:
        raise ValueError("appraisal and measurement require a positive energy cost")
    if not budget.try_spend(_EVALUATION):
        return OptionalResult(OptionalStatus.EVALUATION_UNFUNDED)
    # This paid block covers affordability and the appraisal when affordable.
    if not can_afford_additional_work(budget, work):
        return OptionalResult(OptionalStatus.MEASUREMENT_UNAFFORDABLE)
    paid_state = (budget.body, budget.laws, budget.work, budget.remaining)
    decision = request(budget.remaining, price)
    if (budget.body, budget.laws, budget.work, budget.remaining) != paid_state:
        raise ValueError("appraisal may not change the allowance")
    if type(decision) is not bool:
        raise TypeError("appraisal must return a boolean request")
    if not decision:
        return OptionalResult(OptionalStatus.DECLINED_WHILE_AFFORDABLE)
    budget.spend(work)
    return OptionalResult(OptionalStatus.MEASURED, measure())
