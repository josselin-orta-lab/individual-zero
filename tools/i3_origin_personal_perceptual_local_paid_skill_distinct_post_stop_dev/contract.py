"""Prospective matched arrival observer contract, independently qualified source lock."""
from pathlib import Path
from tools.i3_origin_personal_perceptual_local_paid_skill_dev.prior import PRIOR
from .stops import STOPS
from .schedule import DOMAIN,BLOCKS,ROOTS,ALTERNATIVES,PATTERNS,ARMS,HORIZON,REPLICATES,WATER_DECAY,coordinate,stock
from tools.i3_private_transition_dev.native_cold import H40,H64,hx,exact
PROTOCOL="I3_DEV_PERSONAL_PERCEPTUAL_FEEDBACK_INTERNAL_ONLY"
from tools.i3_history_nonperiodic_support_dev.phase_contract import canon,h,digest,need

STUDY='docs/research/studies/'+DOMAIN.removesuffix('/v1')
CLAIM_REF='refs/heads/i3-dev-personal-perceptual-local-paid-skill-distinct-post-stop-20270101-consumed-once'
ORIGINALS_REF='refs/heads/i3-dev-personal-perceptual-local-paid-skill-distinct-post-stop-20270101-originals'
PREREG_REF='refs/heads/i3/personal-perceptual-local-paid-skill-distinct-post-stop-prereg-dev-20270101'
SOURCE_LOCK={'source_commit': 'fec802a3a0149212ea5b9caa49e6a22f6b3c3586', 'source_sha256': 'f6a9a0a5e8b1918b7dc5730e39d426abf04245d8176e0ae5fb904722a2fdeced', 'engine_files': 303, 'ci_head': '529a01ba30f1afd98f5b9a5fff99a9e15e9274e3', 'ci_run': 53055507047, 'ci_tree': 'be72e4ae7dc43a39ca2299a5b15723fce8a718aa'}
PYTHON={'implementation':'CPython','version':'3.12.16'}
UNIT_COUNT=640;PAIR_COUNT=320;COORD_COUNT=1600;MAX_TICKS=30720
DESIGN_SHA='8751e39cc572b0aede56f9ff9638ccaae3b3b800dbfed21f2271a31269302c91'
PLAN_KEYS={'schema','protocol','scope','source_lock','prereg_base_commit','python','horizon','units','design_sha256','maximum_lives','maximum_motor_ticks','paired_seed_count','distinct_numeric_coordinates','prior_completed_studies','prior_stopped_reservations','max_original_bytes_per_unit','max_gzip_bytes_per_unit','custody','gate','disposition','scientific_verdict'}
BODY_LAWS={'energy_per_cycle': 0.02, 'energy_per_memory_item': 0.0002, 'energy_per_replay': 0.005, 'energy_per_simulated_step': 0.002, 'food_decay': 0.2, 'min_water_for_metabolism': 0.05, 'rest_food_cost_per_integrity': 0.1, 'rest_integrity_gain': 0.2, 'sleep_energy_gain': 3.0, 'sleep_food_cost_per_energy': 0.05, 'sleep_vigilance_gain': 4.0, 'version': 'i3-body-laws-v2', 'vigilance_per_cycle': 0.05, 'vigilance_per_replay': 0.01, 'vigilance_per_simulated_step': 0.002, 'water_decay': 0.4}
POLICIES={'perceptual-feedback-truth':'dev_personal_perceptual_feedback_truth_masked_v1','perceptual-feedback-control':'dev_personal_perceptual_feedback_masked_v1'}
GATE={'complete_pairs':320,'matched_inputs':'EXACT_WORLD_GENOME_LIFE_SOURCE_ONLY_OBSERVER_POLICY_DIFFERS',
      'parity':'ALL_NATIVE_DECISION_FUNDING_BODY_PERCEPTUAL_FEEDBACK_STATE_GEOMETRY_AND_REPLAYED_WATER_MATCH',
      'arrival_scope':'PAID_LOCAL_PULSE_HISTORY_FUNDED_SHORTEST_ROUTE_NOMINAL_NEIGHBOR_ACCESS_LABEL_NOT_ACTUAL_ARRIVAL',
      'support_coverage':'REPORT_EVERY_STRATUM_AND_UNDEFINED_DENOMINATOR_SEPARATE_FROM_PARITY',
      'primary_descriptive':'EXTERNAL_ELIGIBLE_ACTUAL_AND_CONDITIONAL_PAID_PERSONAL_FEEDBACK_AFTER_CAPTURE12_SAME_BLOCK_GAP2_DESCRIPTIVE_AND_SEPARATE_LOCAL_PAID_SKILL_SHADOW_SEPARATE_SENSOR_DISAGREEMENT_AND_BLOCK_PROFILE_NO_POOLING_GATE','engineering_feedback_coverage':'MINIMUM_8_SETTLED_FORECASTS_4_PAIRS_PER_CELL_DESCRIPTIVE_NO_ADAPTIVE_GATE', 'performance':'NO_NATIVE_POLICY_GAIN_TEST_DETACHED_LOCAL_PAID_SKILL_SHADOW_ONLY','independent_full_state_replay':'NOT_ESTABLISHED','retry':False}

