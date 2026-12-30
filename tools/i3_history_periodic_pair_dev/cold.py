"""Engine-free paired native trace and detached profile comparison."""
import math,re
from .history_contract import check as verify_native
from .phase_contract import canon,h,need
from tools.i3_history_representation_cold import validate as validate_profile
from .roster import check_plan_pairs
from .coverage import coverage,group_coverage

TIMING={'mean_step_ms','run_elapsed_ms'}
PROFILE_SCOPE='DETACHED_PROFILE_NOT_NATIVE_EVIDENCE_HEAD'
SHA=re.compile(r'[a-f0-9]{64}\Z')

def normalized(out):
    need(type(out) is dict and TIMING<=set(out),'native timing metadata absent')
    need(all(type(out[k]) in (int,float) and math.isfinite(out[k]) and out[k]>=0 for k in TIMING),'invalid timing metadata')
    return canon({k:v for k,v in out.items() if k not in TIMING})

def envelope(unit,out,raw_sha,gzip_sha,rows):
    on=unit['observer_enabled'];need(type(on) is bool and ((type(rows) is list) if on else rows is None),'paired profile arm differs')
    return {'schema':'i3-history-periodic-pair-envelope/v1','unit':unit['unit'],'pair':unit['pair'],'arm':unit['arm'],'status':'DETACHED_PROFILE_CAPTURED' if on else 'CONTROL_PROFILE_NOT_REQUESTED','native_manifest_id':out['manifest_id'],'native_trace_head':out['trace_head'],'native_evidence_head':out['evidence_head'],'native_raw_sha256':raw_sha,'native_gzip_sha256':gzip_sha,'rows':rows,'scope':PROFILE_SCOPE}

def check(plan,unit,out,env,raw_sha,gzip_sha):
    # Native reference source unchanged; verify exact funded phases, direct
    # capture and motor chronology independently before accepting detached rows.
    base=verify_native(plan,unit,out);need(set(env)=={'schema','unit','pair','arm','status','native_manifest_id','native_trace_head','native_evidence_head','native_raw_sha256','native_gzip_sha256','rows','scope'} and env==envelope(unit,out,raw_sha,gzip_sha,env['rows']),'profile envelope differs')
    need(out['learning_intervention']=='normal' and out['retained_outcome_learning_updates']==out['cognitive_accounting']['learning_updates'] and out['shadow_discarded_outcome_updates']==0 and SHA.fullmatch(out['outcome_model_sha256']) and SHA.fullmatch(out['spatial_beliefs_sha256']) and type(out['observer_internal_position']) is list and len(out['observer_internal_position'])==2 and all(type(x) is int for x in out['observer_internal_position']),'native postmortem digests differ')
    profile=validate_profile(env['rows'],out) if unit['observer_enabled'] else None
    if profile is not None:profile['periodic_coverage']=coverage(unit,env['rows'],out);need(profile['periodic_coverage']['counts']['dry_nonvisible_target_scores']==base['periodic_native']['counts'].get('dry_nonvisible_target_scores',0),'periodic native/sonde score coverage differs')
    if profile is not None:need(profile['steps']==out['steps_lived'] and profile['scientific_verdict']=='NOT_ISSUED','profile linkage disposition differs')
    base.update(status='PAIRED_ARM_NATIVE_DEV_SEALED',pair=unit['pair'],arm=unit['arm'],native_normalized_sha256=h(normalized(out)),profile_envelope_sha256=h(canon(env)+b'\n'),profile=profile)
    return base

def pair_check(a,b,receipt_a,receipt_b):
    need(receipt_a['pair']==receipt_b['pair'] and {receipt_a['arm'],receipt_b['arm']}=={'control','profiled'},'paired receipt mismatch')
    need(a['manifest']==b['manifest'] and a['manifest_id']==b['manifest_id'] and a['life_seed']==b['life_seed'],'pair manifest/input mismatch')
    na,nb=normalized(a),normalized(b);need(receipt_a['native_normalized_sha256']==h(na) and receipt_b['native_normalized_sha256']==h(nb),'normalized receipt mismatch');same=na==nb
    da={k:v for k,v in a.items() if k not in TIMING};db={k:v for k,v in b.items() if k not in TIMING};keys=sorted(k for k in set(da)|set(db) if k not in da or k not in db or canon(da[k])!=canon(db[k]));need(same==(not keys),'pair normalized difference mismatch')
    first=None
    if 'trace' in keys:
        ta=a['trace'];tb=b['trace'];first=next((i+1 for i,(x,y) in enumerate(zip(ta,tb)) if canon(x)!=canon(y)),min(len(ta),len(tb))+1 if len(ta)!=len(tb) else None)
    profile=receipt_a['profile'] if receipt_a['arm']=='profiled' else receipt_b['profile'];need(type(profile) is dict and profile['scientific_verdict']=='NOT_ISSUED' and (receipt_a['profile'] is None)!=(receipt_b['profile'] is None),'paired observer arm witness differs')
    return {'pair':receipt_a['pair'],'status':'NATIVE_NORMALIZED_BYTE_EQUAL' if same else 'NATIVE_NORMALIZED_DIVERGENCE','normalized_sha256_a':h(na),'normalized_sha256_b':h(nb),'different_top_level_keys':keys,'first_trace_difference_tick':first,'profile_counts':profile['counts'],'periodic_counts':profile['periodic_coverage']['counts'],'scope':'MATCHED_INTERNAL_PROFILE_NEUTRALITY_NOT_EXTERNAL_INDEPENDENCE'}

def summarize(plan,pairs,complete):
    check_plan_pairs(plan);different=[x for x in pairs if x['status']=='NATIVE_NORMALIZED_DIVERGENCE'];status='DEV_PAIRED_PROFILE_DIVERGENCE_STOP' if different else ('DEV_PAIRED_PROFILE_PARITY_PASS' if complete and len(pairs)==plan['paired_seed_count'] else 'DEV_PAIRED_PROFILE_INCOMPLETE_NO_RETRY')
    report={'status':status,'complete_pairs':len(pairs),'expected_pairs':plan['paired_seed_count'],'equal_pairs':sum(x['status']=='NATIVE_NORMALIZED_BYTE_EQUAL' for x in pairs),'divergent_pairs':len(different),'fractional_nonvisible_profile_score_rows':sum(x['profile_counts'].get('nonvisible_fractional_belief_score_rows',0) for x in pairs),'unequal_branch_return_profile_score_rows':sum(x['profile_counts'].get('unequal_branch_return_scores',0) for x in pairs),'scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED','periodic_coverage':group_coverage(pairs,complete and len(pairs)==plan['paired_seed_count'] and not different),'scope':'Matched identical-input technical parity and distinct periodic coverage; no independent-sample or causal-effect inference'}
    return report
