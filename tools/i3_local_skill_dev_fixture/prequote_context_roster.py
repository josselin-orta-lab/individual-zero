"""Supplied synthetic pre-quote binding for a planned paid-content roster.

Equal debit/work alone does not establish common pre-quote eligibility or
state. Bind each supplied arm to a declared context and keep unbound arithmetic
separate. No proof of native state authenticity, fee, activation, policy or
admission follows. A favorable supplied score is not a purchase command.
"""
from collections import Counter
from hashlib import sha256
import json
from . import planned_paid_roster as R
from . import paid_pair_boundary as B
from . import interrupted_paid_boundary as I

FAVORABLE="RECENT_LOCAL_SCORE_BETTER_NOT_PERMISSION_TO_ACTIVATE"
INSUFFICIENT="INSUFFICIENT_PERSONALLY_SETTLED_DISTINCT_TARGETS_REFUSE"
REFUSE="NO_RECENT_LOCAL_SKILL_VS_CONSTANT_REFUSE"


def age_context(a, issue):
    B.need(type(a) is dict and set(a)=={"scope","before_tick","witness","recent",
           "oldest_age_ticks","newest_age_ticks","age_applied_to_policy",
           "native_payment_established","activation","scientific_verdict"} and
           a["scope"]=="SUPPLIED_SYNTHETIC_SETTLEMENT_AGE_AUDIT_ONLY" and
           type(a["before_tick"]) is int and a["before_tick"]==issue and
           a["age_applied_to_policy"] is False and a["native_payment_established"] is False and
           a["activation"]=="NOT_AUTHORIZED" and a["scientific_verdict"]=="NOT_ISSUED",
           "exact supplied pre-tick age witness")
    rows=a["recent"]
    B.need(type(rows) is list and len(rows)<=4,"bounded prior settlements")
    last=-1
    ages=[]
    for r in rows:
        B.need(type(r) is dict and set(r)=={"token","issue_tick","settlement_tick","age_ticks"},
               "exact prior settlement")
        i,t,age=r["issue_tick"],r["settlement_tick"],r["age_ticks"]
        B.need(all(type(x) is int for x in (i,t,age)) and 0<=i<t<issue
               and last<t and age==issue-t and r["token"]==f"{i}:{t}","prior chronology")
        ages.append(age)
        last=t
    for key,expected in (("oldest_age_ticks",max(ages) if ages else None),
                         ("newest_age_ticks",min(ages) if ages else None)):
        actual=a[key]
        B.need((actual is None if expected is None else type(actual) is int and actual==expected),
               "age range")
    # This only validates support shape, not the truth or sign of a paid score.
    B.need(a["witness"]==INSUFFICIENT if len(rows)<4 else a["witness"] in (FAVORABLE,REFUSE),
           "gate support shape")


def context_digest(p):
    B.need(type(p) is dict and set(p)=={"pair","occurrence","issue_tick","target_tick",
           "prior_age_audit","pre_state_sha256","eligible","before","quoted_work"},
           "exact pre-quote context")
    R.identity(p["pair"])
    R.identity(p["occurrence"])
    i,t=p["issue_tick"],p["target_tick"]
    B.need(type(i) is int and type(t) is int and 1<=i<t<=48 and
           B.sha(p["pre_state_sha256"]) and type(p["eligible"]) is bool,
           "bounded supplied context")
    age_context(p["prior_age_audit"],i)
    B.balance(p["before"])
    if p["eligible"]:
        B.cost(p["quoted_work"])
    else:
        B.need(p["quoted_work"] is None,"ineligible context cannot declare a quote")
    # No later target bit, outcome, policy activation or native receipt fields.
    return sha256(json.dumps(p,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()


def review(planned,wrapped):
    B.need(type(planned) is list and 0<len(planned)<=4096 and
           type(wrapped) is list and len(wrapped)<=2*len(planned),"bounded supplied roster")
    expected={}
    for p in planned:
        seal=context_digest(p)
        key=(p["pair"],p["occurrence"])
        B.need(key not in expected,"duplicate planned context")
        expected[key]=(p,seal)
    all_rows=[]
    bound=[]
    seen=set()
    unbound=Counter()
    for w in wrapped:
        B.need(type(w) is dict and set(w)=={"prequote_context_sha256","receipt"} and
               B.sha(w["prequote_context_sha256"]) and type(w["receipt"]) is dict,
               "exact supplied bound-arm wrapper")
        row=w["receipt"]
        key=(R.identity(row.get("pair")),R.identity(row.get("occurrence")))
        arm=row.get("arm")
        B.need(key in expected and type(arm) is str and arm in B.ARMS and
               key+(arm,) not in seen,"exact planned arm identity")
        seen.add(key+(arm,))
        p,seal=expected[key]
        all_rows.append(row)
        if w["prequote_context_sha256"]!=seal:
            unbound["CONTEXT_DIGEST_DIFFERS"]+=1
        elif row.get("before")!=p["before"]:
            unbound["SUPPLIED_PRE_FUNDING_DIFFERS"]+=1
        elif not p["eligible"] and row.get("status")!=B.NO_OFFER and not (
                row.get("status")==I.INTERRUPTED and row.get("events")==[]):
            unbound["SUPPLIED_INELIGIBLE_OFFER"]+=1
        elif row.get("declared_work") is not None and row["declared_work"]!=p["quoted_work"]:
            unbound["SUPPLIED_QUOTE_DIFFERS"]+=1
        else:
            bound.append(row)
    # Validate all supplied arithmetic, even if the context was not bound. Do not
    # infer that unbound charges belong to their alleged planned occurrence.
    arithmetic=I.summarize_supplied(all_rows)
    result=R.review_roster([{"pair":p,"occurrence":o} for p,o in expected],bound)
    n=len(all_rows)-len(bound)
    B.need(sum(unbound.values())==n,"unbound denominator")
    return {"scope":"SUPPLIED_SYNTHETIC_PREQUOTE_CONTEXT_ONLY",
            "supplied_arm_rows":len(all_rows),"bound_arm_rows":len(bound),
            "unbound_arm_rows":n,"unbound_dispositions":dict(sorted(unbound.items())),
            "all_supplied_arithmetic":arithmetic,"bound_planned_roster":result,
            "native_context_authenticity_established":False,"native_payment_established":False,
            "activation":"NOT_AUTHORIZED","scientific_verdict":"NOT_ISSUED"}
