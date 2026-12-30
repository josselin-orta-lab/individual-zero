"""Independent native funding-phase reduction: stdlib only, never opens engine."""
import json,math,hashlib
from collections import Counter
TOL=1e-10
WORK=("cycles","simulated_steps","memory_items","replays")
CHANNELS=("energy","vigilance")
FIELDS=("requested","paid","unpaid")
BASE=("t","action","param","option","body","pos","dead")
def need(ok,msg):
    if not ok:raise ValueError(msg)
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
def h(b):return hashlib.sha256(b).hexdigest()
def digest(x):return h(canon(x))
def same(a,b):
    return type(a) in (float,int) and type(b) in (float,int) and math.isfinite(a) and math.isfinite(b) and abs(a-b)<=TOL
def body(x):
    need(type(x) is list and len(x)==5 and all(type(v) in (int,float) and math.isfinite(v) and 0<=v<=100 for v in x),"invalid body")
    return x
def vector(a,b):return all(same(x,y) for x,y in zip(body(a),body(b)))
def cost(l,w):
    need(type(w) is dict and set(w)==set(WORK) and all(type(v) is int and v>=0 for v in w.values()),"work shape")
    return {"energy":l["energy_per_cycle"]*w["cycles"]+l["energy_per_simulated_step"]*w["simulated_steps"]+l["energy_per_memory_item"]*w["memory_items"]+l["energy_per_replay"]*w["replays"],
            "vigilance":l["vigilance_per_cycle"]*w["cycles"]+l["vigilance_per_simulated_step"]*w["simulated_steps"]+l["vigilance_per_replay"]*w["replays"]}
def phase(p,l):
    need(type(p) is dict and set(p)=={"work","accounting","body_before","body_after_debit"},"phase shape")
    bill=cost(l,p["work"]);a=p["accounting"];before=body(p["body_before"]);after=body(p["body_after_debit"])
    need(type(a) is dict and set(a)==set(CHANNELS),"accounting channels")
    expected=before[:]
    for c,i in (("energy",0),("vigilance",4)):
        need(type(a[c]) is dict and set(a[c])==set(FIELDS),"accounting fields")
        need(same(a[c]["requested"],bill[c]) and same(a[c]["paid"],bill[c]) and same(a[c]["unpaid"],0.) and bill[c]<=before[i]+TOL,"actual payment mismatch")
        expected[i]-=bill[c]
    need(all(same(x,y) for x,y in zip(expected,after)),"phase body debit mismatch")
    return p["work"],a
