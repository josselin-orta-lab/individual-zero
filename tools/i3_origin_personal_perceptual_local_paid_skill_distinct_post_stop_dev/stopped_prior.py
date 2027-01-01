"""Fifth consumed stop: exact archive reader, never imports the native runtime.

A terminated tool session without a numeric exit receipt differs from an
ordinary handled process exception. Preserve that missing evidence; do not
infer a code or a specific failed network operation from its absence.
"""
import json
from pathlib import Path
from . import contract as C
from .scan_history import refs_from
from tools import i3_pre_reservation_transport_readiness_fixture as F
from .stops import REPORT_RAW
from .preclaim_source_ci_gate import verify_receipt as verify_ci_receipt
from .prepare_claim import prior_refs
from tools.i3_hydration_load_v2_dev.marker_handoff import decode
from tools.i3_history_nonperiodic_support_dev.phase_contract import canon,h,need

STUDY=C.STUDY
HERE='docs/research/studies/i3-internal-thirty-four-cohort-five-stops-ledger-20270101'
REGISTRY_SHA='0e89a968b8063b2fa7e23b8a55ca46aa864d89ff39a46baa5b3d57403b62d6f9'
PLAN_SHA='feafacf9c145ff85cab82c8daee880ba32fbb540ebd9df9d199ef86bd0fdbb9b'
STOP_SHA='cb1351aa85dded64708395aff56b7d162a2e081feaf16799e7825208aeff3bf9'
COORD_SHA='31854d5977309545d585ca322937aeef7e14abde67320c7343ed90e4f2738f44'
CLAIM='d08682c8555a6f57bf6bb6a655194d9b7b707139'
STOP='19ef0faf42faf486828139ef47cac2f9cc285fbf'
PREREG='f52309bc01f693a1cf48da52110da9aa92fbb42e'
TREE='6ef0c812a170ab95a6082e07a87aa9be5b906eae'
STOP_TREE='b8a405a1145c71231543ce7ebe7893b4f3d23150'
STOP_REF='refs/heads/i3-dev-personal-perceptual-local-paid-skill-distinct-post-stop-20270101-stopped'
OBS={'external_session_result': 'Unified exec process failed: Network access to "https://github.com:443" was blocked by policy.', 'native_root_exists': False, 'native_stage': 'NOT_REACHED_BY_ROOT_CREATION_GUARD', 'network_block_exact_operation': 'NOT_ESTABLISHED', 'postclaim_preflight_git_exists': True, 'postclaim_preflight_git_refs': 0, 'preclaim_git_exists': True, 'preclaim_git_refs': 78, 'retry': False, 'runner_exit_receipt_exists': False, 'session_poll_observed_utc': '2027-01-01T11:00Z', 'status': 'SESSION_ENDED_NO_EXIT_RECEIPT'}
BASE=set(('BINDING.json','CONSUMED_ONCE.json','COORDINATE_CANDIDATE.json','EXCLUSION_DELTA.json','HISTORY_CANDIDATE_SCAN.json','HISTORY_REFS.json','PAYLOAD_REVIEW_RECEIPT.json','PLAN.json','PREREGISTRATION.md','READOUT_METHOD.md','REFRESH_RECEIPT.json','RESTORED_PAYLOAD_SCAN.json'))
EVIDENCE=set(('ACTUAL_RUNNER.log','CURRENT_REFS_AFTER.txt','EXPECTED_MARKER.json','FETCHED_PRECLAIM_REFS.txt','POSTCLAIM_PREFLIGHT_REFS.txt','WAITING_FOR_CLAIM.json','LAUNCH_AUTHORIZATION.json','LOCAL_MARKER_TREE.json','PRECLAIM_RESULT.json','REFS_IMMEDIATELY_AFTER_CLAIM.txt','REFS_IMMEDIATELY_BEFORE_CLAIM.txt','ROOT_PRECLAIM_RECEIPT.json','RUNNER_ONCE_ENTERED.json','SESSION_TERMINATION_OBSERVATION.json'))
ROSTER=BASE|{'stopped-before-native/'+n for n in EVIDENCE|{'STOP_RECEIPT.json','README.md'}}

# Pure historical receipt verification; do not import the transport or plan builder.
def identity(plan,binding,delta,marker,marker_tree,pub_tree):
    return {'publication_commit':binding['prereg_commit'],'publication_tree':pub_tree,
            'source_commit':plan['source_lock']['source_commit'],'source_tree':plan['source_lock']['ci_tree'],
            'plan_sha256':binding['manifest_sha256'],'coordinate_set_sha256':delta['coordinate_set_sha256'],
            'prior_registry_sha256':h(REPORT_RAW),'unreferenced_marker_commit':marker,
            'unreferenced_marker_tree':marker_tree,'expected_ref_snapshot_sha256':delta['live_ref_snapshot_sha256']}

