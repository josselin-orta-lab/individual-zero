"""Exact two technical stop custody; no native execution or retry."""
from pathlib import Path
import json
from tools.i3_hydration_load_v2_dev import stopped_prior as hydration
from tools.i3_origin_arrival_dev import contract as old
from tools.i3_origin_arrival_dev.scan_history import refs_from
from tools.i3_hydration_load_v2_dev.marker_handoff import decode
from tools.i3_history_nonperiodic_support_dev.phase_contract import canon,h,need
ARRIVAL_STUDY='docs/research/studies/i3-native-origin-arrival-parity-dev-20261231'
ARRIVAL_STOP={'study': 'arrival-parity-stopped-before-native', 'status': 'STOPPED_BEFORE_NATIVE_NO_RETRY', 'claim_ref': 'refs/heads/i3-dev-origin-arrival-parity-20261231-consumed-once', 'claim_commit': '9bba27b25c22155cde53fc28f17aa82ae15f3b1a', 'claim_tree': 'aa42df7f629c6bd2af411d799d897d87a9107a67', 'stop_ref': 'refs/heads/i3-dev-origin-arrival-parity-20261231-stopped', 'stop_commit': '8ab641544e87186a3d703277be60fc3a5386d5c9', 'stop_tree': '44c8d2a4c6f33e09201b40016827026f42588dfa', 'forbidden_originals_ref': 'refs/heads/i3-dev-origin-arrival-parity-20261231-originals', 'assigned_arms': 64, 'consumed_coordinates': 160, 'native_lives': 0, 'motor_ticks': 0, 'files': {'stopped-before-native/ACTUAL_RUNNER_EXIT.txt': {'bytes': 2, 'sha256': '4355a46b19d348dc2f57c046f8ef63d4538ebb936000f3c9ee954a27460dd865'}, 'stopped-before-native/ACTUAL_RUNNER_PATH_REDACTED.log': {'bytes': 2084, 'sha256': '29791325cfcfaffa5efc387e062aa1f9540e23825ad7b33fbdb5bab4a0e6b137'}, 'stopped-before-native/CURRENT_REFS_AFTER.txt': {'bytes': 32758, 'sha256': '3d95e809be84478f2ab847b2ec54ccd06313bf9878d033a48e27959c0a40ad28'}, 'stopped-before-native/EXPECTED_MARKER.json': {'bytes': 391, 'sha256': 'aba66e463f93b94c4b1e2c359e5978f4f4892240afcb420a130e2294d8cdab70'}, 'stopped-before-native/LOCAL_MARKER_TREE.json': {'bytes': 966, 'sha256': 'b0c7ea33c4265d686c99641a7ff77e6f23545d7519c8de43fd8c451683df2ce0'}, 'stopped-before-native/POST_STOP_REFS.txt': {'bytes': 32862, 'sha256': 'ad5c3d7b47e120f58a38ea73c18b7eb76055c5cbd31f3c1981fe3c9f04242e69'}, 'stopped-before-native/PRECLAIM_RESULT.json': {'bytes': 610, 'sha256': '3ee9c513bdc29d3eb79eaa6198a8bc2a914f7129a2ebdeedef1b12f1a32c89e4'}, 'stopped-before-native/README.md': {'bytes': 838, 'sha256': '8cacb75bc2a49b489614159875f8c5f33efd51b2f6c322a98fd074b54620b265'}, 'stopped-before-native/RUNNER_ONCE_ENTERED.json': {'bytes': 431, 'sha256': '7675d358e1b0e04d09bebe2764a2e8b65cb171d5221c79671c5f6873c6a956a1'}, 'stopped-before-native/STOP_RECEIPT.json': {'bytes': 2383, 'sha256': '136a83a89126d98d3b112cfbbfbec4199e41086551f9a4cf16138f42c214b698'}, 'PLAN.json': {'bytes': 348968, 'sha256': 'f0f066c2d89813e17de99a8fede74eb6b4c45907923fe191c6e69c0425ae54db'}, 'BINDING.json': {'bytes': 8422, 'sha256': '78c3ee22b7601f69488435035f652795fc40d3e9aea01cb0b41f6a57f930d3e5'}, 'EXCLUSION_DELTA.json': {'bytes': 72687, 'sha256': 'fbfca46c2ec32b5723c894a1247d3bd6097b37616db74d2fb62b4485581edf34'}, 'CONSUMED_ONCE.json': {'bytes': 64666, 'sha256': '31f730208dd9ea010f8e2137e135f56f3f93b3f567275812bedabbef1d01fb8d'}}}
STOPS=[hydration.STOP,ARRIVAL_STOP]
def refs():
    return {k:v for s in STOPS for k,v in ((s['claim_ref'],s['claim_commit']),(s['stop_ref'],s['stop_commit']))}
def strict(raw):
    v=json.loads(raw);need(raw==canon(v)+b'\n','stop canonical record');return v