UKEY={'unit','pair','arm','block','root','alternative','stock_pattern','replicate','index','world_seed','genome_seed','life_seed','genome','genome_sha256','world','world_sha256','policy'}

def n256(x):return type(x) is int and x>0 and x.bit_length()==256

def assigned(units):
    return [{k:u[k] for k in ('unit','pair','arm','block','root','alternative','stock_pattern','index','world_seed','genome_seed','life_seed','world_sha256','genome_sha256','policy')} for u in units]

def coordinate_set(units):return {u[k] for u in units for k in ('index','world_seed','genome_seed','life_seed')}

def check_world(u):
    w=u['world'];root=u['root'];ecology=u['alternative'];rep=u['replicate'];ws=u['world_seed']
    origin=stock(u['block'],root,ecology,rep,u['stock_pattern'],'origin')
    alternative=stock(u['block'],root,ecology,rep,u['stock_pattern'],'alternative')
    need(w['name']==DOMAIN+'/'+u['pair'] and w['width']==3+ROOTS.index(root) and w['height']==2 and w['spawn']==[1,0]
         and exact(w['body'],[80.,65.,45.,95.,100.]),'world geometry/body differs')
    water={tuple(pos):v for pos,v in w['water']}
    need(len(w['water'])==len(water)==2 and exact(water[(1,0)],{'gain':25.,'stock':origin[0],'max_stock':1,'restock_every':0})
         and exact(water[(0,1)],{'gain':18.,'stock':alternative[0],'max_stock':1,'restock_every':0}),'availability treatment differs')
    want=[[t,'water_stock',list(pos),seq[t]] for t in range(1,HORIZON+1) for pos,seq in (((1,0),origin),((0,1),alternative))]
    need(exact(w['changes'],want),'exogenous stock schedule differs')
    need(exact(w['food'],[[[w['width']-1,1],{'token':'nutrient-a','quantity':4,'max_quantity':4,'restock_every':0}]])
         and exact(w['token_effects'],[['nutrient-a',[16.,0.]]]),'non-treatment resource differs')
    need(exact(w['laws'],BODY_LAWS|{'water_decay':WATER_DECAY}),'fixed load/body laws differ')

