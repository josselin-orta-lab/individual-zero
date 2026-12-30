"""Engine-free cold reread of the exact stopped internal DEV cohort originals."""
import gzip,json,hashlib,sys,stat
from pathlib import Path
from .cold import check
from .phase_contract import canon,h,need
STATUSES={"NOT_STARTED","ATTEMPT_ENTERED","SEALED_NATIVE_DEV"}
def read(p,limit=1048576):
    s=p.lstat()
    need(stat.S_ISREG(s.st_mode) and not p.is_symlink() and 0<s.st_size<=limit,"unsafe or oversized local file "+p.name)
    raw=p.read_bytes()
    need(len(raw)==s.st_size,"read length changed")
    return raw
def record(p):
    raw=read(p)
    value=json.loads(raw)
    need(raw==canon(value)+b"\n","noncanonical "+p.name)
    return value,raw
def verify(root):
    root=Path(root);need(root.is_dir() and not root.is_symlink(),"missing batch root")
    plan,plan_raw=record(root/"PLAN.json")
    marker,marker_raw=record(root/"REMOTE_MARKER.json")
    binding,binding_raw=record(root/"BINDING.json");delta,delta_raw=record(root/"EXCLUSION_DELTA.json")
    remote_commit=read(root/"REMOTE_COMMIT.txt",128).decode().strip()
    need(len(remote_commit)==40 and all(c in "0123456789abcdef" for c in remote_commit),"invalid remote commit")
    rows=[{"unit":r["unit"],"index":r["index"],"seed":r["seed"]} for r in plan["units"]]
    need(len(rows)==16 and len({r["seed"] for r in rows})==16 and len({r["index"] for r in rows})==16,"roster")
    need(marker["assigned"]==delta["assigned"]==rows and marker["manifest_sha256"]==binding["manifest_sha256"]==h(plan_raw)
         and marker["binding_sha256"]==h(binding_raw) and binding["exclusion_delta_sha256"]==h(delta_raw)
         and marker["source_commit"]==plan["engine_source_commit"] and marker["transport_pins"]==binding["transport_pins"],"custody linkage")
    need(marker["status"]=="CONSUMED_BEFORE_EXPOSURE_NO_RETRY" and delta["status"]=="NO_CONFLICT_IN_REVIEWED_SCOPE"
         and delta["global_freshness"]=="NOT_ESTABLISHED"
         and delta["prior_completed_studies"]==plan["prior_completed_studies"],"custody scope")
    dispositions,disposition_raw=record(root/"DISPOSITIONS.json") if (root/"DISPOSITIONS.json").exists() else (None,None)
    if dispositions is not None:
        need(type(dispositions) is list and len(dispositions)==16 and [r["unit"] for r in dispositions]==[r["unit"] for r in rows]
             and all(r["status"] in STATUSES for r in dispositions),"invalid dispositions")
    reports=[];observed=[];partial=[]
    for i,unit in enumerate(plan["units"]):
        folder=root/("unit-%02d"%i)
        if not folder.exists():
            need(not folder.is_symlink(),"symlink unit")
            observed.append({"unit":unit["unit"],"status":"NOT_STARTED"})
            if dispositions is not None:need(dispositions[i]["status"]=="NOT_STARTED","missing assigned directory")
            continue
        need(folder.is_dir() and not folder.is_symlink(),"invalid unit folder")
        entered,_=record(folder/"ATTEMPT_ENTERED.json")
        need(entered==unit,"attempt allocation mismatch")
        if not (folder/"RECEIPT.json").exists():
            original_path=folder/"ORIGINAL.json.gz"
            if original_path.exists():
                # Preserve the raw bytes and their digest as incomplete, never
                # promote an unsealed prefix to an accepted native original.
                b=read(original_path,64*1024*1024)
                partial.append({"unit":unit["unit"],"gzip_bytes":len(b),"gzip_sha256":h(b)})
            observed.append({"unit":unit["unit"],"status":"ATTEMPT_ENTERED"})
            if dispositions is not None:need(dispositions[i]["status"]=="ATTEMPT_ENTERED","receipt missing")
            continue
        compressed=read(folder/"ORIGINAL.json.gz",plan["max_gzip_bytes_per_unit"])
        with gzip.open(folder/"ORIGINAL.json.gz","rb") as f:raw=f.read(plan["max_original_bytes_per_unit"]+1)
        need(len(raw)<=plan["max_original_bytes_per_unit"] and read(folder/"ORIGINAL.json.gz",plan["max_gzip_bytes_per_unit"])==compressed,"raw bound/reread")
        original=json.loads(raw);need(raw==canon(original)+b"\n","noncanonical original")
        receipt,_=record(folder/"RECEIPT.json")
        expected=check(plan,unit,original)
        expected.update(raw_sha256=h(raw),gzip_sha256=h(compressed),raw_bytes=len(raw),gzip_bytes=len(compressed))
        need(receipt==expected,"original receipt mismatch")
        observed.append({"unit":unit["unit"],"status":"SEALED_NATIVE_DEV"})
        if dispositions is not None:need(dispositions[i]["status"]=="SEALED_NATIVE_DEV","disposition mismatch")
        reports.append({**expected,"block":unit["block"]})
    states=[r["status"] for r in observed]
    # Sequential prefix only. An entered but unsealed unit closes the cohort.
    need(states==sorted(states,key={"SEALED_NATIVE_DEV":0,"ATTEMPT_ENTERED":1,"NOT_STARTED":2}.get) and states.count("ATTEMPT_ENTERED")<=1,"bad sequential prefix")
    block=[]
    for name in ("primary","technical-repeat"):
        r=[x for x in reports if x["block"]==name]
        pos=sum(x["positive_learning_work"] for x in r);zero=sum(x["zero_learning_work_reason_unresolved"] for x in r)
        mixed=sum(x["mixed_paid_decision_zero_learning_admitted_nonterminal"] for x in r)
        cats={k:sum(x["decision_categories"][k] for x in r) for k in ("no_processing_budget","no_funded_score","control_rejected","action_admitted")}
        block.append({"block":name,"assigned":8,"sealed":len(r),"positive_learning_work":pos,"zero_learning_work_reason_unresolved":zero,
                      "mixed_paid_decision_zero_learning_admitted_nonterminal":mixed,"decision_categories":cats,
                      "no_score_below_one_simulated_step_floor":sum(len(x["no_score_below_one_simulated_step_floor_ticks"]) for x in r),
                      "coverage_satisfied":len(r)==8 and cats["no_funded_score"]>0 and cats["control_rejected"]>0})
    complete=dispositions is not None and len(reports)==16 and not (root/"STOP.json").exists()
    status=("DEV_DECISION_BOUNDARY_COVERAGE_PASS" if all(x["coverage_satisfied"] for x in block) else "DEV_INSUFFICIENT_COVERAGE") if complete else "DEV_INCOMPLETE_NO_RETRY"
    return {"schema":"i3-decision-boundary-cold/v1","status":status,"manifest_sha256":h(plan_raw),"marker_sha256":h(marker_raw),
            "remote_commit":remote_commit,"assigned":16,"sealed":len(reports),"motor_ticks":sum(r["steps"] for r in reports),
            "dispositions":observed,"blocks":block,"receipts":reports,"partial_originals":partial,"scientific_verdict":"NOT_ISSUED","external_independence":"NOT_ESTABLISHED"}
if __name__=="__main__":
    print(canon(verify(sys.argv[1])).decode())
