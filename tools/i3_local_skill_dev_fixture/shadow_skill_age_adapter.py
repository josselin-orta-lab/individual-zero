"""Pre-tick age audit on the existing supplied shadow-feedback fixture.

The unchanged shadow step verifies the supplied feedback, storage and work
before any new age state is returned. The old shadow output is returned
unchanged. No actual native body receipt, environment input, fee, activation
or timing rule is established.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from . import settled_skill as S
from . import settled_skill_age_audit as A
from . import shadow_skill_comparison as C


@dataclass(frozen=True)
class AgeShadow:
    shadow: C.Shadow = C.Shadow()
    recent: tuple = ()


def check(a):
    S.need(type(a) is AgeShadow and type(a.shadow) is C.Shadow,"exact age-shadow state")
    A.check(A.AuditState(a.shadow.adapter.local,a.recent))
    return a


def step(a,t,feedback,storage,query,refresh,total_work,relative_position):
    check(a)
    pre=A.inspect_before(A.AuditState(a.shadow.adapter.local,a.recent),t)
    nxt,old=C.step(a.shadow,t,feedback,storage,query,refresh,total_work,relative_position)
    records=a.recent
    for o in old["outcomes"]:
        if o["status"]=="PERSONAL_PAID_TARGET_SETTLED":
            p=[p for p in a.shadow.pending if p.token==o["token"] and p.target==t]
            S.need(len(p)==1 and type(o["actual_paid_bit"]) is bool,"exact supplied settled identity")
            u=p[0]
            loss=(u.native-int(o["actual_paid_bit"]))**2
            S.need(loss==F(o["native_loss"]),"supplied settled loss parity")
            records=(records+(A.Settlement(u.token,u.issue,u.target,loss-F(1,4)),))[-S.RECENT:]
        else:
            S.need(o["native_loss"] is None and o["actual_paid_bit"] is None,"missing settlement is not a score")
    if old["registration"] is not None:
        S.need(old["registration"]["pre_tick_witness"]==pre["witness"],"strict pre-tick witness parity")
    state=check(AgeShadow(nxt,records))
    return state,{"scope":"SUPPLIED_SYNTHETIC_AGE_SHADOW_ONLY","prior_age_audit":pre,
                  "unchanged_shadow_fixture":old,
                  "native_payment_established":False,"activation":"NOT_AUTHORIZED"}
