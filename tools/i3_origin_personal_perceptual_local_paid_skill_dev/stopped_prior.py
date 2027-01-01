"""Fourth consumed stop: exact archive reader, never imports the native runtime.

A terminated tool session without a numeric exit receipt differs from an
ordinary handled process exception. Preserve that missing evidence; do not
infer a code or a specific failed network operation from its absence.
"""
import json
from pathlib import Path
from . import contract as C
from .scan_history import refs_from
from .preclaim_source_ci_gate import verify_receipt
from tools.i3_hydration_load_v2_dev.marker_handoff import decode
from tools.i3_history_nonperiodic_support_dev.phase_contract import canon,h,need

STUDY=C.STUDY
HERE='docs/research/studies/i3-internal-thirty-four-cohort-four-stops-ledger-20270101'
REGISTRY_SHA='6166a14dd534d1fdddeea53f4240b39bd8da4ac7de904a05434dc630998745a7'
PLAN_SHA='bccd24ee808984c4d27007de86b6bc51ef04ce2f02bed11772105fbff7005efd'
STOP_SHA='9173c013792148b5897f3862224bcf201b666ae00b5beae93d526535f093b83b'
COORD_SHA='15581b849760fae233b935b7948864c8c4744464500a0269b90250ba33f8f517'
CLAIM='1e9e655790775f7900f0dc6291209e68d9408049'
STOP='33439667a348f9da26e7cb348448ee78809a05e5'
PREREG='e5c0ca410ed6b25fdcbd5a6346ac0bc809d72c05'
TREE='6c50449cb3ec029b9f4034590c7476f295a5f585'
STOP_TREE='4b209641bfcc6927398a60a29b71a94fd5ccd517'
STOP_REF='refs/heads/i3-dev-personal-perceptual-local-paid-skill-20270101-stopped'
OBS={'status':'SESSION_ENDED_NO_EXIT_RECEIPT','external_session_result':'Unified exec process failed: Network access to "https://github.com:443" was blocked by policy.','native_root_exists':False,'preflight_git_exists':True,'runner_exit_receipt_exists':False,'session_poll_observed_utc':'2027-01-01T08:40Z','process_running_observed':False,'native_stage':'NOT_REACHED_BY_ROOT_CREATION_GUARD','network_block_exact_operation':'NOT_ESTABLISHED','retry':False}
BASE=set(('BINDING.json','CONSUMED_ONCE.json','COORDINATE_CANDIDATE.json','EXCLUSION_DELTA.json','HISTORY_CANDIDATE_SCAN.json','HISTORY_REFS.json','PLAN.json','PREREGISTRATION.md','READOUT_METHOD.md','REFRESH_RECEIPT.json','RESTORED_PAYLOAD_SCAN.json'))
EVIDENCE=set(('ACTUAL_RUNNER.log','CURRENT_REFS_AFTER.txt','EXPECTED_MARKER.json','FETCHED_PREFLIGHT_REFS.txt','LAUNCH_AUTHORIZATION.json','LOCAL_MARKER_TREE.json','PRECLAIM_RESULT.json','REFS_IMMEDIATELY_AFTER_CLAIM.txt','REFS_IMMEDIATELY_BEFORE_CLAIM.txt','ROOT_PRECLAIM_RECEIPT.json','RUNNER_ONCE_ENTERED.json','SESSION_TERMINATION_OBSERVATION.json'))
ROSTER=BASE|{'stopped-before-native/'+n for n in EVIDENCE|{'STOP_RECEIPT.json','README.md'}}

def strict(b):
    v=json.loads(b);need(b==canon(v)+b'\n','noncanonical stop record');return v

def registry(path):
    raw=Path(path).read_bytes();need(h(raw)==REGISTRY_SHA,'unknown fourth stop registry');r=strict(raw)
    need(r['schema']=='i3-local-paid-skill-stopped-evidence-registry/v1' and r['status']=='STOPPED_BEFORE_NATIVE_NO_RETRY' and r['study']==STUDY and r['claim_commit']==CLAIM and r['claim_tree']==TREE and r['stop_commit']==STOP and r['stop_tree']==STOP_TREE and r['prereg_commit']==PREREG and r['claim_ref']==C.CLAIM_REF and r['stop_ref']==STOP_REF and r['forbidden_originals_ref']==C.ORIGINALS_REF and set(r['files'])==ROSTER and len(ROSTER)==25,'stop registry identity')
    return r

