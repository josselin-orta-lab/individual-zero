"""Engine-free cold reduction of funding categories and mixed-phase coverage.

The phase contract is copied byte-exact from the consumed prior DEV study.
Observer info/witnesses are raw-custodied observations, not in evidence_head.
"""
import math
from collections import Counter
from .phase_contract import check as verify_phases,canon,h,need,body,vector
CATEGORIES={"NO_PROCESSING_BUDGET":"no_processing_budget","NO_FUNDED_SCORE":"no_funded_score",
            "NO_FUNDED_MOTOR":"control_rejected","FUNDED":"action_admitted"}
FAMILIES={"resource","movement","exploration","rest"}
def count(x):return type(x) is int and x>=0
def number(x):return type(x) in (int,float) and math.isfinite(x)
def score_equal(a,b):return number(a) and number(b) and abs(a-b)<=1e-9
def check(plan,unit,out):
    base=verify_phases(plan,unit,out)
    need(out.get("effect_readout")=="full" and out.get("score_addend_mode")=="normal","observer reference scope")
    observer=out.get("observer_full_competition")
    need(type(observer) is dict and observer.get("schema")=="i3-p5e-full-paid-competition/v1"
         and observer.get("status")=="DEVELOPMENT_ONLY_EXTERNAL_WITNESS","competition witness absent")
    rows=observer.get("steps");trace=out["trace"]
    need(type(rows) is list and len(rows)==len(trace),"competition/trace coverage")
    summary=Counter();fam_off=Counter();fam_scored=Counter();mixed=[]
    for tick,(r,row) in enumerate(zip(trace,rows),1):
        info=r["info"];d=info["observer"];work=r["funding_phases"]["decision"]["work"]
        lw=r["funding_phases"]["learning"]["work"];funding=info["funding"]
        need(funding in CATEGORIES and d["decision_outcome"]==CATEGORIES[funding]==row["decision_outcome"]
             and row["funding"]==funding and row["step_observation"]=="POST_DECISION_PRE_PHYSICS","funding category link")
        need(vector(row["body_before_decision"],r["funding_phases"]["decision"]["body_before"])
             and vector(d["pre_body"],row["body_before_decision"]) and row["paid_decision_work"]==work
             and row["chosen_option"]==r["option"]==info["option"] and row["physical_action"]==r["action"]
             and row["physical_param"]==r["param"],"observer/native identity link")
        offered=d["offered_options"];scored=d["scored_options"];rejected=d["rejected_controls"]
        need(all(count(x) for x in (offered,scored,rejected)) and rejected<=scored<=offered,"invalid option counts")
        need(row["offered_options"]==offered and row["scored_options"]==scored,"score count link")
        for field,total,target in (("offered_families",offered,fam_off),("scored_families",scored,fam_scored)):
            v=d[field];need(type(v) is dict and set(v)==FAMILIES and all(count(x) for x in v.values()) and sum(v.values())==total and row[field]==v,"family counts")
            target.update(v)
        witness=d["score_witness"];need(type(witness) is list and len(witness)==scored and row["paid_option_scores"]==witness,"paid score witness link")
        names=[]
        for entry in witness:
            name=entry["option"];need(type(name) is str and name not in names,"duplicate paid score");names.append(name)
            need(all(number(entry[k]) for k in ("base_return","curiosity_bonus_applied","risk_penalty_applied","total_score","curiosity_bonus_computed","risk_penalty_computed")),"nonfinite score")
            need(score_equal(entry["total_score"],entry["base_return"]+entry["curiosity_bonus_applied"]+entry["risk_penalty_applied"])
                 and score_equal(entry["curiosity_bonus_applied"],entry["curiosity_bonus_computed"])
                 and score_equal(entry["risk_penalty_applied"],entry["risk_penalty_computed"]),"paid score arithmetic")
        comp=row["competition"]
        need(comp==d.get("competition_witness"),"competition witness link")
        if funding in ("NO_PROCESSING_BUDGET","NO_FUNDED_SCORE"):
            need(comp is None and scored==0 and rejected==0 and r["action"] is None and r["option"] is None,"pre-control category inconsistent")
            if funding=="NO_PROCESSING_BUDGET":need(offered==0 and not any(work.values()),"unfunded processing has work")
            else:need(work["cycles"]==3,"base processing work differs")
        else:
            need(type(comp) is dict and scored>0 and comp["scored_order"]==names,"competition set")
            winner=comp["winner_before_control"];order=comp["control_order"];attempts=comp["control_attempts"]
            need(winner in names and type(order) is list and len(order)==len(names) and set(order)==set(names) and order[0]==winner
                 and type(attempts) is list and len(attempts)<=len(order),"control order")
            need([x["option"] for x in attempts]==order[:len(attempts)] and all(type(x.get("admitted")) is bool for x in attempts),"attempt order/shape")
            need(count(comp["paid_competition_cycles"]) and work["cycles"]==3+comp["paid_competition_cycles"],"competition cycles differ from actual declared work")
            expected_order=[winner]+[x["option"] for x in sorted(witness,key=lambda x:-x["total_score"]) if x["option"]!=winner]
            need(order==expected_order,"ranked control order differs")
            ties=comp["tie_candidates"]
            need(type(ties) is list and ties==sorted(set(ties)) and winner in ties and set(ties)<=set(names)
                 and comp["selection_mechanism"] in ("threshold_crossing","raw_score_fallback"),"competition selection witness")
            if comp["selection_mechanism"]=="raw_score_fallback":
                best=max(x["total_score"] for x in witness)
                need(ties==sorted(x["option"] for x in witness if x["total_score"]>=best-1e-12),"fallback tie set differs")
            admissions=[x for x in attempts if x["admitted"]]
            need(rejected==len(attempts)-len(admissions),"rejected count")
            if funding=="FUNDED":
                need(len(admissions)==1 and attempts[-1]==admissions[0] and comp["status"]=="ACTION_ADMITTED"
                     and comp["final_admitted_option"]==admissions[0]["option"]==r["option"]
                     and comp["final_admitted_action"]==r["action"]==d["admitted_action"] and r["action"] is not None,"native admission mismatch")
            else:
                need(not admissions and len(attempts)==len(order) and comp["status"]=="ALL_CONTROLS_REJECTED"
                     and comp["final_admitted_option"] is None and r["action"] is None and r["option"] is None,"control-rejected mismatch")
        if funding=="FUNDED" and not r["dead"] and any(work.values()) and not any(lw.values()):
            mixed.append(tick)
        summary[CATEGORIES[funding]]+=1
        summary["offered_options"]+=offered;summary["scored_options"]+=scored;summary["rejected_controls"]+=rejected
    aggregate=out["observer_decision_diagnostics"]
    for k in (*CATEGORIES.values(),"offered_options","scored_options","rejected_controls"):
        need(count(aggregate[k]) and aggregate[k]==summary[k],"decision diagnostics aggregate")
    for field,v in (("offered_families",fam_off),("scored_families",fam_scored)):
        need(aggregate[field]=={k:v[k] for k in FAMILIES},"diagnostics family aggregate")
    base.update(status="FUNDING_BOUNDARY_WITNESSED_DEV_ONLY",mixed_paid_decision_zero_learning_admitted_nonterminal=len(mixed),
                mixed_ticks=mixed,decision_categories={k:summary[k] for k in CATEGORIES.values()},
                observer_link="RAW_CUSTODIED_NOT_NATIVE_EVIDENCE_HEAD",voluntary_refusal="NOT_ESTABLISHED")
    return base
