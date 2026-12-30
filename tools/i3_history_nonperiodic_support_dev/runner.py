"""One-shot ordinary native DEV transport; no M11 or science admission."""
import base64,gzip,hashlib,json,os,re,sys,subprocess
from pathlib import Path
from urllib.request import build_opener,Request,HTTPRedirectHandler
from .cold import check,envelope,pair_check
from .roster import assigned as roster,check_plan_pairs,COORD_COUNT,UNIT_COUNT
from .plan import plan,canonical,h,spec
REPO="josselin-orta-lab/individual-zero"
REF="refs/heads/i3-dev-history-nonperiodic-support-20261230-consumed-once"
ORIGINALS_REF="refs/heads/i3-dev-history-nonperiodic-support-20261230-originals"
STUDY="docs/research/studies/i3-native-history-nonperiodic-support-dev-20261230"
MARKER=STUDY+"/CONSUMED_ONCE.json"
PLAN_PATH=STUDY+"/PLAN.json"
HISTORY_PATH=STUDY+"/HISTORY_CANDIDATE_SCAN.json"
PAYLOAD_PATH=STUDY+"/RESTORED_PAYLOAD_SCAN.json"
SHADOW_PATH="docs/research/studies/i3-internal-eleven-cohort-ledger-20261230/COHORT_LEDGER.json"
TOOLS="tools/i3_history_nonperiodic_support_dev/"
PRIOR_STUDIES={
    "i3-native-phase-settlement-dev-20261230/v1":(
        "refs/heads/i3-dev-phase-settlement-20261230-consumed-once",
        "refs/heads/i3-dev-phase-settlement-20261230-originals",
        "docs/research/studies/i3-native-phase-settlement-dev-20261230/originals/PLAN.json"),
    "i3-native-funding-boundary-dev-20261230/v1":(
        "refs/heads/i3-dev-funding-boundary-20261230-consumed-once",
        "refs/heads/i3-dev-funding-boundary-20261230-originals",
        "docs/research/studies/i3-native-funding-boundary-dev-20261230/originals/PLAN.json"),
    "i3-native-decision-boundary-dev-20261230/v1":(
        "refs/heads/i3-dev-decision-boundary-20261230-consumed-once",
        "refs/heads/i3-dev-decision-boundary-20261230-originals",
        "docs/research/studies/i3-native-decision-boundary-dev-20261230/originals/PLAN.json"),
    "i3-native-funded-prefix-dev-20261230/v1":(
        "refs/heads/i3-dev-funded-prefix-20261230-consumed-once",
        "refs/heads/i3-dev-funded-prefix-20261230-originals",
        "docs/research/studies/i3-native-funded-prefix-dev-20261230/originals/PLAN.json"),
    "i3-native-learning-transition-dev-20261230/v1":(
        "refs/heads/i3-dev-learning-transition-20261230-consumed-once",
        "refs/heads/i3-dev-learning-transition-20261230-originals",
        "docs/research/studies/i3-native-learning-transition-dev-20261230/originals/PLAN.json"),
    "i3-native-birth-site-return-dev-20261230/v1":(
        "refs/heads/i3-dev-birth-site-return-20261230-consumed-once",
        "refs/heads/i3-dev-birth-site-return-20261230-originals",
        "docs/research/studies/i3-native-birth-site-return-dev-20261230/originals/PLAN.json"),
    "i3-native-history-score-dev-20261230/v1":(
        "refs/heads/i3-dev-history-score-20261230-consumed-once",
        "refs/heads/i3-dev-history-score-20261230-originals",
        "docs/research/studies/i3-native-history-score-dev-20261230/originals/PLAN.json"),
    "i3-native-history-profile-pair-dev-20261230/v1":(
        "refs/heads/i3-dev-history-profile-pair-20261230-consumed-once",
        "refs/heads/i3-dev-history-profile-pair-20261230-originals",
        "docs/research/studies/i3-native-history-profile-pair-dev-20261230/originals/PLAN.json"),
    "i3-native-history-periodic-pair-dev-20261230/v1":(
        "refs/heads/i3-dev-history-periodic-pair-20261230-consumed-once",
        "refs/heads/i3-dev-history-periodic-pair-20261230-originals",
        "docs/research/studies/i3-native-history-periodic-pair-dev-20261230/originals/PLAN.json"),
    "i3-native-history-return-support-dev-20261230/v1":(
        "refs/heads/i3-dev-history-return-support-20261230-consumed-once",
        "refs/heads/i3-dev-history-return-support-20261230-originals",
        "docs/research/studies/i3-native-history-return-support-dev-20261230/originals/PLAN.json"),
    "i3-native-history-mixed-support-dev-20261230/v1":(
        "refs/heads/i3-dev-history-mixed-support-20261230-consumed-once",
        "refs/heads/i3-dev-history-mixed-support-20261230-originals",
        "docs/research/studies/i3-native-history-mixed-support-dev-20261230/originals/PLAN.json"),
}
PIN_FILES=tuple(TOOLS+n for n in ("plan.py","cold.py","history_contract.py","funding_contract.py","phase_contract.py","runner.py","verify.py","roster.py","coverage.py","schedule.py","__init__.py"))+("tools/i3_history_representation_probe.py","tools/i3_history_representation_cold.py","tools/i3_history_profile_pair_dev/roster.py","tools/i3_history_periodic_pair_dev/roster.py","tools/i3_history_return_support_dev/roster.py","tools/i3_history_mixed_support_dev/roster.py","tools/i3_history_mixed_support_posthoc.py")
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*a,**k):return None
def need(ok,msg):
    if not ok:raise PermissionError(msg)
