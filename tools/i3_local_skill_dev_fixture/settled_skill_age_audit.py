"""Bounded supplied-witness clock audit, without changing local-skill policy.

Retain identities and settlement ticks alongside the existing four scores.
Only local issued/paid settlement witnesses are accepted. No ecology/phase,
age cutoff, decay, fee, native receipt authentication or activation is added.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from . import settled_skill as S


@dataclass(frozen=True)
class Settlement:
    token: str
    issue_tick: int
    settlement_tick: int
    relative_loss: F


@dataclass(frozen=True)
class AuditState:
    local: S.State = S.State()
    recent: tuple = ()


def check(a):
    S.need(type(a) is AuditState,"exact audit state")
    S.check(a.local)
    S.need(type(a.recent) is tuple and len(a.recent)==len(a.local.recent)<=S.RECENT,
           "bounded score/identity roster")
    last=-1
    for v,loss in zip(a.recent,a.local.recent):
        S.need(type(v) is Settlement and type(v.issue_tick) is int and type(v.settlement_tick) is int
               and 0<=v.issue_tick<v.settlement_tick<=a.local.clock and last<v.settlement_tick
               and type(v.token) is str and v.token==f"{v.issue_tick}:{v.settlement_tick}" and type(v.relative_loss) is F
               and v.relative_loss==loss,"exact chronological score identity")
        last=v.settlement_tick
    return a


def advance(a,t,missing=()):
    check(a)
    return check(AuditState(S.tick(a.local,t,missing),a.recent))


def issue(a,t,token,target,p,paid):
    check(a)
    return check(AuditState(S.issue(a.local,t,token,target,p,paid),a.recent))


def settle(a,t,token,bit,paid,missing=()):
    check(a)
    local=S.settle(a.local,t,token,bit,paid,missing)
    p=next(x for x in a.local.pending if x.token==token and x.target==t)
    record=Settlement(token,p.issue,t,(p.p-int(bit))**2-F(1,4))
    return check(AuditState(local,(a.recent+(record,))[-S.RECENT:]))


def inspect_before(a,t):
    """Report the pre-tick witness only, before any same-tick operation."""
    check(a)
    S.need(type(t) is int and t==a.local.clock+1 and 0<=t<=S.MAX_TICK,"strict pre-tick boundary")
    ages=[t-v.settlement_tick for v in a.recent]
    return {"scope":"SUPPLIED_SYNTHETIC_SETTLEMENT_AGE_AUDIT_ONLY",
            "before_tick":t,"witness":S.witness(a.local),
            "recent":[{"token":v.token,"issue_tick":v.issue_tick,"settlement_tick":v.settlement_tick,
                       "age_ticks":age} for v,age in zip(a.recent,ages)],
            "oldest_age_ticks":max(ages) if ages else None,
            "newest_age_ticks":min(ages) if ages else None,
            "age_applied_to_policy":False,"native_payment_established":False,
            "activation":"NOT_AUTHORIZED","scientific_verdict":"NOT_ISSUED"}
