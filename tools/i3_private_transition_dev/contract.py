"""Pure prospective allocation and custody contract, no engine or network."""
from .prior import PRIOR
from .native_cold import PROTOCOL,H40,H64,hx,exact
from tools.i3_history_nonperiodic_support_dev.phase_contract import canon,h,digest,need
DOMAIN='i3-native-personal-transition-visible-masked-dev-20261231/v1'
STUDY='docs/research/studies/i3-native-personal-transition-visible-masked-dev-20261231'
CLAIM_REF='refs/heads/i3-dev-personal-transition-visible-masked-20261231-consumed-once'
ORIGINALS_REF='refs/heads/i3-dev-personal-transition-visible-masked-20261231-originals'
SOURCE_SHA='70cd55aa193734b47d930326e4fde3b91ed48c015699a480d5d85225da953361'
ENGINE_FILES=277
PYTHON={'implementation':'CPython','version':'3.12.16'}
ARMS=('visible','masked');BLOCKS=('primary','technical-repeat');ROOTS=('compact3x2','compact4x2');HORIZON=48
UKEY={'unit','pair','arm','block','root','replicate','index','world_seed','genome_seed','life_seed','genome','genome_sha256','world','world_sha256','policy'}
def n256(v):return type(v) is int and v.bit_length()==256 and v>0
def assigned(units):return [{k:u[k] for k in ('unit','pair','arm','index','world_seed','genome_seed','life_seed','world_sha256','genome_sha256','policy')} for u in units]
def coordinate_set(units):return {u[k] for u in units for k in ('index','world_seed','genome_seed','life_seed')}
def check_plan(p):
    need(p['schema']==DOMAIN and p['protocol']==PROTOCOL and p['scope']=='INTERNAL_DEV_ONLY_PROSPECTIVE_NO_SCIENTIFIC_ADMISSION' and p['disposition']=='PREREGISTRATION_ONLY_NOT_CONSUMED' and p['scientific_verdict']=='NOT_ISSUED','plan scope')
    need(p['source_lock']['source_sha256']==SOURCE_SHA and p['source_lock']['engine_files']==ENGINE_FILES and all(hx(p['source_lock'][k],H40) for k in ('source_commit','ci_head','ci_tree')) and type(p['source_lock']['ci_run']) is int and p['source_lock']['ci_run']>0 and exact(p['python'],PYTHON),'source lock')
    need(p['horizon']==HORIZON and p['maximum_lives']==32 and p['maximum_motor_ticks']==1536 and p['paired_seed_count']==16 and p['distinct_numeric_coordinates']==80 and p['max_original_bytes_per_unit']==16*1024*1024 and p['max_gzip_bytes_per_unit']==2*1024*1024 and exact(p['prior_completed_studies'],PRIOR) and hx(p['design_sha256']),'fixed roster design')
    need(exact(p['custody'],{'claim_ref':CLAIM_REF,'originals_ref':ORIGINALS_REF,'one_shot':True,'retry':False,'external_independence':False}),'custody scope')
    rows=p['units'];need(type(rows) is list and len(rows)==32,'arm roster size');coord=set();i=0
    for bi,b in enumerate(BLOCKS):
        for ri,r in enumerate(ROOTS):
            for rep in range(4):
                pair=f'{b}/{r}/r{rep}';order=ARMS if (bi+ri+rep)%2==0 else ARMS[::-1];a,z=rows[i:i+2];i+=2
                for u,arm in zip((a,z),order):
                    need(set(u)==UKEY and u['unit']==pair+'/'+arm and u['pair']==pair and u['arm']==arm and u['block']==b and u['root']==r and type(u['replicate']) is int and u['replicate']==rep and u['policy']=='dev_personal_transition_'+arm+'_v1','fixed pair order/stratum')
                    need(all(n256(u[k]) for k in ('index','world_seed','genome_seed','life_seed')) and u['world_sha256']==digest(u['world']) and u['genome_sha256']==digest(u['genome']),'numeric or input digest')
                need(all(exact(a[k],z[k]) for k in ('world_seed','genome_seed','life_seed','world','genome')),'paired inputs differ')
                c={a['index'],z['index'],a['world_seed'],a['genome_seed'],a['life_seed']};need(len(c)==5 and not coord&c,'coordinate collision');coord|=c
    need(len(coord)==80,'coordinate count');return coord
