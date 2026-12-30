"""Engine-free cold decision-boundary coverage; previous funding contract copied exactly."""
from .funding_contract import check as verify_funding,CATEGORIES
from .phase_contract import need
def check(plan,unit,out):
    base=verify_funding(plan,unit,out)
    laws=out["manifest"]["world"]["laws"]
    no_score=[];controls=[];below=[]
    for r in out["trace"]:
        label=r["info"]["funding"];d=r["funding_phases"]["decision"]
        if label=="NO_FUNDED_SCORE":
            # The prior funding contract has already checked paid 3-cycle
            # processing, no scores, no admitted motor, exact raw witness.
            no_score.append(r["t"])
            actual=d["body_after_debit"]
            if actual[0]<laws["energy_per_simulated_step"] or actual[4]<laws["vigilance_per_simulated_step"]:
                below.append(r["t"])
        elif label=="NO_FUNDED_MOTOR":
            # Prior contract verifies nonempty paid scores and every original
            # control rejected in order. No inference of voluntary refusal.
            controls.append(r["t"])
    need(len(no_score)==base["decision_categories"]["no_funded_score"] and len(controls)==base["decision_categories"]["control_rejected"],"decision coverage counts")
    base.update(status="DECISION_BOUNDARY_WITNESSED_DEV_ONLY",
       no_funded_score_ticks=no_score,control_rejected_ticks=controls,
       no_score_below_one_simulated_step_floor_ticks=below,
       control_rejection_why="NOT_ESTABLISHED",voluntary_refusal="NOT_ESTABLISHED")
    return base