def check_plan(p):
    need(hx(DESIGN_SHA),'unbound structural design must not admit a plan')
    need(set(p)==PLAN_KEYS and p['schema']==DOMAIN and p['protocol']==PROTOCOL and p['scope']=='INTERNAL_DEV_ONLY_PROSPECTIVE_NO_SCIENTIFIC_ADMISSION'
         and p['disposition']=='PREREGISTRATION_ONLY_NOT_CONSUMED' and p['scientific_verdict']=='NOT_ISSUED','plan scope')
    need(type(SOURCE_LOCK) is dict and set(SOURCE_LOCK)=={'source_commit','source_sha256','engine_files','ci_head','ci_run','ci_tree'}
         and all(hx(SOURCE_LOCK[k],H40) and SOURCE_LOCK[k]!='0'*40 for k in ('source_commit','ci_head','ci_tree'))
         and hx(SOURCE_LOCK['source_sha256']) and type(SOURCE_LOCK['engine_files']) is int and SOURCE_LOCK['engine_files']>0
         and type(SOURCE_LOCK['ci_run']) is int and SOURCE_LOCK['ci_run']>0
         and exact(p['source_lock'],SOURCE_LOCK) and exact(p['python'],PYTHON) and hx(p['prereg_base_commit'],H40) and p['prereg_base_commit']!='0'*40,'exact source/base lock')
    need(p['horizon']==HORIZON and p['maximum_lives']==UNIT_COUNT and p['maximum_motor_ticks']==MAX_TICKS
         and p['paired_seed_count']==PAIR_COUNT and p['distinct_numeric_coordinates']==COORD_COUNT
         and p['max_original_bytes_per_unit']==16*1024*1024 and p['max_gzip_bytes_per_unit']==2*1024*1024
         and exact(p['prior_completed_studies'],PRIOR) and exact(p['prior_stopped_reservations'],STOPS) and p['design_sha256']==DESIGN_SHA and exact(p['gate'],GATE),'fixed prospective counts/gate')
    need(exact(p['custody'],{'claim_ref':CLAIM_REF,'originals_ref':ORIGINALS_REF,'one_shot':True,'retry':False,'external_independence':False}),'custody scope')
    rows=p['units'];need(type(rows) is list and len(rows)==UNIT_COUNT,'arm count')
    seen=set();i=0
    for bi,block in enumerate(BLOCKS):
        for ri,root in enumerate(ROOTS):
            for ei,ecology in enumerate(ALTERNATIVES):
                for pi,pattern in enumerate(PATTERNS):
                    for rep in range(REPLICATES):
                        pair=f'{block}/{root}/{ecology}/{pattern}/r{rep}'
                        order=ARMS if (bi+ri+ei+pi+rep)%2==0 else ARMS[::-1]
                        a,b=rows[i:i+2];i+=2
                        for u,arm in zip((a,b),order):
                            name=pair+'/'+arm
                            need(set(u)==UKEY and u['unit']==name and u['pair']==pair and u['arm']==arm
                                 and u['block']==block and u['root']==root and u['alternative']==ecology and u['stock_pattern']==pattern
                                 and type(u['replicate']) is int and u['replicate']==rep
                                 and u['policy']==POLICIES[arm],'fixed pair order/stratum')
                            need(u['index']==coordinate(name,'arm-index') and all(u[k]==coordinate(pair,role) for k,role in
                                 (('world_seed','world-seed'),('genome_seed','genome-seed'),('life_seed','life-seed')))
                                 and all(n256(u[k]) for k in ('index','world_seed','genome_seed','life_seed')),'coordinate derivation differs')
                            need(u['world_sha256']==digest(u['world']) and u['genome_sha256']==digest(u['genome']),'input digest differs')
                            check_world(u)
                        need(all(exact(a[k],b[k]) for k in ('world_seed','genome_seed','life_seed','genome')),'paired seed/genome differs')
                        need(exact(a['world'],b['world']) and a['world_sha256']==b['world_sha256'],'paired world differs')
                        c={a['index'],b['index'],a['world_seed'],a['genome_seed'],a['life_seed']}
                        need(len(c)==5 and not seen&c,'coordinate collision');seen|=c
    need(len(seen)==COORD_COUNT,'coordinate count');return seen

def review_for(plan,unit,marker_commit,plan_raw,binding_raw,delta_raw):
    lock=plan['source_lock']
    return {'allocation_sha256':h(plan_raw),'exclusion_sha256':h(delta_raw),'binding_sha256':h(binding_raw),
            'marker_commit':marker_commit,'source_commit':lock['source_commit'],'source_sha256':lock['source_sha256'],
            'arm_index':unit['index'],'world_seed':unit['world_seed'],'genome_seed':unit['genome_seed'],'life_seed':unit['life_seed'],
            'world_sha256':unit['world_sha256'],'genome_sha256':unit['genome_sha256'],'horizon':plan['horizon'],
            'policy':unit['policy'],'protocol':PROTOCOL}

def expected_for(plan,unit,review,local_claim,local_entry,raw_sha):
    return {'review':review,'world':unit['world'],'genome':unit['genome'],'python':plan['python'],
            'engine_files':plan['source_lock']['engine_files'],'native_raw_sha256':raw_sha,'local_claim':local_claim,'local_entry':local_entry}