def get(path):
    url="https://api.github.com/repos/"+REPO+path
    with build_opener(NoRedirect()).open(Request(url,headers={"Accept":"application/vnd.github+json","User-Agent":"i3-history-nonperiodic-support-dev"}),timeout=30) as r:
        need(r.status==200 and r.geturl()==url,"foreign or failed readback")
        raw=r.read(1000001);need(len(raw)<=1000000,"readback bound")
        return json.loads(raw)
def canonical_read(raw):
    data=json.loads(raw)
    need(raw==canonical(data)+b"\n","noncanonical input")
    return data
def sha1(x):return type(x) is str and re.fullmatch(r"[a-f0-9]{40}",x) is not None
def sha256(x):return type(x) is str and re.fullmatch(r"[a-f0-9]{64}",x) is not None
def pin_files():
    here=Path(__file__).resolve().parents[2]
    return {n:h((here/n).read_bytes()) for n in PIN_FILES}
def marker_payload(manifest,manifest_raw,binding_raw,pins,root):
    return {"schema":"i3-history-nonperiodic-support-consumed/v1","ref":REF,"manifest_sha256":h(manifest_raw),
             "binding_sha256":h(binding_raw),"transport_pins":pins,"source_commit":manifest["engine_source_commit"],
             "work_root_sha256":h(str(root).encode()),"assigned":roster(manifest["units"]),
             "status":"CONSUMED_BEFORE_EXPOSURE_NO_RETRY"}
def remote_bytes(path,commit):
    r=get("/contents/"+path+"?ref="+commit)
    need(r.get("encoding")=="base64" and r.get("path")==path,"remote file mismatch")
    return base64.b64decode(r["content"])
def verify_binding(manifest,manifest_raw,binding_raw,delta_raw,pins,root):
    b=canonical_read(binding_raw);d=canonical_read(delta_raw)
    required={"schema","prereg_commit","ci_head","ci_run","source_commit","manifest_sha256","transport_pins","exclusion_delta_sha256",
              "run_attempt","work_root_sha256","scope"}
    need(set(b)==required and b["schema"]=="i3-history-nonperiodic-support-binding/v1" and b["scope"]=="INTERNAL_DEV_ONLY"
         and b["run_attempt"]==1 and type(b["run_attempt"]) is int and sha1(b["prereg_commit"]) and sha1(b["ci_head"])
         and type(b["ci_run"]) is int and b["ci_run"]>0 and b["source_commit"]==manifest["engine_source_commit"]
         and b["manifest_sha256"]==h(manifest_raw) and b["transport_pins"]==pins
         and b["exclusion_delta_sha256"]==h(delta_raw) and b["work_root_sha256"]==h(str(root).encode()),"binding mismatch")
    need(d.get("schema")=="i3-history-nonperiodic-support-exclusions/v1" and d.get("status")=="NO_CONFLICT_IN_REVIEWED_SCOPE"
         and d.get("assigned")==roster(manifest["units"]) and d.get("global_freshness")=="NOT_ESTABLISHED"
         and d.get("unresolved_operational_claims")==[] and d.get("matching_blob_ids")==[]
         and d.get("live_claim_ref_absent") is True and d.get("live_originals_ref_absent") is True
         and sha256(d.get("live_ref_snapshot_sha256")) and sha256(d.get("history_scan_sha256")) and sha256(d.get("restored_payload_scan_sha256"))
         and d.get("prior_completed_studies")==manifest["prior_completed_studies"],"exclusion review incomplete")
    return b
