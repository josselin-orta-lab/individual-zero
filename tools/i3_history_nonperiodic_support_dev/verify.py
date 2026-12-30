"""Engine-free cold reread of the exact stopped internal DEV cohort originals."""
import gzip,json,hashlib,sys,stat
from pathlib import Path
from .cold import check,summarize,pair_check
from .roster import assigned,check_plan_pairs,UNIT_COUNT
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
    rows=assigned(plan["units"]);check_plan_pairs(plan)
    need(marker["assigned"]==delta["assigned"]==rows and marker["manifest_sha256"]==binding["manifest_sha256"]==h(plan_raw)
         and marker["binding_sha256"]==h(binding_raw) and binding["exclusion_delta_sha256"]==h(delta_raw)
         and marker["source_commit"]==plan["engine_source_commit"] and marker["transport_pins"]==binding["transport_pins"],"custody linkage")
    need(marker.get("schema")=="i3-history-nonperiodic-support-consumed/v1" and marker.get("ref")==plan["custody"]["claim_ref"] and binding.get("schema")=="i3-history-nonperiodic-support-binding/v1" and delta.get("schema")=="i3-history-nonperiodic-support-exclusions/v1","paired custody namespace differs")
    need(marker["status"]=="CONSUMED_BEFORE_EXPOSURE_NO_RETRY" and delta["status"]=="NO_CONFLICT_IN_REVIEWED_SCOPE"
         and delta["global_freshness"]=="NOT_ESTABLISHED"
         and delta["prior_completed_studies"]==plan["prior_completed_studies"],"custody scope")
    dispositions,disposition_raw=record(root/"DISPOSITIONS.json") if (root/"DISPOSITIONS.json").exists() else (None,None)
    if dispositions is not None:
        need(type(dispositions) is list and len(dispositions)==UNIT_COUNT and [r["unit"] for r in dispositions]==[r["unit"] for r in rows]
             and all(r["status"] in STATUSES for r in dispositions),"invalid dispositions")
    reports=[];observed=[];partial=[];pairs=[];previous=None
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
        env_file=folder/"PROFILE.json";env_raw=read(env_file,plan["max_profile_bytes_per_unit"]);env=json.loads(env_raw);need(env_raw==canon(env)+b"\n","profile envelope encoding")
        expected=check(plan,unit,original,env,h(raw),h(compressed))
        expected.update(raw_sha256=h(raw),gzip_sha256=h(compressed),raw_bytes=len(raw),gzip_bytes=len(compressed))
        need(receipt==expected,"original receipt mismatch")
        observed.append({"unit":unit["unit"],"status":"SEALED_NATIVE_DEV"})
        if dispositions is not None:need(dispositions[i]["status"]=="SEALED_NATIVE_DEV","disposition mismatch")
        reports.append({**expected,"block":unit["block"]})
        if i%2==0:previous=(original,expected)
        else:
            need(previous is not None,"missing earlier paired arm")
            row=pair_check(previous[0],original,previous[1],expected);pairs.append(row);previous=None
            if row["status"]=="NATIVE_NORMALIZED_DIVERGENCE":need(all(x["status"]=="NOT_STARTED" for x in dispositions[i+1:]) if dispositions is not None else all(not (root/("unit-%02d"%j)).exists() for j in range(i+1,UNIT_COUNT)),"execution continued after paired divergence")
    states=[r["status"] for r in observed]
    # Sequential prefix only. An entered but unsealed unit closes the cohort.
    need(states==sorted(states,key={"SEALED_NATIVE_DEV":0,"ATTEMPT_ENTERED":1,"NOT_STARTED":2}.get) and states.count("ATTEMPT_ENTERED")<=1,"bad sequential prefix")
    complete=dispositions is not None and len(reports)==UNIT_COUNT and not (root/"STOP.json").exists()
    summary=summarize(plan,pairs,complete)
    return {"schema":"i3-history-nonperiodic-support-cold/v1",**summary,"manifest_sha256":h(plan_raw),"marker_sha256":h(marker_raw),"remote_commit":remote_commit,"assigned":UNIT_COUNT,"sealed":len(reports),"motor_ticks":sum(r["steps"] for r in reports),"dispositions":observed,"pairs":pairs,"receipts":reports,"partial_originals":partial}
if __name__=="__main__":
    print(canon(verify(sys.argv[1])).decode())