def check(plan,unit,out):
    m=out["manifest"];src=m["source"];trace=out["trace"]
    need(m["schema"]=="i3-life-manifest/v2" and m["execution_model"]=="i3-funded-v2" and m["protocol"]==plan["schema"],"manifest scope")
    need(set(m)=={"schema","execution_model","protocol","source","python","world","world_sha256","genome","life_seed","horizon"} and m["python"]==plan["python"],"unexpected policy/runtime manifest")
    need(m["world"]==unit["world"] and m["world_sha256"]==unit["world_sha256"]==digest(m["world"]),"world identity")
    need(m["genome"]==plan["genome"] and out["genome"]==plan["genome_sha256"]==digest(m["genome"]),"genome identity")
    need(src["sha256"]==plan["engine_source_sha256"]==digest(src["files"]) and len(src["files"])==plan["engine_files"] and src["git_head"]==plan["engine_source_commit"] and src["working_tree_dirty"] is False,"source identity")
    need(m["life_seed"]==out["life_seed"]==unit["seed"] and m["horizon"]==out["horizon"]==plan["horizon"] and out["world"]==m["world"]["name"],"life identity")
    need(out["manifest_id"]==digest(m),"manifest seal")
    need(type(trace) is list and 0<len(trace)==out["steps_lived"]<=plan["horizon"],"trace length")
    l=m["world"]["laws"]
    for k in ("energy_per_cycle","energy_per_simulated_step","energy_per_memory_item","energy_per_replay","vigilance_per_cycle","vigilance_per_simulated_step","vigilance_per_replay"):
        need(type(l[k]) in (int,float) and math.isfinite(l[k]) and l[k]>=0,"law value")
    previous=m["world"]["body"];evidence=out["manifest_id"]
    head=h(json.dumps([out["genome"],out["world"],out["life_seed"],out["horizon"]],separators=(",",":")).encode())
    totals={c:{k:0. for k in FIELDS} for c in CHANNELS};actions=Counter();updates=replays=zero=0
    for tick,r in enumerate(trace,1):
        need(type(r["t"]) is int and r["t"]==tick and not (tick<len(trace) and r["dead"]),"trace discontinuity or after death")
        need(r["dead"]==[name for name,i in (("zero_food",1),("zero_water",2),("zero_integrity",3)) if body(r["body"])[i]<=0.0],"death cause/body mismatch")
        need(r["action"] in (None,"se_deplacer","collecter","manger","boire","dormir","attendre"),"unknown action")
        p=r["funding_phases"];need(set(p)=={"decision","learning"},"missing distinct phases")
        dw,da=phase(p["decision"],l);lw,la=phase(p["learning"],l)
        need(vector(p["decision"]["body_before"],previous),"prior/post continuity")
        need(vector(p["learning"]["body_after_debit"],r["body"]),"learning post-body mismatch")
        need(r["cognitive_work"]=={k:dw[k]+lw[k] for k in WORK},"work aggregation")
        acct=r["cognitive_accounting"]
        need(set(acct)==set(CHANNELS) and all(set(acct[c])==set(FIELDS) for c in CHANNELS),"aggregate shape")
        for c in CHANNELS:
            for k in FIELDS:
                need(same(acct[c][k],da[c][k]+la[c][k]),"phase aggregation mismatch");totals[c][k]+=acct[c][k]
        paid=any(lw.values())
        need(not paid or lw["cycles"]>=2,"learning base work missing")
        need(not r["dead"] or not paid,"post-terminal learning")
        updates+=int(paid);zero+=int(not paid);replays+=lw["replays"]
        actions[r["action"] if r["action"] is not None else "physical_inactivity"]+=1
        base={k:r[k] for k in BASE}
        head=h((head+json.dumps(base,separators=(",",":"),sort_keys=True)).encode())
        evidence=digest({"previous":evidence,"record":base,"work":r["cognitive_work"],"accounting":acct,"funding_phases":p})
        previous=r["body"]
    a=out["cognitive_accounting"];dead=trace[-1]["dead"]
    need(out["death_causes"]==dead and out["terminal"]==("dead" if dead else "censored"),"terminal mismatch")
    need(bool(dead) or len(trace)==plan["horizon"],"incomplete nonterminal")
    need(out["final_body"]==[round(x,6) for x in previous] and out["actions"]==dict(sorted(actions.items())),"summary mismatch")
    need(a["schema"]=="i3-cognitive-funding/v2" and a["status"]=="SETTLED_FOR_DECLARED_WORK","accounting schema/status")
    need(a["learning_updates"]==updates and a["replays_executed"]==replays and a["inactive_steps"]==actions["physical_inactivity"] and a["shortfall_steps"]==0 and a["pending_replays"]==a["pending_energy"]==a["pending_vigilance"]==0,"aggregate learning/accounting")
    need(all(same(a["totals"][c][k],totals[c][k]) for c in CHANNELS for k in FIELDS),"payment total")
    need(out["drinks"]==actions["boire"] and out["meals"]==actions["manger"] and out["first_drink_step"]==next((r["t"] for r in trace if r["action"]=="boire"),None),"resource summary")
    need(out["trace_head"]==head and out["evidence_head"]==digest({"previous":evidence,"terminal":out["terminal"],"accounting":a}),"terminal trace/evidence seal")
    return {"status":"PHASE_ACCOUNTED_DEV_ONLY","unit":unit["unit"],"steps":len(trace),"positive_learning_work":updates,"zero_learning_work_reason_unresolved":zero,"terminal":out["terminal"],"paid_totals":totals}