def review_for(plan,unit,marker_commit,plan_raw,binding_raw,delta_raw):
    lock=plan['source_lock']
    return {'allocation_sha256':h(plan_raw),'exclusion_sha256':h(delta_raw),'binding_sha256':h(binding_raw),'marker_commit':marker_commit,'source_commit':lock['source_commit'],'source_sha256':lock['source_sha256'],'arm_index':unit['index'],'world_seed':unit['world_seed'],'genome_seed':unit['genome_seed'],'life_seed':unit['life_seed'],'world_sha256':unit['world_sha256'],'genome_sha256':unit['genome_sha256'],'horizon':plan['horizon'],'policy':unit['policy'],'protocol':PROTOCOL}
def marker_payload(plan,plan_raw,binding_raw,delta_raw,pins,root):
    return {'schema':'i3-private-transition-consumed/v1','ref':CLAIM_REF,'manifest_sha256':h(plan_raw),'binding_sha256':h(binding_raw),'exclusion_delta_sha256':h(delta_raw),'transport_pins':pins,'source_commit':plan['source_lock']['source_commit'],'work_root_sha256':h(str(root).encode()),'assigned':assigned(plan['units']),'status':'CONSUMED_BEFORE_EXPOSURE_NO_RETRY'}
def validate_binding(plan,plan_raw,binding_raw,delta_raw,pins,root):
    import json
    b=json.loads(binding_raw);d=json.loads(delta_raw)
    need(binding_raw==canon(b)+b'\n' and delta_raw==canon(d)+b'\n','binding/exclusion canonical')
    check_plan(plan);need(plan_raw==canon(plan)+b'\n','plan bytes')
    required={'schema','scope','prereg_commit','prereg_pr','ci_head','ci_run','run_attempt','source_commit','manifest_sha256','transport_pins','exclusion_delta_sha256','work_root_sha256'}
    need(set(b)==required and b['schema']=='i3-private-transition-binding/v1' and b['scope']=='INTERNAL_DEV_ONLY' and type(b['run_attempt']) is int and b['run_attempt']==1 and hx(b['prereg_commit'],H40) and type(b['prereg_pr']) is int and b['prereg_pr']>0 and hx(b['ci_head'],H40) and type(b['ci_run']) is int and b['ci_run']>0 and b['source_commit']==plan['source_lock']['source_commit'] and b['manifest_sha256']==h(plan_raw) and exact(b['transport_pins'],pins) and b['exclusion_delta_sha256']==h(delta_raw) and b['work_root_sha256']==h(str(root).encode()),'binding differs')
    need(d['schema']=='i3-private-transition-exclusions/v1' and d['status']=='NO_CONFLICT_IN_REVIEWED_SCOPE' and d['global_freshness']=='NOT_ESTABLISHED' and exact(d['assigned'],assigned(plan['units'])) and d['unresolved_operational_claims']==[] and d['matching_blob_ids']==[] and d['live_claim_ref_absent'] is d['live_originals_ref_absent'] is True and exact(d['prior_completed_studies'],PRIOR) and all(hx(d[k]) for k in ('live_ref_snapshot_sha256','history_scan_sha256','history_ref_snapshot_sha256','history_refs_file_sha256','restored_payload_scan_sha256')),'exclusion review incomplete')
    need(type(d['reviewed_ref_changes']) is list and len(d['reviewed_ref_changes']) in (1,2),'missing explicit publication ref delta')
    return b,d
def expected_for(plan,unit,review,local_claim,local_entry,raw_sha):
    return {'review':review,'world':unit['world'],'genome':unit['genome'],'python':plan['python'],'engine_files':plan['source_lock']['engine_files'],'native_raw_sha256':raw_sha,'local_claim':local_claim,'local_entry':local_entry}