def verify_readiness(receipt,expected):
    need(type(receipt) is dict and type(receipt.get('steps')) is list and len(receipt['steps'])==len(F.ORDER),'exact readiness roster')
    rows=receipt['steps']
    need(all(type(v) is dict and set(v)=={'phase','receipt'} and v['phase']==k for v,k in zip(rows,F.ORDER)),'readiness phase order')
    callbacks={row['phase']:(lambda e,v=row['receipt']:v) for row in rows}
    need(F.exact(receipt,F.check(expected,callbacks)),'readiness receipt differs')
    return receipt

def ci_receipt(plan,b,tree,readiness):
    rows={v['phase']:v['receipt'] for v in readiness['steps']}
    lock=plan['source_lock']
    r={'status':'PRE_RESERVATION_BOTH_EXACT_CI_RECHECKED_NO_CLAIM','scope':'ADDITIONAL_CHECK_NO_NATIVE_OR_RETRY',
       'source':{'run':lock['ci_run'],'head':lock['ci_head'],'commit':lock['source_commit'],'tree':rows['source_ci']['tree']},
       'publication':{'run':b['ci_run'],'head':b['ci_head'],'commit':b['prereg_commit'],'tree':rows['publication_ci']['tree']},
       'remaining_public_core_quota':rows['quota']['remaining'],'runner_ci_verification_still_required':True}
    return verify_ci_receipt(plan,b,tree,r)

def strict(b):
    v=json.loads(b);need(b==canon(v)+b'\n','noncanonical stop record');return v

def registry(path):
    raw=Path(path).read_bytes();need(h(raw)==REGISTRY_SHA,'unknown fifth stop registry');r=strict(raw)
    need(r['schema']=='i3-distinct-local-paid-skill-stopped-evidence-registry/v1' and r['status']=='STOPPED_BEFORE_NATIVE_NO_RETRY' and r['study']==STUDY and r['claim_commit']==CLAIM and r['claim_tree']==TREE and r['stop_commit']==STOP and r['stop_tree']==STOP_TREE and r['prereg_commit']==PREREG and r['claim_ref']==C.CLAIM_REF and r['stop_ref']==STOP_REF and r['forbidden_originals_ref']==C.ORIGINALS_REF and set(r['files'])==ROSTER and len(ROSTER)==28,'stop registry identity')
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
    need(type(r) is dict and r['schema']=='i3-origin-local-paid-skill-distinct-post-stop-interrupted-stop-receipt/v1' and r['scope']=='INTERNAL_DEV_ONLY' and r['status']=='STOPPED_BEFORE_NATIVE_NO_RETRY','stop scope')
    need(r['runner_exit_code'] is None and r['runner_exit_receipt_present'] is False and r['runner_intent_present'] is True and r['retry'] is False,'missing runner exit witness or retry')
    need(r['native_root_present'] is False and r['preclaim_root_present'] is True and r['postclaim_preflight_root_present'] is True and type(r['preclaim_fetched_refs']) is int and r['preclaim_fetched_refs']==78 and type(r['postclaim_fetched_refs_at_stop']) is int and r['postclaim_fetched_refs_at_stop']==0 and r['native_originals_ref_at_last_claim_snapshot'] is False,'stop root disposition')
    need(all(type(r[k]) is int and r[k]==0 for k in ('native_lives_started','native_lives_sealed','motor_ticks')) and r['scientific_verdict']=='NOT_ISSUED','no native result')
    need(r['failure_observed']=='EXEC_SESSION_NETWORK_POLICY_BLOCK_OBSERVED_ON_POLL' and r['underlying_exact_failed_call']=='NOT_ESTABLISHED' and r['transport_stage']=='FULL_PRECLAIM_PASS_POSTCLAIM_PREFLIGHT_RESIDUE_NATIVE_ROOT_ABSENT' and r['live_refs_after_stop']=='NOT_RECHECKED_AT_CREATION_LAST_CLAIM_SNAPSHOT_ONLY','do not overstate observed stage')
    need(canon(ob)==canon(OBS),'external session observation altered')
    need(h(log)==r['raw_log_sha256'] and h(log)=='3e70934f1909b0f5a846d62237fcc1509d733b9fb0321187024723dfc67176d3','exact fetch log witness')

