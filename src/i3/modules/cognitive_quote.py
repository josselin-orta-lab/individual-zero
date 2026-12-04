"""Accounting-only quote for development, separate from the frozen body law."""
from __future__ import annotations

from .body import CognitiveBudget, CognitiveWork


def can_afford_additional_work(budget: CognitiveBudget, work: CognitiveWork) -> bool:
    """Check current cumulative funding on a disposable native allowance.

    No work is reserved on the caller's allowance. A true result is neither
    a decision to buy nor authorization to read a result. The mind must pay
    for its own evaluation and use its actual allowance before computing.
    """
    if type(budget) is not CognitiveBudget:
        raise TypeError("native CognitiveBudget required")
    if not isinstance(work, CognitiveWork):
        raise TypeError("CognitiveWork required")
    accounting_only = CognitiveBudget(budget.body, budget.laws)
    accounting_only.spend(budget.work)
    return accounting_only.try_spend(work)
