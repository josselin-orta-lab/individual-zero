"""Read-only declared origin schedules from the 39 exact DEV PLAN files.

This checks structural schedule identity, not numeric allocation freshness,
stored native outcomes, runtime stock or the cause of prior stops.
"""
from hashlib import sha256,sha1
import json
from pathlib import Path
import sys
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev import schedule_structures as P

ROSTER_SHA="21131e1d9f9aff680e19d1ed3ca5bc952e455980aed86aeb735ae438b71a4bc3"
ORIGIN_SHA="7d30f9c6329c477e64ac4d3a673f0589c14d98cd508bfc2c72b23fb3839786ab"
LEGACY_SHA="ce6ec324ff1c33ace524ed056b1637efdca65c0ea693932b2e163e8a5b424d6d"


def need(ok,message):
    if not ok:
        raise ValueError(message)


def set_sha(values):
    return sha256(P.prior.canon(sorted(values))).hexdigest()


def origin_schedule(world):
    spawn=world["spawn"]
    need(type(spawn) is list and len(spawn)==2 and all(type(x) is int for x in spawn),"exact origin")
    water=world["water"]
    sources={tuple(pos):v for pos,v in water}
    need(len(sources)==len(water) and tuple(spawn) in sources,"one declared origin water source")
    stock=sources[tuple(spawn)]["stock"]
    rows=[x for x in world["changes"] if x[1]=="water_stock" and x[2]==spawn]
    need([x[0] for x in rows]==list(range(1,49)) and all(type(x[0]) is int for x in rows),
         "full declared origin clock")
    sequence=tuple([stock]+[x[3] for x in rows[:-1]])
    need(all(type(x) is int and x in (0,1) for x in sequence) and len(sequence)==48,
         "exact binary initial and 47 transition stocks")
    need(type(rows[-1][3]) is int and rows[-1][3] in (0,1),"binary post-horizon update")
    return sequence


def history(directory):
    raw=(directory/"roster.json").read_bytes()
    need(sha256(raw).hexdigest()==ROSTER_SHA,"exact verified 39-plan roster")
    roster=json.loads(raw)
    need(type(roster) is list and len(roster)==39,"exact historical plan roster")
    old=P.prior_roster()
    stopped={tuple(q) for c in P.design()["cells"] for q in c["origin_profiles"].values()}
    need(len(old)==1095 and len(stopped)==320 and not old&stopped,"legacy structural exclusion roster")
    legacy=old|stopped
    need(set_sha(legacy)==LEGACY_SHA,"reproduced legacy structural digest")
    known=set()
    report=[]
    for i,r in enumerate(roster):
        plan=(directory/f"plans/{i}.json").read_bytes()
        need(sha256(plan).hexdigest()==r["plan_sha256"]
             and sha1(f"blob {len(plan)}\0".encode()+plan).hexdigest()==r["blob"],"exact plan bytes")
        p=json.loads(plan)
        units=p["units"]
        h=p["horizon"]
        need(type(h) is int and type(units) is list and units,"declared plan horizon/roster")
        row={"plan_index":i,"study":r["study"],"plan_sha256":r["plan_sha256"],
             "plan_blob":r["blob"],"horizon":h,"assigned_units":len(units)}
        if h!=48:
            row.update(status="OTHER_HORIZON_OUTSIDE_COMPARISON",unique_origin_sequences=None,
                       legacy_overlap=None)
        else:
            group={origin_schedule(u["world"]) for u in units}
            need(not group&known,"historical whole-origin overlap unexpectedly present")
            known|=group
            row.update(status="FULL_48_CAPTURE_DECLARED_ORIGIN_SCHEDULES",
                       unique_origin_sequences=len(group),legacy_overlap=len(group&legacy))
        report.append(row)
    need(legacy<=known and len(known)==1991 and set_sha(known)==ORIGIN_SHA,"exact inclusive known 48-capture roster")
    return known,{"scope":"READ_ONLY_DECLARED_48_CAPTURE_ORIGIN_HISTORY_NOT_NATIVE_OR_NUMERIC_FRESHNESS",
            "roster_sha256":ROSTER_SHA,"plans_verified":39,"plans_horizon_48":27,
            "other_horizon_plans":12,"legacy_structural_sequences":1415,"legacy_sequence_sha256":LEGACY_SHA,
            "full_declared_origin_sequences":len(known),"full_sequence_sha256":ORIGIN_SHA,
            "legacy_and_direct_intersection":len(known&legacy),"direct_only_sequences":len(known-legacy),
            "legacy_only_sequences":len(legacy-known),"plans":report,
            "actual_runtime_stock_replayed":False,"global_structural_freshness":"NOT_ESTABLISHED",
            "numeric_allocation_freshness":"NOT_ESTABLISHED","scientific_verdict":"NOT_ISSUED",
            "activation":"NOT_AUTHORIZED"}


if __name__=="__main__":
    print(json.dumps(history(Path(sys.argv[1]))[1],sort_keys=True,indent=2))