def verify(read,seen,s):
    need(type(seen) is set and s['claim_commit']==CLAIM and s['stop_commit']==STOP and set(s['files'])==ROSTER,'exact registry and prior set required')
    data={}
    for rel,meta in s['files'].items():
        raw=read(rel);need(len(raw)==meta['bytes'] and h(raw)==meta['sha256'],'fifth stop bytes differ '+rel);data[rel]=raw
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
    pub_tree='74af8c1406180dcad3677f3410723a13254af609'
    readiness=verify_readiness(pre['full_transport_readiness'],identity(plan,binding,delta,CLAIM,TREE,pub_tree))
    readiness_sha=h(canon(readiness)+b'\n')
    need(readiness_sha=='1f4e56d4243bfeeb99999872c746c40ad2fec84157bf7d73ac19da64aacfed5c','exact full preclaim readiness pin')
    ci=ci_receipt(plan,binding,pub_tree,readiness)
    need(pre['pre_reservation_ci']==ci and pre['public_core_remaining']==ci['remaining_public_core_quota']==39,'quota receipt')
    wait=strict(get('WAITING_FOR_CLAIM.json'))
    need(set(wait)=={'marker_commit','preclaim_sha256','status','window_end_ns','window_start_ns'} and wait['marker_commit']==CLAIM and wait['preclaim_sha256']==h(get('PRECLAIM_RESULT.json')) and wait['status']=='WAITING_FOR_UNIQUE_CLAIM' and type(wait['window_end_ns']) is type(wait['window_start_ns']) is int and wait['window_end_ns']-wait['window_start_ns']==180_000_000_000,'exact waiting window')
    need(json.loads(get('ROOT_PRECLAIM_RECEIPT.json'))=={'status':'ROOT_PRECLAIM_FULL_TRANSPORT_AND_TWO_CI_RECEIPTS_VERIFIED_NOT_CONSUMED','marker_commit':CLAIM,'preclaim_sha256':h(get('PRECLAIM_RESULT.json')),'wait_sha256':h(get('WAITING_FOR_CLAIM.json')),'full_transport_readiness_sha256':readiness_sha,'public_core_remaining':39,'pre_reservation_ci':ci},'root preclaim receipt')
    need(strict(get('LAUNCH_AUTHORIZATION.json'))=={'status':'REMOTE_MARKER_CREATED_ONCE_AND_REFS_VERIFIED','marker_commit':CLAIM,'preclaim_result_sha256':h(get('PRECLAIM_RESULT.json')),'expected_marker_sha256':h(get('EXPECTED_MARKER.json'))},'authorization')
    before=refs_from(get('CURRENT_REFS_AFTER.txt'));after=refs_from(get('REFS_IMMEDIATELY_AFTER_CLAIM.txt'))
    need(len(before)==382 and C.CLAIM_REF not in before and C.ORIGINALS_REF not in after and STOP_REF not in after and after==before|{C.CLAIM_REF:CLAIM} and get('REFS_IMMEDIATELY_BEFORE_CLAIM.txt')==get('CURRENT_REFS_AFTER.txt') and h(canon(before))==delta['live_ref_snapshot_sha256'],'last claim reference delta')
    # The 78 fetched refs precede consumption; the prospective marker was unreferenced.
    fetched={}
    for line in get('FETCHED_PRECLAIM_REFS.txt').decode('ascii').splitlines():
        sha,ref=line.split('\t');need(ref not in fetched,'duplicate preclaim ref');fetched[ref]=sha
    required=prior_refs()|{'refs/heads/main':PREREG}
    need(all(before.get(k)==v for k,v in required.items()) and fetched=={('refs/check/'+k.removeprefix('refs/')):v for k,v in required.items()}|{'refs/check/prospective-marker':CLAIM} and len(fetched)==78,'exact preclaim subset')
    need(get('POSTCLAIM_PREFLIGHT_REFS.txt')==b'','postclaim preflight must have zero refs')
    r=strict(get('STOP_RECEIPT.json'));need(h(get('STOP_RECEIPT.json'))==STOP_SHA,'stop receipt pin')
    need(r['full_preclaim_readiness_sha256']==readiness_sha,'stop receipt readiness binding')
    validate_disposition(r,strict(get('SESSION_TERMINATION_OBSERVATION.json')),get('ACTUAL_RUNNER.log'))
    need(r['claim_commit']==CLAIM and r['claim_tree']==TREE and r['claim_ref']==C.CLAIM_REF and r['stop_ref']==STOP_REF and r['forbidden_originals_ref']==C.ORIGINALS_REF and r['prereg_commit']==PREREG and r['plan_sha256']==h(p),'stop identity')
    need(r['source_ci_run']==plan['source_lock']['ci_run']==53055507047 and r['publication_ci_run']==binding['ci_run']==53126039399 and r['coordinate_set_sha256']==h(canon(sorted(coordinates))+b'\n')==COORD_SHA and r['consumed_coordinates']==1600 and r['assigned_arms']==640,'stop allocation')
    need(set(r['evidence_files'])==EVIDENCE and all(h(get(n))==m['sha256'] and len(get(n))==m['bytes'] for n,m in r['evidence_files'].items()),'receipt exact pin')
    seen.update(coordinates)
    return {'status':r['status'],'claim_commit':CLAIM,'stop_commit':STOP,'consumed_coordinates':1600,'native_lives':0,'motor_ticks':0,'files':len(data),'stored_bytes':sum(len(v) for v in data.values()),'stop_receipt_sha256':h(get('STOP_RECEIPT.json')),'runner_exit_code':None,'preflight_git_present':True,'preclaim_fetched_refs':78,'postclaim_fetched_refs':0,'full_preclaim_readiness_sha256':readiness_sha,'readback_scope':s['readback_scope']},data
