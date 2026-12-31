"""Third consumed stop, exact restored bytes, no scientific/native exposure."""
import json,pathlib,hashlib
from tools.i3_origin_marginal_switch_only_agreement_dev import contract as old
from tools.i3_origin_marginal_switch_only_agreement_dev.scan_history import refs_from
from tools.i3_hydration_load_v2_dev.marker_handoff import decode
from tools.i3_history_nonperiodic_support_dev.phase_contract import canon,h,need
STUDY='docs/research/studies/i3-native-personal-marginal-switch-only-agreement-dev-20261231'
REG_SHA='00e876446b4231d8976d3ac69257ed176298954707126aa1cf2f8f74a4b1380c'
def strict(b):
    v=json.loads(b);need(b==canon(v)+b'\n','stop canonical record');return v
def registry(path):
    b=pathlib.Path(path).read_bytes();need(h(b)==REG_SHA,'third stop registry differs');return strict(b)
def local_stop(root,s):
    root=pathlib.Path(root);need(root.is_absolute() and root.resolve()==root and root.is_dir(),'unsafe stop restoration path');study=root/STUDY
    found=set()
    for p in study.rglob('*'):
        need(p.resolve()==p and not p.is_symlink(),'unsafe stop member')
        if p.is_file():found.add(p.relative_to(study).as_posix())
        else:need(p.is_dir(),'nonregular evidence')
    need(found==set(s['files']) and len(found)==24,'exact stopped study roster')
    def read(rel):
        p=study/rel;need(p.resolve()==p and p.is_relative_to(study) and p.is_file() and not p.is_symlink(),'unsafe stop member')
        return p.read_bytes()
    return read
def verify(read,seen,s):
    need(type(seen) is set,'prior coordinate set required');data={}
    for rel,meta in s['files'].items():
        raw=read(rel);need(len(raw)==meta['bytes'] and h(raw)==meta['sha256'],'third stopped bytes differ '+rel);data[rel]=raw
    p,b,d,m=(data[n] for n in ('PLAN.json','BINDING.json','EXCLUSION_DELTA.json','CONSUMED_ONCE.json'))
    plan=strict(p);binding=strict(b);delta=strict(d);mark=strict(m);coordinates=old.check_plan(plan)
    need(len(plan['units'])==128 and len(coordinates)==320 and not coordinates&seen,'third stop coordinate collision or roster')
    old.validate_binding(plan,p,b,d,binding['transport_pins'],binding['work_root_sha256'])
    need(mark==old.marker_payload(plan,p,b,d,binding['transport_pins'],binding['work_root_sha256']) and data['COORDINATE_CANDIDATE.json']==old.candidate_bytes(plan),'exact consumed plan and marker')
    get=lambda n:data['stopped-before-native/'+n]
    expected={'marker_commit':s['claim_commit'],'plan_sha256':h(p),'binding_sha256':h(b),'delta_sha256':h(d),'marker_sha256':h(m)}
    need(decode(get('EXPECTED_MARKER.json'))==expected and strict(get('RUNNER_ONCE_ENTERED.json'))==expected|{'status':'RUNNER_ONCE_ENTERED_NO_RETRY'},'exact handoff/once intent')
    pre=strict(get('PRECLAIM_RESULT.json'));need(pre['expected']==expected and pre['expected_marker_file_sha256']==h(get('EXPECTED_MARKER.json')) and pre['public_core_remaining']>=20 and pre['status']=='PRECLAIM_CANONICAL_HANDOFF_AND_SHARED_LOCAL_GATE_VERIFIED_NOT_CONSUMED','preclaim witness')
    authorization=strict(get('LAUNCH_AUTHORIZATION.json'));need(authorization=={'status':'REMOTE_MARKER_CREATED_ONCE_AND_REFS_VERIFIED','marker_commit':s['claim_commit'],'preclaim_result_sha256':h(get('PRECLAIM_RESULT.json')),'expected_marker_sha256':h(get('EXPECTED_MARKER.json'))},'authorization witness')
    r=strict(get('STOP_RECEIPT.json'));need(r['claim_commit']==s['claim_commit'] and r['claim_tree']==s['claim_tree'] and r['status']==s['status'] and r['claim_ref']==s['claim_ref'] and r['stop_ref']==s['stop_ref'] and r['forbidden_originals_ref']==s['forbidden_originals_ref'] and r['runner_exit_code']==1 and r['runner_intent_present'] is True and r['retry'] is False and r['scientific_verdict']=='NOT_ISSUED','stop disposition')
    need(r['native_lives_started']==r['native_lives_sealed']==r['motor_ticks']==0 and all(r[k] is False for k in ('native_root_present','preflight_root_present','native_originals_ref_present')),'stop no native exposure')
    need(r['coordinate_set_sha256']==h(canon(sorted(coordinates))+b'\n') and r['consumed_coordinates']==320 and r['assigned_arms']==128,'coordinate binding')
    need(get('ACTUAL_RUNNER_EXIT.txt')==b'1\n' and r['failure_observed']=='GITHUB_PUBLIC_CI_HTTP_403_FORBIDDEN' and r['transport_stage']=='VERIFY_REMOTE_MARKER_SOURCE_CI_BEFORE_GIT_FETCH_AND_NATIVE_ROOT' and r['source_ci_run']==plan['source_lock']['ci_run']==52948250078 and r['http_403_cause']=='NOT_ESTABLISHED','exact failure stage')
    log=get('ACTUAL_RUNNER_PATH_REDACTED.log');need(b'HTTP Error 403: Forbidden' in log and b"verify_ci(lock['ci_run'],lock['ci_head'],lock['source_commit'],lock['ci_tree'])" in log and b"ci=get('/actions/runs/'+str(run))" in log,'exception witness')
    before=refs_from(get('CURRENT_REFS_AFTER.txt'));after=refs_from(get('POST_STOP_REFS.txt'));need(s['claim_ref'] not in before and s['forbidden_originals_ref'] not in after and after==before|{s['claim_ref']:s['claim_commit']} and get('REFS_IMMEDIATELY_BEFORE_CLAIM.txt')==get('CURRENT_REFS_AFTER.txt') and get('REFS_IMMEDIATELY_AFTER_CLAIM.txt')==get('POST_STOP_REFS.txt'),'exact poststop reference delta')
    need(all(h(get(n))==m['sha256'] and len(get(n))==m['bytes'] for n,m in r['evidence_files'].items()),'receipt exact pin')
    seen.update(coordinates)
    return {'status':s['status'],'claim_commit':s['claim_commit'],'stop_commit':s['stop_commit'],'consumed_coordinates':320,'native_lives':0,'motor_ticks':0,'files':len(data),'stored_bytes':sum(len(v) for v in data.values()),'stop_receipt_sha256':h(get('STOP_RECEIPT.json'))},data