def verified_ref_snapshot(claim_commit,prior_refs):
    raw=subprocess.check_output(["git","ls-remote","--heads","--tags","https://github.com/"+REPO+".git"],timeout=30)
    need(0<len(raw)<=1000000,"live ref snapshot bound")
    refs={}
    for line in raw.decode("ascii").splitlines():
        sha,ref=line.split("\t")
        need(sha1(sha) and ref.startswith(("refs/heads/","refs/tags/")) and ref not in refs,"invalid/duplicate ref")
        refs[ref]=sha
    need(refs.pop(REF,None)==claim_commit and ORIGINALS_REF not in refs,"claim/originals ref drift")
    need(all(refs.get(ref)==sha for ref,sha in prior_refs.items()),"prior consumed/original ref changed")
    return h(canonical(refs))
def marker_check(raw,commit,manifest,manifest_raw,binding_raw,delta_raw,pins,root):
    need(sha1(commit),"invalid claim commit")
    b=verify_binding(manifest,manifest_raw,binding_raw,delta_raw,pins,root)
    need(raw==canonical(marker_payload(manifest,manifest_raw,binding_raw,pins,root))+b"\n","marker differs from exact allocation")
    observed=get("/git/ref/heads/"+REF.removeprefix("refs/heads/"))
    need(observed.get("ref")==REF and observed.get("object")=={"sha":commit,"type":"commit","url":"https://api.github.com/repos/"+REPO+"/git/commits/"+commit},"remote reservation differs")
    need(remote_bytes(MARKER,commit)==raw,"remote marker bytes differ")
    publication=b["prereg_commit"]
    ci=get("/actions/runs/"+str(b["ci_run"]))
    need(ci.get("id")==b["ci_run"] and ci.get("head_sha")==b["ci_head"] and ci.get("event")=="pull_request"
         and ci.get("status")=="completed" and ci.get("conclusion")=="success"
         and ci.get("name")=="I3 proposal software checks" and ci.get("run_attempt")==1
         and ci.get("repository",{}).get("full_name")==REPO,"CI receipt differs")
    jobs=get("/actions/runs/"+str(b["ci_run"])+"/jobs?per_page=100")
    need(type(jobs.get("jobs")) is list and jobs.get("total_count")==len(jobs["jobs"]) and len(jobs["jobs"])<100,"incomplete job inventory")
    active=[j for j in jobs["jobs"] if j.get("conclusion")!="skipped"]
    need({j.get("name") for j in active}=={"I3 software (Python 3.11)","I3 software (Python 3.12)"}
         and len(active)==2 and all(j.get("status")=="completed" and j.get("conclusion")=="success" for j in active),"software matrix not fully passed")
    a=get("/git/commits/"+publication);c=get("/git/commits/"+b["ci_head"])
    need(a.get("sha")==publication and c.get("sha")==b["ci_head"] and sha1(a.get("tree",{}).get("sha"))
         and a["tree"]["sha"]==c.get("tree",{}).get("sha"),"tested tree differs")
    need(remote_bytes(PLAN_PATH,publication)==manifest_raw,"prereg bytes differ")
    reviewed=canonical_read(delta_raw)
    history=remote_bytes(HISTORY_PATH,publication)
    need(h(history)==reviewed["history_scan_sha256"],"history scan publication differs")
    scan=canonical_read(history)
    candidate_numbers=sorted({r[k] for r in manifest["units"] for k in ("seed","index")})
    need(len(candidate_numbers)==COORD_COUNT and scan.get("candidate_numbers")==COORD_COUNT and scan.get("matching_blob_ids")==[]
         and scan.get("candidate_numbers_sha256")==h(canonical(candidate_numbers)) and scan.get("plan_sha256")==h(manifest_raw),"history scan candidate roster or plan differs")
    payload_raw=remote_bytes(PAYLOAD_PATH,publication);need(h(payload_raw)==reviewed["restored_payload_scan_sha256"],"prior restored payload scan SHA differs");payload=canonical_read(payload_raw)
    need(payload.get('status')=='NO_MATCH_IN_EXACT_RESTORED_PREVIOUS_ELEVEN' and payload.get('candidate_plan_sha256')==h(manifest_raw) and payload.get('candidate_numbers_sha256')==h(canonical(candidate_numbers)) and payload.get('candidate_numbers')==COORD_COUNT and payload.get('prior_numeric_coordinates')==416 and payload.get('decoded_originals')==224 and payload.get('stored_files')==824 and payload.get('stored_bytes')==13361217 and payload.get('decoded_original_bytes')==79040260 and payload.get('global_freshness')=='NOT_ESTABLISHED' and payload.get('matches')==[],"restored payload exclusion proof differs")
    prior_cold="docs/research/studies/i3-native-history-mixed-support-dev-20261230/originals/COLD_REPORT.json"
    need(h(remote_bytes(prior_cold,"2cd26c5c56f63a62f5ff5561347db4d37a1525c6"))==manifest["prior_eleventh_cold_sha256"],"prior actual eleventh cold differs")
    need(h(remote_bytes(SHADOW_PATH,publication))==manifest["prior_eleven_ledger_sha256"],"prior eleven-study fixed ledger differs")
    for n,digest in pins.items():need(h(remote_bytes(n,publication))==digest,"transport publication differs")
    old_coords=set();prior_refs={}
    declared=manifest["prior_completed_studies"]
    need(len(declared)==11 and {p["schema"] for p in declared}==set(PRIOR_STUDIES),"prior study roster")
    for p in declared:
        claim_ref,originals_ref,plan_path=PRIOR_STUDIES[p["schema"]]
        for prior_ref,key in ((claim_ref,"consumed_commit"),(originals_ref,"original_commit")):
            # Compare all exact prior refs in one final authoritative Git
            # snapshot, avoiding inconsistent individual snapshots. Original
            # plan bytes below are still read by immutable commit SHA.
            need(prior_ref not in prior_refs and sha1(p[key]),"invalid prior ref identity")
            prior_refs[prior_ref]=p[key]
        old_raw=remote_bytes(plan_path,p["original_commit"])
        need(h(old_raw)==p["plan_sha256"],"prior original roster differs")
        old=canonical_read(old_raw)
        coords={r[k] for r in old["units"] for k in ("seed","index")}
        if p.get("paired") is True:
            if p["schema"]=="i3-native-history-profile-pair-dev-20261230/v1":
                from tools.i3_history_profile_pair_dev.roster import check_plan_pairs as prior_pair_check
            elif p["schema"]=="i3-native-history-periodic-pair-dev-20261230/v1":
                from tools.i3_history_periodic_pair_dev.roster import check_plan_pairs as prior_pair_check
            elif p["schema"]=="i3-native-history-return-support-dev-20261230/v1":
                from tools.i3_history_return_support_dev.roster import check_plan_pairs as prior_pair_check
            elif p["schema"]=="i3-native-history-mixed-support-dev-20261230/v1":
                from tools.i3_history_mixed_support_dev.roster import check_plan_pairs as prior_pair_check
            else:raise PermissionError("foreign prior paired namespace")
            need(coords==prior_pair_check(old) and len(coords)==p["distinct_numeric_coordinates"]==24,"prior matched allocation differs")
        else:need(len(coords)==2*p["units"],"prior ordinary allocation differs")
        need(not old_coords.intersection(coords),"prior allocation overlap")
        old_coords.update(coords)
    new_coords=check_plan_pairs(manifest)
    need(len(old_coords)==416 and len(new_coords)==COORD_COUNT and not old_coords.intersection(new_coords),"prior consumed coordinate collision")
    need(verified_ref_snapshot(commit,prior_refs)==canonical_read(delta_raw)["live_ref_snapshot_sha256"],"live refs changed after review")
    return b