def candidate_bytes(plan):
    return canon({'schema':'i3-internal-dev-coordinate-candidate-review/v1','purpose':'REVIEW_ONLY_NOT_RESERVATION',
                  'coordinates':sorted(coordinate_set(plan['units'])),'design_sha256':plan['design_sha256']})+b'\n'

def marker_payload(plan,plan_raw,binding_raw,delta_raw,pins,root_sha):
    return {'schema':'i3-origin-perceptual-local-paid-skill-distinct-post-stop-consumed/v1','ref':CLAIM_REF,'manifest_sha256':h(plan_raw),
            'binding_sha256':h(binding_raw),'exclusion_delta_sha256':h(delta_raw),'transport_pins':pins,
            'source_commit':plan['source_lock']['source_commit'],'work_root_sha256':root_sha,
            'assigned':assigned(plan['units']),'status':'CONSUMED_BEFORE_EXPOSURE_NO_RETRY'}

def validate_binding(plan,plan_raw,binding_raw,delta_raw,pins,root_sha):
    import json
    check_plan(plan);need(plan_raw==canon(plan)+b'\n','plan bytes')
    b=json.loads(binding_raw);d=json.loads(delta_raw)
    need(binding_raw==canon(b)+b'\n' and delta_raw==canon(d)+b'\n','binding canonical')
    expected={'schema','scope','prereg_commit','prereg_pr','ci_head','ci_run','run_attempt','source_commit','prereg_base_commit',
              'manifest_sha256','transport_pins','exclusion_delta_sha256','work_root_sha256'}
    need(set(b)==expected and b['schema']=='i3-origin-perceptual-local-paid-skill-distinct-post-stop-binding/v1' and b['scope']=='INTERNAL_DEV_ONLY'
         and b['run_attempt']==1 and type(b['run_attempt']) is int and hx(b['prereg_commit'],H40) and hx(b['ci_head'],H40)
         and all(type(b[k]) is int and b[k]>0 for k in ('prereg_pr','ci_run'))
         and b['source_commit']==SOURCE_LOCK['source_commit'] and b['prereg_base_commit']==plan['prereg_base_commit']
         and b['manifest_sha256']==h(plan_raw) and exact(b['transport_pins'],pins) and b['exclusion_delta_sha256']==h(delta_raw)
         and hx(root_sha) and root_sha==b['work_root_sha256'],'binding differs')
    delta_keys={'schema','status','global_freshness','assigned','unresolved_operational_claims','matching_blob_ids','live_claim_ref_absent','live_originals_ref_absent','prior_completed_studies','prior_stopped_reservations','live_ref_snapshot_sha256','history_scan_sha256','history_ref_snapshot_sha256','history_refs_file_sha256','reviewed_ref_changes','restored_payload_scan_sha256','candidate_sha256','coordinate_set_sha256'}
    need(set(d)==delta_keys and d['schema']=='i3-origin-perceptual-local-paid-skill-distinct-post-stop-exclusions/v1' and d['status']=='NO_CONFLICT_IN_REVIEWED_SCOPE'
         and d['global_freshness']=='NOT_ESTABLISHED' and exact(d['assigned'],assigned(plan['units']))
         and d['unresolved_operational_claims']==d['matching_blob_ids']==[] and d['live_claim_ref_absent'] is d['live_originals_ref_absent'] is True
         and exact(d['prior_completed_studies'],PRIOR) and exact(d['prior_stopped_reservations'],STOPS) and all(hx(d[k]) for k in ('live_ref_snapshot_sha256','history_scan_sha256','history_ref_snapshot_sha256','history_refs_file_sha256','restored_payload_scan_sha256','candidate_sha256','coordinate_set_sha256'))
         and d['candidate_sha256']==h(candidate_bytes(plan)) and d['coordinate_set_sha256']==h(canon(sorted(coordinate_set(plan['units'])))+b'\n')
         and isinstance(d['reviewed_ref_changes'],list) and len(d['reviewed_ref_changes']) in (1,2),'exclusions incomplete')
    changes=[{'ref':'refs/heads/main','before':plan['prereg_base_commit'],'after':b['prereg_commit']}]
    if len(d['reviewed_ref_changes'])==2:changes.append({'ref':PREREG_REF,'before':None,'after':b['ci_head']})
    need(exact(d['reviewed_ref_changes'],sorted(changes,key=lambda x:x['ref'])),'publication change record differs')
    return b,d
