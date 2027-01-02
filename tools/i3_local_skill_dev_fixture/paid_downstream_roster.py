"""Supplied synthetic downstream endpoint accounting, not an outcome effect.

Keep the denominator of planned contexts intact. A matched arithmetic paid
content pair is only a prerequisite for comparing a later supplied decision
and bodily state. Missing or terminal-supply evidence is never a zero score.
No action is forced, no cost/benefit scalar or native authentication follows.
"""
from collections import Counter
import json
from hashlib import sha256
from . import prequote_context_roster as R
from . import paid_pair_boundary as B


def digest(row):
    return sha256(json.dumps(row,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()


CHANNELS=("energy","food","water","integrity","vigilance")
ACTIONS=("se_deplacer","collecter","manger","boire","dormir","attendre")


def body(v):
    B.need(type(v) is dict and set(v)==set(CHANNELS),"exact supplied five-channel body")
    B.need(all(B.rational(v[k])<=100 for k in CHANNELS),"bounded supplied channels")


def review_outcome(row,entry,receipt):
    B.need(type(row) is dict and set(row)=={"pair","occurrence","arm","receipt_sha256",
           "status","tick","action","body_before","body_after","step_head"},"exact downstream row")
    p=entry["context"]
    b=receipt["receipt"]
    B.need((row["pair"],row["occurrence"],row["arm"])==(p["pair"],p["occurrence"],b["arm"])
           and row["receipt_sha256"]==digest(receipt),"exact supplied receipt binding")
    tick=row["tick"]
    B.need(type(tick) is int and p["issue_tick"]<tick<=entry["endpoint_tick"],"strict later endpoint")
    B.need(B.sha(row["step_head"]),"supplied endpoint head")
    status=row["status"]
    if status=="OBSERVED_SUPPLIED_DECISION":
        B.need(tick==entry["endpoint_tick"] and (row["action"] is None or
               (type(row["action"]) is str and row["action"] in ACTIONS)),
               "exact planned decision observation")
        body(row["body_before"])
        body(row["body_after"])
    else:
        B.need(status in ("SUPPLIED_DEATH_BEFORE_ENDPOINT","END_OF_SUPPLY_BEFORE_ENDPOINT")
               and tick<entry["endpoint_tick"] and
               row["action"] is row["body_before"] is row["body_after"] is None,
               "terminal supply is not a decision, zero body, or native death proof")
    return status


def review(planned,receipts,outcomes):
    B.need(type(planned) is list and 0<len(planned)<=4096 and type(outcomes) is list
           and len(outcomes)<=2*len(planned),"bounded supplied downstream roster")
    expected={}
    for entry in planned:
        B.need(type(entry) is dict and set(entry)=={"context","endpoint_tick"},"exact endpoint plan")
        p=entry["context"]
        R.context_digest(p)
        end=entry["endpoint_tick"]
        B.need(type(end) is int and p["issue_tick"]<end<=48,"explicit later endpoint")
        k=(p["pair"],p["occurrence"])
        B.need(k not in expected,"duplicate endpoint plan")
        expected[k]=entry
    paid=R.review([entry["context"] for entry in planned],receipts)
    by_receipt={(w["receipt"]["pair"],w["receipt"]["occurrence"],w["receipt"]["arm"]):w
                for w in receipts}
    by_outcome={}
    arm_st=Counter()
    for row in outcomes:
        B.need(type(row) is dict and all(type(row.get(k)) is str for k in ("pair","occurrence","arm")),
               "outcome identity")
        k=(row["pair"],row["occurrence"],row["arm"])
        B.need(k in by_receipt and k[:2] in expected and k not in by_outcome,
               "unique supplied outcome linked to existing arm")
        status=review_outcome(row,expected[k[:2]],by_receipt[k])
        by_outcome[k]=row
        arm_st[status]+=1
    arm_st["MISSING_ENDPOINT_WITNESS"]=2*len(expected)-len(by_outcome)
    states=Counter()
    observed=[]
    for k,entry in sorted(expected.items()):
        rs=[by_receipt[k+(a,)] for a in B.ARMS if k+(a,) in by_receipt]
        bound=R.review([entry["context"]],rs)["bound_planned_roster"]
        if bound["synthetic_matched_occurrences"]!=1:
            states["NO_MATCHED_PAID_CONTEXT"]+=1
            continue
        arms=[by_outcome.get(k+(a,)) for a in B.ARMS]
        if any(x is None for x in arms):
            states["MATCHED_PAID_MISSING_ENDPOINT"]+=1
        elif any(x["status"]!="OBSERVED_SUPPLIED_DECISION" for x in arms):
            states["MATCHED_PAID_TERMINAL_SUPPLY"]+=1
        else:
            states["MATCHED_PAID_BOTH_ENDPOINTS_SUPPLIED"]+=1
            # Retain exact observations but no scalar score or causal claim.
            observed.append({"pair":k[0],"occurrence":k[1],"endpoint_tick":entry["endpoint_tick"],
                             "visible":arms[0],"masked":arms[1],
                             "same_supplied_action":arms[0]["action"]==arms[1]["action"]})
    B.need(sum(states.values())==len(expected) and sum(arm_st.values())==2*len(expected),
           "denominator conservation")
    return {"scope":"SUPPLIED_SYNTHETIC_LATER_ENDPOINT_ROSTER_ONLY",
            "planned_occurrences":len(expected),"planned_arm_endpoints":2*len(expected),
            "supplied_arm_endpoints":len(outcomes),"arm_dispositions":dict(arm_st),
            "pair_dispositions":dict(states),"observed_matched_pairs":observed,
            "paid_context_summary":paid,"native_payment_established":False,
            "native_endpoint_authenticity_established":False,"motor_effect_established":False,
            "scientific_verdict":"NOT_ISSUED","activation":"NOT_AUTHORIZED"}
