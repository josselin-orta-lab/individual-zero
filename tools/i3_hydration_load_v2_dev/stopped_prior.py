"""Exact technical-stop custody, separate from the fifteen native cohorts."""
import json
from pathlib import Path
from tools.i3_history_nonperiodic_support_dev.phase_contract import canon,h,digest,need
from tools.i3_hydration_load_dev import contract as H
from .marker_handoff import decode
OLD_STUDY='docs/research/studies/i3-native-hydration-load-appraisal-dev-20261231'
STOP={'study':'hydration-load-appraisal-stopped-before-native','status':'STOPPED_BEFORE_NATIVE_NO_RETRY',
      'claim_ref':'refs/heads/i3-dev-hydration-load-appraisal-20261231-consumed-once','claim_commit':'895c15591a4ce4c87bf5d301321757a18f8cea8d','claim_tree':'0b8b651c01f08c1a97fe0ac9d660a5322f881bab',
      'stop_ref':'refs/heads/i3-dev-hydration-load-appraisal-20261231-stopped','stop_commit':'1814e59943a5d5fc4fb1f8df7e64d46c7734cbfa','stop_tree':'1213e23b29db18ed40eaa368d8283f61dd8c9e83',
      'forbidden_originals_ref':'refs/heads/i3-dev-hydration-load-appraisal-20261231-originals',
      'assigned_arms':64,'consumed_coordinates':160,'native_lives':0,'motor_ticks':0,
      'files':{
          'PLAN.json':{'bytes':340222,'sha256':'b6d74f2e81e4dd8943c77218b96766a9597cfbf56d93487ccf4fa0044370c3c4'},
          'BINDING.json':{'bytes':5109,'sha256':'b275848850354f5c1e2baaf6aee233feba143ea08403f31f8d92ef5d37a48659'},
          'EXCLUSION_DELTA.json':{'bytes':64816,'sha256':'61d74ca1a7af6d7ffdb15b9c273d5b4a9d1baaa81ff9ec179c80c3424e4dced5'},
          'CONSUMED_ONCE.json':{'bytes':56739,'sha256':'991dd33a13eb77cc275f0d7a9f7aeabbff85e19ae5320998a522bb04fbae8871'},
          'stopped-before-native/EXPECTED_MARKER_NONCANONICAL.json':{'bytes':390,'sha256':'cd99d720f110278db134d9017d7a8fa93a956053c90fe92b20f555e94071e3c6'},
          'stopped-before-native/README.md':{'bytes':1136,'sha256':'1e8f4fd81245c94193f779f03ab30faa262e55a70884bce12041be01deabf9da'},
          'stopped-before-native/STOP_RECEIPT.json':{'bytes':2025,'sha256':'5494b6b6e11dc8a5a9fdd7c82e83441ce633071979f732d2821a3cbfe32565d8'}}}
def refs():return {STOP['claim_ref']:STOP['claim_commit'],STOP['stop_ref']:STOP['stop_commit']}
def strict(raw):
    x=json.loads(raw);need(raw==canon(x)+b'\n','stopped canonical record differs');return x
def verify(read,seen):
    """read(path relative to study), exact file bytes; does not execute old runner."""
    data={}
    for rel,meta in STOP['files'].items():
        raw=read(rel);need(len(raw)==meta['bytes'] and h(raw)==meta['sha256'],'stopped file differs: '+rel);data[rel]=raw
    p,b,d,m=(data[n] for n in ('PLAN.json','BINDING.json','EXCLUSION_DELTA.json','CONSUMED_ONCE.json'))
    plan=strict(p);binding=strict(b);delta=strict(d);marker=strict(m);coords=H.check_plan(plan)
    need(len(coords)==STOP['consumed_coordinates'] and not seen&coords and len(plan['units'])==STOP['assigned_arms'],'stopped coordinates overlap or count')
    H.validate_binding(plan,p,b,d,binding['transport_pins'],binding['work_root_sha256'])
    need(marker==H.marker_payload(plan,p,b,d,binding['transport_pins'],binding['work_root_sha256']),'stopped marker binding differs')
    receipt=strict(data['stopped-before-native/STOP_RECEIPT.json']);raw=data['stopped-before-native/EXPECTED_MARKER_NONCANONICAL.json']
    expected={'marker_commit':STOP['claim_commit'],'plan_sha256':h(p),'binding_sha256':h(b),'delta_sha256':h(d),'marker_sha256':h(m)}
    need(json.loads(raw)==expected and raw+b'\n'==canon(expected)+b'\n' and h(raw+b'\n')==receipt['expected_marker_canonical_sha256_diagnostic_only'],'stopped encoding diagnosis differs')
    try:decode(raw)
    except ValueError:pass
    else:raise ValueError('noncanonical stopped marker was accepted')
    need(receipt['status']==STOP['status'] and receipt['claim_commit']==STOP['claim_commit'] and receipt['claim_ref']==STOP['claim_ref']
         and receipt['claim_tree']==STOP['claim_tree'] and receipt['native_lives_started']==receipt['native_lives_sealed']==receipt['motor_ticks']==0
         and receipt['retry'] is False and receipt['runner_exit_code']==1 and receipt['difference']=='MISSING_TRAILING_LF'
         and all(receipt[k] is False for k in ('observed_local_runner_intent_present','observed_native_root_present','observed_preflight_directory_present','native_originals_ref_created'))
         and receipt['scientific_verdict']=='NOT_ISSUED','stopped disposition differs')
    seen.update(coords)
    return {'status':STOP['status'],'claim_commit':STOP['claim_commit'],'stop_commit':STOP['stop_commit'],
            'consumed_coordinates':len(coords),'native_lives':0,'motor_ticks':0,'files':len(data),
            'stored_bytes':sum(len(v) for v in data.values()),'stop_receipt_sha256':h(data['stopped-before-native/STOP_RECEIPT.json'])},data
def local_read(root):
    root=Path(root);need(root.is_absolute() and root.resolve()==root and root.is_dir(),'unsafe stopped restoration root')
    study=root/OLD_STUDY;need(not (study/'originals').exists() and not (study/'originals').is_symlink(),'native originals not permitted for technical stop')
    def rd(rel):
        p=study/rel;need(p.resolve()==p and p.is_relative_to(study) and p.is_file() and not p.is_symlink(),'unsafe stopped member');return p.read_bytes()
    return rd