def syncdir(p):
    fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)
def write(p,b):
    with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
    syncdir(p.parent)
def execute(manifest_path,binding_path,delta_path,marker_path,marker_commit,root):
    manifest_raw=Path(manifest_path).read_bytes();manifest=canonical_read(manifest_raw)
    need(manifest_raw==canonical(plan())+b"\n","exact source plan not reproduced")
    pins=pin_files()
    root=Path(root);need(root.is_absolute() and root.parent.resolve()==root.parent and not root.exists() and not root.is_symlink(),"new private work root required")
    marker_raw=Path(marker_path).read_bytes();binding_raw=Path(binding_path).read_bytes();delta_raw=Path(delta_path).read_bytes()
    marker_check(marker_raw,marker_commit,manifest,manifest_raw,binding_raw,delta_raw,pins,root)
    root.mkdir(mode=0o700,exist_ok=False);syncdir(root.parent)
    for n,raw in (("PLAN.json",manifest_raw),("BINDING.json",binding_raw),("EXCLUSION_DELTA.json",delta_raw),("REMOTE_MARKER.json",marker_raw),("REMOTE_COMMIT.txt",(marker_commit+"\n").encode())):write(root/n,raw)
    # No run_life import/World/Mind construction until remote claim verified and local evidence retained.
    from i3.runtime.life import run_life
    from tools.i3_history_representation_probe import HistoryRepresentationProbe
    rows=[{"unit":r["unit"],"status":"NOT_STARTED"} for r in manifest["units"]]
    previous=None
    try:
        for i,u in enumerate(manifest["units"]):
            d=root/("unit-%02d"%i);d.mkdir(mode=0o700);syncdir(root)
            write(d/"ATTEMPT_ENTERED.json",canonical(u)+b"\n");rows[i]["status"]="ATTEMPT_ENTERED"
            result=None;probe=None
            kwargs=dict(keep_trace=True,protocol=manifest["schema"],observer_decision_diagnostics=True,observer_full_competition=True,observer_resource_acquisition=True,observer_mind_digest=True)
            try:
                if u['observer_enabled']:
                    with HistoryRepresentationProbe() as probe:
                        result=run_life(manifest["genome"],spec(u["condition"]),u["seed"],manifest["horizon"],**kwargs)
                else:result=run_life(manifest["genome"],spec(u["condition"]),u["seed"],manifest["horizon"],**kwargs)
            except BaseException:
                # If native returned before profiler exit failed, preserve the
                # unsealed native bytes; never claim an absent profile is valid.
                if result is not None:write(d/"ORIGINAL.json.gz",gzip.compress(canonical(result)+b"\n",mtime=0))
                raise
            raw=canonical(result)+b"\n";compressed=gzip.compress(raw,mtime=0);write(d/"ORIGINAL.json.gz",compressed)
            need(len(raw)<=manifest["max_original_bytes_per_unit"] and len(compressed)<=manifest["max_gzip_bytes_per_unit"],"original exceeds declared bound")
            restored=gzip.decompress((d/"ORIGINAL.json.gz").read_bytes());need(restored==raw,"raw readback differs")
            profile_rows=probe.rows() if probe is not None else None;env=envelope(u,result,h(raw),h(compressed),profile_rows);env_raw=canonical(env)+b"\n";write(d/"PROFILE.json",env_raw);need(len(env_raw)<=manifest['max_profile_bytes_per_unit'],'profile envelope exceeds bound')
            need((d/"PROFILE.json").read_bytes()==env_raw,'profile envelope readback differs');receipt=check(manifest,u,json.loads(restored),canonical_read(env_raw),h(raw),h(compressed));receipt.update(raw_sha256=h(raw),gzip_sha256=h(compressed),raw_bytes=len(raw),gzip_bytes=len(compressed))
            write(d/"RECEIPT.json",canonical(receipt)+b"\n");rows[i]["status"]="SEALED_NATIVE_DEV"
            if i%2==0:previous=(json.loads(restored),receipt)
            else:
                need(previous is not None,'missing matched earlier arm');paired=pair_check(previous[0],json.loads(restored),previous[1],receipt);previous=None
                need(paired['status']=='NATIVE_NORMALIZED_BYTE_EQUAL','PAIR_DIVERGENCE_STOP_NO_RETRY')
    except BaseException as exc:
        # Keep a scope-limited error classification. No retry or native continuation.
        write(root/"STOP.json",canonical({"status":"STOP_NO_RETRY","exception_type":type(exc).__name__,"units":rows})+b"\n")
        raise
    finally:
        write(root/"DISPOSITIONS.json",canonical(rows)+b"\n")
    return rows
if __name__=="__main__":
    print(json.dumps(execute(*sys.argv[1:]),sort_keys=True))