def summary(s):
    return {'status':s['status'],'claim_commit':s['claim_commit'],'stop_commit':s['stop_commit'],'consumed_coordinates':s['consumed_coordinates'],'native_lives':0,'motor_ticks':0,'files':len(s['files']),'stored_bytes':sum(f['bytes'] for f in s['files'].values()),'stop_receipt_sha256':s['files']['stopped-before-native/STOP_RECEIPT.json']['sha256']}
def verify_arrival(read,seen):
    s=ARRIVAL_STOP;data={}
    for rel,meta in s['files'].items():
        raw=read(rel);need(len(raw)==meta['bytes'] and h(raw)==meta['sha256'],'arrival stopped bytes differ '+rel);data[rel]=raw
    p,b,d,m=(data[n] for n in ('PLAN.json','BINDING.json','EXCLUSION_DELTA.json','CONSUMED_ONCE.json'))
    plan=strict(p);binding=strict(b);delta=strict(d);marker=strict(m);coordinates=old.check_plan(plan)
    need(len(coordinates)==160 and not coordinates&seen and len(plan['units'])==64,'arrival consumed coordinates differ')
    old.validate_binding(plan,p,b,d,binding['transport_pins'],binding['work_root_sha256'])
    need(marker==old.marker_payload(plan,p,b,d,binding['transport_pins'],binding['work_root_sha256']),'arrival marker binding differs')
    get=lambda n:data['stopped-before-native/'+n]
    expected={'marker_commit':s['claim_commit'],'plan_sha256':h(p),'binding_sha256':h(b),'delta_sha256':h(d),'marker_sha256':h(m)}
    need(decode(get('EXPECTED_MARKER.json'))==expected,'canonical handoff differs')
    need(strict(get('RUNNER_ONCE_ENTERED.json'))==expected|{'status':'RUNNER_ONCE_ENTERED_NO_RETRY'},'actual intent differs')
    pre=strict(get('PRECLAIM_RESULT.json'));need(pre['expected']==expected and pre['status']=='PRECLAIM_CANONICAL_HANDOFF_AND_SHARED_LOCAL_GATE_VERIFIED_NOT_CONSUMED','prior preclaim differs')
    r=strict(get('STOP_RECEIPT.json'));need(r['claim_commit']==s['claim_commit'] and r['claim_tree']==s['claim_tree'] and r['status']==s['status'] and r['claim_ref']==s['claim_ref'] and r['stop_ref']==s['stop_ref'] and r['forbidden_originals_ref']==s['forbidden_originals_ref'] and r['runner_exit_code']==1 and r['runner_intent_present'] is True and r['retry'] is False and r['scientific_verdict']=='NOT_ISSUED','arrival stop disposition')
    need(r['native_lives_started']==r['native_lives_sealed']==r['motor_ticks']==0 and all(r[k] is False for k in ('native_root_present','preflight_root_present','native_originals_ref_present')),'native exposure at stop')
    need(r['coordinate_set_sha256']==h(canon(sorted(coordinates))+b'\n') and r['consumed_coordinates']==160 and r['assigned_arms']==64,'receipt coordinate binding')
    need(get('ACTUAL_RUNNER_EXIT.txt')==b'1\n' and r['failure_observed']=='GIT_LS_REMOTE_HTTP_503_EXIT_128' and r['transport_stage']=='VERIFY_REMOTE_MARKER_CURRENT_REFS_BEFORE_FETCH_EXACT','failure stage')
    log=get('ACTUAL_RUNNER_PATH_REDACTED.log');need(b'503' in log and b'current=current_refs(commit)' in log and b'returned non-zero exit status 128' in log,'exception witness')
    before=refs_from(get('CURRENT_REFS_AFTER.txt'));after=refs_from(get('POST_STOP_REFS.txt'));need(s['claim_ref'] not in before and after==before|{s['claim_ref']:s['claim_commit']},'poststop read-only ref delta')
    need(all(h(get(n))==m['sha256'] and len(get(n))==m['bytes'] for n,m in r['evidence_files'].items()),'receipt evidence pin')
    seen.update(coordinates);return summary(s),data
def local_arrival(root):
    root=Path(root);need(root.is_absolute() and root.resolve()==root and root.is_dir(),'unsafe stop restoration root');study=root/ARRIVAL_STUDY
    need(not (study/'originals').exists() and not (study/'originals').is_symlink(),'stopped native originals forbidden')
    found=set()
    for p in study.rglob('*'):
        need(p.resolve()==p and not p.is_symlink(),'unsafe stop path')
        if p.is_file():found.add(p.relative_to(study).as_posix())
        else:need(p.is_dir(),'nonregular stop path')
    need(found==set(ARRIVAL_STOP['files']),'restored stop roster differs')
    def read(rel):
        p=study/rel;need(p.resolve()==p and p.is_relative_to(study) and p.is_file() and not p.is_symlink(),'unsafe stop member');return p.read_bytes()
    return read