def local_stop(root):
    root=Path(root);need(root.is_absolute() and root.resolve()==root and root.is_dir(),'unsafe stop root');study=root/STUDY
    found=set()
    for p in study.rglob('*'):
        need(p.resolve()==p and not p.is_symlink(),'unsafe stop member')
        if p.is_file():found.add(p.relative_to(study).as_posix())
        else:need(p.is_dir(),'nonregular evidence')
    need(found==ROSTER,'exact stop roster required')
    def read(rel):
        p=study/rel;need(rel in ROSTER and p.resolve()==p and p.is_relative_to(study) and p.is_file() and not p.is_symlink(),'unsafe stop member')
        return p.read_bytes()
    return read

def validate_disposition(r,ob,log):
    # JSON booleans must not masquerade as integers; absent exit must stay null.
    need(type(r) is dict and r['schema']=='i3-origin-local-paid-skill-interrupted-stop-receipt/v1' and r['scope']=='INTERNAL_DEV_ONLY' and r['status']=='STOPPED_BEFORE_NATIVE_NO_RETRY','stop scope')
    need(r['runner_exit_code'] is None and r['runner_exit_receipt_present'] is False and r['runner_intent_present'] is True and r['retry'] is False,'missing runner exit witness or retry')
    need(r['native_root_present'] is False and r['preflight_root_present'] is True and r['native_originals_ref_at_last_claim_snapshot'] is False,'stop root disposition')
    need(all(type(r[k]) is int and r[k]==0 for k in ('native_lives_started','native_lives_sealed','motor_ticks')) and r['scientific_verdict']=='NOT_ISSUED','no native result')
    need(r['failure_observed']=='EXEC_SESSION_NETWORK_POLICY_BLOCK_OBSERVED_ON_POLL' and r['underlying_exact_failed_call']=='NOT_ESTABLISHED' and r['transport_stage']=='GIT_PREFLIGHT_RESIDUE_PRESENT_NATIVE_ROOT_ABSENT' and r['live_refs_after_stop']=='NOT_RECHECKED_AT_CREATION_LAST_CLAIM_SNAPSHOT_ONLY','do not overstate observed stage')
    need(canon(ob)==canon(OBS),'external session observation altered')
    need(h(log)==r['raw_log_sha256'] and b'From https://github.com/josselin-orta-lab/individual-zero' in log,'exact fetch log witness')

