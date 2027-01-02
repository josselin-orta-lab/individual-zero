"""Supplied query/registration/external-label roster boundary, not a native producer.

External diagnostics can contain defined eligible queries that never registered
a debt. Earliest-target selection removes later duplicate registrations, not
their existence. Validate the full projected opportunity roster before
attaching an external label to a frozen selected private forecast. No missing
label becomes dry or a personal score, and no policy/price/admission follows.
"""
from collections import Counter
from fractions import Fraction


REGISTERED="PERCEPTUAL_DEBT_STORED_MASKED"
OBSERVED="ACTUAL_FUTURE_CAPTURE_BIT_OBSERVED"
UNAVAILABLE="ACTUAL_FUTURE_CAPTURE_UNAVAILABLE"
BEYOND_TERMINAL="SCHEDULE_ONLY_BEYOND_NATIVE_TERMINAL"
REGISTRATION_STATES=(REGISTERED,"PERCEPTUAL_APPRAISAL_UNFUNDED","PENDING_FULL_APPRAISAL_PAID",
    "INSUFFICIENT_SUPPORT_APPRAISAL_PAID","NOT_UNSEEN_SHORTEST_ROUTE_APPRAISAL_PAID",
    "PERCEPTUAL_OFFSET_OUTSIDE_BUCKET_BOUND_APPRAISAL_PAID","OCCUPIED_OTHER_DEADLINE_APPRAISAL_PAID",
    "WRITE_UNFUNDED_APPRAISAL_PAID")


def need(ok,message):
    if not ok:
        raise ValueError(message)


def probability(p):
    need(type(p) is str and 0<len(p)<=128,"canonical supplied probability")
    try:
        f=Fraction(p)
    except (ValueError,ZeroDivisionError) as e:
        raise ValueError("invalid probability") from e
    need(str(f)==p and 0<=f<=1,"bounded canonical probability")
    return f


def review(queries,selected,external,terminal_tick,horizon):
    need(type(terminal_tick) is int and type(horizon) is int and 0<=terminal_tick<=horizon<=48
         and horizon>=1 and type(queries) is list and type(selected) is list and type(external) is list
         and len(queries)<=terminal_tick and len(selected)<=len(queries) and len(external)<=len(queries),
         "bounded complete supplied projection")
    roster={}
    registered=[]
    first={}
    counts=Counter()
    for q in queries:
        need(type(q) is dict and set(q)=={"issue","source","target","arrival","support","defined",
              "registration_status","native_probability"},"exact projected measured-query row")
        i,s,t,a,n=(q[k] for k in ("issue","source","target","arrival","support"))
        need(all(type(v) is int for v in (i,s,a,n)) and 1<=s<i<a<=i+4096
             and i<=terminal_tick and 0<=n<=8 and i not in roster and
             (not roster or i>next(reversed(roster))) and type(q["defined"]) is bool
             and type(q["registration_status"]) is str and q["registration_status"] in REGISTRATION_STATES,
             "strict query chronology and identity")
        need(t is None or (type(t) is int and i<t==a-1),"nominal perceptual target")
        need(q["defined"]==(t is not None and n>=2),"defined opportunity support")
        if q["defined"]:
            probability(q["native_probability"])
        else:
            need(q["native_probability"] is None,"undefined probability remains absent")
        roster[i]=q
        counts["measured"]+=1
        counts["defined"]+=q["defined"]
        if q["registration_status"]==REGISTERED:
            need(q["defined"] and t-i<=8,"registration requires defined paid query and bounded debt")
            registered.append(i)
            if t not in first:
                first[t]=i
            else:
                counts["duplicate_registered"]+=1
        elif q["defined"]:
            counts["defined_unregistered"]+=1

    # Private selected chronology and exact already-fixed probability, not
    # a recomputation using eventual external labels.
    private={}
    for r in selected:
        need(type(r) is dict and set(r)=={"issue","target","native_probability","shadow_probability",
                                          "personal_bit"},"exact projected selected private row")
        i,t=r["issue"],r["target"]
        need(type(i) is int and type(t) is int and first.get(t)==i and i not in private
             and (not private or i>next(reversed(private))),"earliest selected roster")
        need(probability(r["native_probability"])==probability(roster[i]["native_probability"]),
             "private probability fixed by query before external attachment")
        need(probability(r["shadow_probability"]) in (probability(r["native_probability"]),Fraction(1,2)),
             "shadow is native or fixed analyst constant")
        need(r["personal_bit"] is None or type(r["personal_bit"]) is bool,"explicit personal label")
        need(r["personal_bit"] is None if t>terminal_tick else True,"post-terminal personal bit")
        private[i]=r
    need(set(private)==set(first.values()),"complete earliest-selected private roster")

    expected={i for i,q in roster.items() if q["defined"] and q["target"]<=horizon}
    actual={}
    for e in external:
        need(type(e) is dict and set(e)=={"issue","source","target","arrival","support","wet",
                                          "actual_future_status","actual_future_bit"},
             "exact projected external row")
        i=e["issue"]
        need(type(i) is int and i in expected and i not in actual,"exact external opportunity roster")
        q=roster[i]
        need(all(type(e[k]) is int and e[k]==q[k] for k in ("source","target","arrival","support")),
             "same paid query identity")
        n,w=e["support"],e["wet"]
        need(type(w) is int and 0<=w<=n and Fraction(w+1,n+2)==probability(q["native_probability"]),
             "same native marginal probability")
        label,status=e["actual_future_bit"],e["actual_future_status"]
        if e["target"]>terminal_tick:
            need(status==BEYOND_TERMINAL and label is None,"scheduled-only is not observed")
        elif status==OBSERVED:
            need(type(label) is bool,"observed label is Boolean")
        else:
            need(status==UNAVAILABLE and label is None,"unavailable is not dry")
        actual[i]=e
    need(set(actual)==expected,"no missing in-horizon external opportunity")
    external_dispositions=Counter()
    for i,e in actual.items():
        kind="SELECTED" if i in private else "DUPLICATE_REGISTERED" if i in registered else "DEFINED_UNREGISTERED"
        external_dispositions[kind]+=1
    joined=[dict(r,external_bit=actual[i]["actual_future_bit"] if i in actual else None,
                 external_status=actual[i]["actual_future_status"] if i in actual else "OUTSIDE_DESIGN_HORIZON")
            for i,r in private.items()]
    need(sum(external_dispositions.values())==len(actual) and
         len(first)+counts["duplicate_registered"]==len(registered),"denominator conservation")
    return {"scope":"SUPPLIED_SYNTHETIC_EXTERNAL_OPPORTUNITY_ROSTER_ONLY",
            "measured_queries":counts["measured"],"defined_queries":counts["defined"],
            "registered_including_duplicates":len(registered),"earliest_selected":len(private),
            "duplicate_registered":counts["duplicate_registered"],"defined_unregistered":counts["defined_unregistered"],
            "defined_outside_design_horizon":counts["defined"]-len(expected),
            "external_rows":len(actual),"external_dispositions":dict(external_dispositions),
            "selected_joined":joined,"native_authentication_established":False,
            "motor_effect_established":False,"scientific_verdict":"NOT_ISSUED","activation":"NOT_AUTHORIZED"}