def verify(read,seen,s):
    need(type(seen) is set and s['claim_commit']==CLAIM and s['stop_commit']==STOP and set(s['files'])==ROSTER,'exact registry and prior set required')
    data={}
    for rel,meta in s['files'].items():
        raw=read(rel);need(len(raw)==meta['bytes'] and h(raw)==meta['sha256'],'fourth stop bytes differ '+rel);data[rel]=raw
    p,b,d,m=(data[n] for n in ('PLAN.json','BINDING.json','EXCLUSION_DELTA.json','CONSUMED_ONCE.json'))
    plan=strict(p);binding=strict(b);delta=strict(d);mark=strict(m);coordinates=C.check_plan(plan)
    need(h(p)==PLAN_SHA and len(coordinates)==1600 and len(plan['units'])==640 and not coordinates&seen,'stop candidate collision or roster')
    C.validate_binding(plan,p,b,d,binding['transport_pins'],binding['work_root_sha256'])
    need(mark==C.marker_payload(plan,p,b,d,binding['transport_pins'],binding['work_root_sha256']) and data['COORDINATE_CANDIDATE.json']==C.candidate_bytes(plan),'exact consumed marker')
    need(delta['coordinate_set_sha256']==COORD_SHA and delta['candidate_sha256']==h(data['COORDINATE_CANDIDATE.json']) and delta['history_scan_sha256']==h(data['HISTORY_CANDIDATE_SCAN.json']) and delta['history_refs_file_sha256']==h(data['HISTORY_REFS.json']) and delta['restored_payload_scan_sha256']==h(data['RESTORED_PAYLOAD_SCAN.json']),'exclusion source pins')
    get=lambda n:data['stopped-before-native/'+n]
    expected={'marker_commit':CLAIM,'plan_sha256':h(p),'binding_sha256':h(b),'delta_sha256':h(d),'marker_sha256':h(m)}
    need(decode(get('EXPECTED_MARKER.json'))==expected and strict(get('RUNNER_ONCE_ENTERED.json'))==expected|{'status':'RUNNER_ONCE_ENTERED_NO_RETRY'},'exact once intent')
    pre=strict(get('PRECLAIM_RESULT.json'));need(pre['expected']==expected and pre['expected_marker_file_sha256']==h(get('EXPECTED_MARKER.json')) and pre['status']=='PRECLAIM_CANONICAL_HANDOFF_AND_SHARED_LOCAL_GATE_VERIFIED_NOT_CONSUMED','preclaim witness')
    ci=verify_receipt(plan,binding,'c28c7fbe46666cb1468b428fd436471241d0028b',pre['pre_reservation_ci'])
    need(pre['public_core_remaining']==ci['remaining_public_core_quota']==38,'quota receipt')
    need(json.loads(get('ROOT_PRECLAIM_RECEIPT.json'))=={'status':'ROOT_PRECLAIM_AND_EXACT_TWO_CI_RECEIPTS_VERIFIED_NOT_CONSUMED','marker_commit':CLAIM,'preclaim_sha256':h(get('PRECLAIM_RESULT.json')),'public_core_remaining':38,'pre_reservation_ci':ci},'root preclaim receipt')
    need(strict(get('LAUNCH_AUTHORIZATION.json'))=={'status':'REMOTE_MARKER_CREATED_ONCE_AND_REFS_VERIFIED','marker_commit':CLAIM,'preclaim_result_sha256':h(get('PRECLAIM_RESULT.json')),'expected_marker_sha256':h(get('EXPECTED_MARKER.json'))},'authorization')
    before=refs_from(get('CURRENT_REFS_AFTER.txt'));after=refs_from(get('REFS_IMMEDIATELY_AFTER_CLAIM.txt'))
    need(len(before)==380 and C.CLAIM_REF not in before and C.ORIGINALS_REF not in after and STOP_REF not in after and after==before|{C.CLAIM_REF:CLAIM} and get('REFS_IMMEDIATELY_BEFORE_CLAIM.txt')==get('CURRENT_REFS_AFTER.txt'),'last claim reference delta')
    # The fetched preflight subset is a different witness, not a fresh post-stop snapshot.
    fetched={}
    for line in get('FETCHED_PREFLIGHT_REFS.txt').decode('ascii').splitlines():
        sha,ref=line.split('\t');need(ref.startswith('refs/check/heads/') and ref not in fetched and after.get(ref.replace('refs/check/','refs/',1))==sha,'unexpected preflight ref');fetched[ref]=sha
    need(len(fetched)==76 and fetched.get('refs/check/heads/main')==PREREG and fetched.get(C.CLAIM_REF.replace('refs/','refs/check/',1))==CLAIM,'fetched subset')
    r=strict(get('STOP_RECEIPT.json'));need(h(get('STOP_RECEIPT.json'))==STOP_SHA,'stop receipt pin')
    validate_disposition(r,strict(get('SESSION_TERMINATION_OBSERVATION.json')),get('ACTUAL_RUNNER.log'))
    need(r['claim_commit']==CLAIM and r['claim_tree']==TREE and r['claim_ref']==C.CLAIM_REF and r['stop_ref']==STOP_REF and r['forbidden_originals_ref']==C.ORIGINALS_REF and r['prereg_commit']==PREREG and r['plan_sha256']==h(p),'stop identity')
    need(r['source_ci_run']==plan['source_lock']['ci_run']==53055507047 and r['publication_ci_run']==binding['ci_run']==53111694608 and r['coordinate_set_sha256']==h(canon(sorted(coordinates))+b'\n')==COORD_SHA and r['consumed_coordinates']==1600 and r['assigned_arms']==640,'stop allocation')
    need(set(r['evidence_files'])==EVIDENCE and all(h(get(n))==m['sha256'] and len(get(n))==m['bytes'] for n,m in r['evidence_files'].items()),'receipt exact pin')
    seen.update(coordinates)
    return {'status':r['status'],'claim_commit':CLAIM,'stop_commit':STOP,'consumed_coordinates':1600,'native_lives':0,'motor_ticks':0,'files':len(data),'stored_bytes':sum(len(v) for v in data.values()),'stop_receipt_sha256':h(get('STOP_RECEIPT.json')),'runner_exit_code':None,'preflight_git_present':True,'readback_scope':s['readback_scope']},data
