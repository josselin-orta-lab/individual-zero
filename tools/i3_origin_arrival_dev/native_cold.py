"""Engine-free cold validation of the new arrival observer and matched truth control.

Caller supplies independently reviewed arm context, source/world/genome and
raw bytes hash. No native runtime imports, no regeneration, no claim of
external independence, world physics or scientific causality.
"""
import json,re,math
from collections import Counter
from tools.i3_origin_truth_dev.score_truth import score_life as score_truth_life
from .score_arrival import score_life as score_arrival_life
from tools.i3_hydration_load_dev.water_path import audit as water_audit
from tools.i3_history_nonperiodic_support_dev.phase_contract import (
    canon,h,digest,need,body,phase,vector,same,WORK,CHANNELS,FIELDS,BASE)
from tools.i3_optional_acquisition_dev.verify_native_transition_consumer import verify_registered
from tools.i3_optional_acquisition_dev.verify_settlement_chain import initial_private,replay_private
H64=re.compile('[0-9a-f]{64}\\Z');H40=re.compile('[0-9a-f]{40}\\Z')
ARRIVAL_POLICY='dev_personal_transition_arrival_truth_masked_v1'
CONTROL_POLICY='dev_personal_transition_truth_masked_v1'
POLICIES={ARRIVAL_POLICY:'masked',CONTROL_POLICY:'masked'}
PROTOCOL='I3_DEV_PERSONAL_TRANSITION_INTERNAL_ONLY'
MKEY={'schema','execution_model','protocol','source','python','world','world_sha256','genome','life_seed','horizon','experimental_policy'}
REVIEW={'allocation_sha256','exclusion_sha256','binding_sha256','marker_commit','source_commit','source_sha256','arm_index','world_seed','genome_seed','life_seed','world_sha256','genome_sha256','horizon','policy','protocol'}
FUNDING={'NO_PROCESSING_BUDGET':'no_processing_budget','NO_FUNDED_SCORE':'no_funded_score','NO_FUNDED_MOTOR':'control_rejected','FUNDED':'action_admitted'}
FAMILIES={'resource','movement','exploration','rest'}
def exact(a,b):return canon(a)==canon(b)
def hx(x,p=H64):return type(x) is str and p.fullmatch(x) is not None
def count(x):return type(x) is int and x>=0
def number(x):return type(x) in (int,float) and math.isfinite(x)
def check_review(r):
    need(type(r) is dict and set(r)==REVIEW,'external review roster')
    need(all(hx(r[k]) for k in ('allocation_sha256','exclusion_sha256','binding_sha256','source_sha256','world_sha256','genome_sha256')) and all(hx(r[k],H40) for k in ('marker_commit','source_commit')),'review digests')
    need(all(count(r[k]) for k in ('arm_index','world_seed','genome_seed','life_seed')) and count(r['horizon']) and 1<=r['horizon']<=64 and r['policy'] in POLICIES and r['protocol']==PROTOCOL,'review coordinates/scope')
def admission(expected,m,out):
    r=expected['review'];check_review(r)
    need(type(m) is dict and set(m)==MKEY and m['schema']=='i3-life-manifest/v2' and m['execution_model']=='i3-funded-v2' and m['protocol']==PROTOCOL,'native manifest scope')
    src=m['source'];need(set(src)=={'files','sha256','git_head','working_tree_dirty'} and type(src['files']) is dict and len(src['files'])==expected['engine_files'] and all(type(k) is str and hx(v) for k,v in src['files'].items()) and src['sha256']==r['source_sha256']==digest(src['files']) and src['git_head']==r['source_commit'] and src['working_tree_dirty'] is False,'source identity')
    need(exact(m['world'],expected['world']) and m['world_sha256']==r['world_sha256']==digest(m['world']) and exact(m['genome'],expected['genome']) and out['genome']==r['genome_sha256']==digest(m['genome']),'world/genome identity')
    origin=m['world']['spawn'];sources=[v for pos,v in m['world']['water'] if exact(pos,origin)]
    need(type(origin) is list and len(origin)==2 and all(type(x) is int for x in origin) and len(sources)==1
         and (sources[0]['stock'] is None or type(sources[0]['stock']) is int and sources[0]['stock']>=0),'declared origin water source required for truth audit')
    need(exact(m['python'],expected['python']) and type(m['life_seed']) is int and type(m['horizon']) is int and m['life_seed']==out['life_seed']==r['life_seed'] and m['horizon']==out['horizon']==r['horizon'] and out['world']==m['world']['name'],'runtime/seed/horizon identity')
    policy=m['experimental_policy'];arrival=r['policy']==ARRIVAL_POLICY
    fields={'name','mode','scope','admission','truth_observer'}|({'arrival_observer'} if arrival else set())
    need(type(policy) is dict and set(policy)==fields and policy['name']==r['policy'] and policy['mode']=='masked' and policy['scope']=='INTERNAL_DEV_NO_SCIENTIFIC_ADMISSION' and exact(out['experimental_policy'],policy),'explicit masked DEV policy')
    need('private_origin_truth_witness' in out and policy['truth_observer']=='ORIGIN_PREDECISION_WORLD_BIT_EXTERNAL_ONLY_V1','truth observer identity differs')
    need(('private_origin_arrival_witness' in out)==arrival and (not arrival or policy['arrival_observer']=='FUNDED_ORIGIN_TRAVEL_OFFSET_EXTERNAL_ONLY_V1'),'arrival observer identity differs')
    a=policy['admission'];need(type(a) is dict and set(a)=={'claim','entry','entry_sha256','may_retry'} and a['may_retry'] is False,'admission fields')
    claim={'schema':'i3-internal-dev-native-claim/v1','key':digest([r['allocation_sha256'],r['arm_index']]),'review':r,'review_sha256':digest(r),'status':'CLAIMED_BEFORE_WORLD_NO_RETRY'}
    need(exact(a['claim'],claim),'recorded claim differs from external review')
    identity={k:r[k] for k in ('source_commit','source_sha256','world_sha256','genome_sha256','life_seed','horizon','policy','protocol')}
    entry={'claim_sha256':digest(claim),'actual_identity':identity,'pre_policy_manifest_sha256':digest({k:v for k,v in m.items() if k!='experimental_policy'}),'status':'ENTRY_BEFORE_WORLD_NO_RETRY'}
    need(exact(a['entry'],entry) and a['entry_sha256']==digest(entry),'native entry differs from exact inputs')
    # A separate local durable-file readback is supplied by the transport.
    need(exact(expected['local_claim'],claim) and exact(expected['local_entry'],entry),'durable local claim/entry readback differs')
    return policy

def competition(row,r,private):
    info=r['info'];d=info['observer'];dw=r['funding_phases']['decision']['work'];funding=info['funding']
    need(funding in FUNDING and d['decision_outcome']==row['decision_outcome']==FUNDING[funding] and row['funding']==funding and row['step_observation']=='POST_DECISION_PRE_PHYSICS','decision funding category')
    need(vector(row['body_before_decision'],r['funding_phases']['decision']['body_before']) and vector(d['pre_body'],row['body_before_decision']) and exact(row['paid_decision_work'],dw) and row['chosen_option']==r['option']==info['option'] and row['physical_action']==r['action'] and exact(row['physical_param'],r['param']),'competition/native identity')
    offered,scored,rejected=(d[k] for k in ('offered_options','scored_options','rejected_controls'))
    need(all(count(v) for v in (offered,scored,rejected)) and rejected<=scored<=offered and row['offered_options']==offered and row['scored_options']==scored,'option counts')
    for f,n in (('offered_families',offered),('scored_families',scored)):
        need(type(d[f]) is dict and set(d[f])==FAMILIES and all(count(v) for v in d[f].values()) and sum(d[f].values())==n and exact(row[f],d[f]),'family counts')
    witness=d['score_witness'];need(type(witness) is list and len(witness)==scored and exact(row['paid_option_scores'],witness),'paid score witness')
    names=[]
    for x in witness:
        n=x['option'];need(type(n) is str and n not in names,'duplicate option');names.append(n)
        need(all(number(x[k]) for k in ('base_return','curiosity_bonus_applied','risk_penalty_applied','total_score','curiosity_bonus_computed','risk_penalty_computed')) and abs(x['total_score']-(x['base_return']+x['curiosity_bonus_applied']+x['risk_penalty_applied']))<=1e-9 and x['curiosity_bonus_applied']==x['curiosity_bonus_computed'] and x['risk_penalty_applied']==x['risk_penalty_computed'],'paid score arithmetic')
    # Extra personal blocks really paid, unlike the historical reference-only
    # cycle equality. All underlying semantic receipts are checked separately.
    extra=0
    if private['refresh']=='PAID':
        mem=private['memory'];extra+=mem['storage_after']['cycles']-mem['storage_before']['cycles']
        if 'optional' in private:
            o=private['optional'];extra+=o['work_after']['cycles']-o['work_before']['cycles']
    comp=row['competition'];need(exact(comp,d.get('competition_witness')),'competition witness')
    if funding in ('NO_PROCESSING_BUDGET','NO_FUNDED_SCORE'):
        need(comp is None and scored==rejected==0 and r['action'] is None and r['option'] is None,'pre-control outcome')
        if funding=='NO_PROCESSING_BUDGET':need(offered==0 and not any(dw.values()) and extra==0,'unfunded processing')
        else:need(dw['cycles']==3+extra,'base plus private cycles')
    else:
        need(type(comp) is dict and scored>0 and comp['scored_order']==names and count(comp['paid_competition_cycles']) and dw['cycles']==3+extra+comp['paid_competition_cycles'],'competition billed cycles')
        winner=comp['winner_before_control'];order=comp['control_order'];attempts=comp['control_attempts']
        need(winner in names and order==[winner]+[x['option'] for x in sorted(witness,key=lambda x:-x['total_score']) if x['option']!=winner] and [x['option'] for x in attempts]==order[:len(attempts)] and all(type(x['admitted']) is bool for x in attempts),'control order')
        ties=comp['tie_candidates'];need(type(ties) is list and ties==sorted(set(ties)) and winner in ties and set(ties)<=set(names) and comp['selection_mechanism'] in ('threshold_crossing','raw_score_fallback'),'tie selection')
        if comp['selection_mechanism']=='raw_score_fallback':
            best=max(x['total_score'] for x in witness);need(ties==sorted(x['option'] for x in witness if x['total_score']>=best-1e-12),'fallback tie set')
        admitted=[x for x in attempts if x['admitted']]
        need(rejected==len(attempts)-len(admitted),'rejected count')
        if funding=='FUNDED':
            need(len(admitted)==1 and attempts[-1]==admitted[0] and comp['status']=='ACTION_ADMITTED' and comp['final_admitted_option']==admitted[0]['option']==r['option'] and comp['final_admitted_action']==r['action']==d['admitted_action'] and r['action'] is not None,'admitted motor')
        else:need(not admitted and len(attempts)==len(order) and comp['status']=='ALL_CONTROLS_REJECTED' and comp['final_admitted_option'] is None and r['action'] is None and r['option'] is None,'control rejected')

def verify_original(raw,expected):
    need(type(raw) is bytes and type(expected) is dict and set(expected)=={'review','world','genome','python','engine_files','native_raw_sha256','local_claim','local_entry'} and hx(expected['native_raw_sha256']) and h(raw)==expected['native_raw_sha256'],'external original byte pin differs')
    out=json.loads(raw);need(raw==canon(out)+b'\n','noncanonical original')
    m=out['manifest'];policy=admission(expected,m,out);rview=expected['review']
    need(out['manifest_id']==digest(m) and out['effect_readout']=='full' and out['score_addend_mode']=='normal','manifest seal/reference primitives')
    trace=out['trace'];n=out['steps_lived'];need(type(trace) is list and type(n) is int and 0<n==len(trace)<=rview['horizon'],'trace length')
    observer=out['observer_full_competition'];rows=observer['steps'];need(observer['schema']=='i3-p5e-full-paid-competition/v1' and observer['status']=='DEVELOPMENT_ONLY_EXTERNAL_WITNESS' and type(rows) is list and len(rows)==n,'competition coverage')
    side=out['private_transition_settlement'];ctx={'manifest_id':out['manifest_id'],'admission_receipt_sha256':digest(policy['admission'])};ctxsha=digest(ctx)
    need(side['schema']=='i3-internal-dev-private-settlement/v1' and side['scope']=='INTERNAL_DEV_NO_SCIENTIFIC_VERDICT' and exact(side['context'],ctx) and type(side['rows']) is list and len(side['rows'])==n,'private settlement identity')
    l=m['world']['laws'];need(l['version']=='i3-body-laws-v2' and all(number(v) and v>=0 for k,v in l.items() if k!='version'),'body laws')
    prev=m['world']['body'];native=out['manifest_id'];private=ctxsha;s=initial_private()
    physical=h(json.dumps([out['genome'],out['world'],out['life_seed'],out['horizon']],separators=(',',':')).encode())
    totals={c:{k:0. for k in FIELDS} for c in CHANNELS};actions=Counter();updates=replays=0;counts=Counter();fo=Counter();fs=Counter();receipts=[];contrasts=[];state_tail=None
    for tick,(r,row,pv) in enumerate(zip(trace,rows,side['rows']),1):
        need(type(r['t']) is int and r['t']==tick and not (tick<n and r['dead']),'trace continuity')
        need(r['dead']==[name for name,i in (('zero_food',1),('zero_water',2),('zero_integrity',3)) if body(r['body'])[i]<=0.0] and type(r['pos']) is list and len(r['pos'])==2 and all(type(x) is int for x in r['pos']),'death/position')
        need(r['action'] in (None,'se_deplacer','collecter','manger','boire','dormir','attendre'),'unknown motor')
        p=r['funding_phases'];need(set(p)=={'decision','learning'},'phase roster');dw,da=phase(p['decision'],l);lw,la=phase(p['learning'],l)
        need(vector(p['decision']['body_before'],prev) and vector(p['learning']['body_after_debit'],r['body']) and exact(r['cognitive_work'],{k:dw[k]+lw[k] for k in WORK}),'phase chronology/aggregate')
        acct=r['cognitive_accounting'];need(set(acct)==set(CHANNELS) and all(set(acct[c])==set(FIELDS) for c in CHANNELS),'accounting shape')
        for c in CHANNELS:
            for k in FIELDS:
                need(same(acct[c][k],da[c][k]+la[c][k]),'phase aggregate debit');totals[c][k]+=acct[c][k]
        paid=any(lw.values());need(not paid or lw['cycles']>=2,'learning base work');need(not r['dead'] or not paid,'post-terminal learning');updates+=int(paid);replays+=lw['replays']
        info=r['info'];receipt=info['dev_personal_transition'];need(receipt['mode']==policy['mode'] and exact(receipt['body'],p['decision']['body_before']) and exact(receipt['laws'],l) and exact(receipt['total_work'],dw),'private receipt/native decision debit')
        receipts.append({'action':r['action'],'param':r['param'],'work':dw,'info':info,'world_accounting':da})
        competition(row,r,receipt)
        diag=info['observer'];counts[FUNDING[info['funding']]]+=1
        for k in ('offered_options','scored_options','rejected_controls'):counts[k]+=diag[k]
        fo.update(diag['offered_families']);fs.update(diag['scored_families'])
        s=replay_private(s,receipt);need(exact(pv['private_state'],s) and pv['private_state_sha256']==digest(s),'private snapshot reconstruction')
        record={k:r[k] for k in BASE};native=digest({'previous':native,'record':record,'work':r['cognitive_work'],'accounting':acct,'funding_phases':p});physical=h((physical+json.dumps(record,separators=(',',':'),sort_keys=True)).encode())
        need(all(hx(pv[k]) for k in ('pre_native_state_sha256','post_native_state_sha256','capture_sha256')) and (state_tail is None or pv['pre_native_state_sha256']==state_tail),'observer state digest continuity')
        state_tail=pv['post_native_state_sha256']
        item={'previous':private,'context_sha256':ctxsha,'t':tick,'native_step_head':native,'info_sha256':digest(info),'private_state_sha256':digest(s),'pre_native_state_sha256':pv['pre_native_state_sha256'],'post_native_state_sha256':state_tail,'capture_sha256':pv['capture_sha256']}
        private=digest(item);need(exact(pv,item|{'head':private,'private_state':s}),'private chain/native step binding')
        o=receipt.get('optional');q=o['raw_paid_estimate'] if o is not None else None
        if q is not None and q['probability'] is not None and q['probability']!=o['baseline_p'] and o['success_return']!=o['failure_return']:
            contrasts.append({'tick':tick,'raw_q':q['probability'],'prior_p':o['baseline_p'],'used_p':o['used_p'],'paid_support':q['support'],'branch_change':o['baseline_mixed_return']!=o['consumed_mixed_return']})
        actions[r['action'] if r['action'] is not None else 'physical_inactivity']+=1;prev=r['body']
    aggregate=out['observer_decision_diagnostics']
    need(all(count(aggregate[k]) and aggregate[k]==counts[k] for k in (*FUNDING.values(),'offered_options','scored_options','rejected_controls')) and aggregate['offered_families']=={k:fo[k] for k in FAMILIES} and aggregate['scored_families']=={k:fs[k] for k in FAMILIES},'competition aggregate')
    a=out['cognitive_accounting'];dead=trace[-1]['dead'];terminal='dead' if dead else 'censored';need(out['death_causes']==dead and out['terminal']==terminal and (bool(dead) or n==rview['horizon']),'terminal boundary')
    need(out['final_body']==[round(x,6) for x in prev] and out['actions']==dict(sorted(actions.items())) and out['drinks']==actions['boire'] and out['meals']==actions['manger'] and out['first_drink_step']==next((r['t'] for r in trace if r['action']=='boire'),None),'native summaries')
    need(a['schema']=='i3-cognitive-funding/v2' and a['status']=='SETTLED_FOR_DECLARED_WORK' and a['learning_updates']==updates and a['replays_executed']==replays and a['inactive_steps']==actions['physical_inactivity'] and a['shortfall_steps']==0 and a['pending_replays']==a['pending_energy']==a['pending_vigilance']==0 and all(same(a['totals'][c][k],totals[c][k]) for c in CHANNELS for k in FIELDS),'native accounting summary')
    native=digest({'previous':native,'terminal':terminal,'accounting':a});need(out['evidence_head']==native and out['trace_head']==physical,'native terminal heads')
    private=digest({'previous':private,'context_sha256':ctxsha,'native_terminal_head':native,'steps_lived':n,'terminal':terminal});need(side['head']==private,'private terminal head')
    semantic=verify_registered(receipts)
    external=ctx|{'world_sha256':m['world_sha256'],'origin_world':m['world']['spawn']}
    truth_report=score_truth_life(witness=out['private_origin_truth_witness'],external=external,settled_rows=side['rows'],trace=trace,native_terminal_head=native,terminal=terminal,steps_lived=n)
    water=water_audit(out,require_truth=True)
    need(truth_report['counts']['supported_missing_truth']==0 and truth_report['counts']['supported_labeled']==water['counts']['supported_measurements'],'water/current truth coverage')
    arrival_report=None
    if rview['policy']==ARRIVAL_POLICY:
        arrival_report=score_arrival_life(arrival_witness=out['private_origin_arrival_witness'],truth_witness=out['private_origin_truth_witness'],
            external=external|{'horizon':m['horizon']},settled_rows=side['rows'],trace=trace,world=m['world'],native_terminal_head=native,terminal=terminal,steps_lived=n)

    return {'origin_truth':truth_report,'arrival_diagnostic':arrival_report,'water_path':water,'status':'BOUND_INTERNAL_DEV_ORIGINAL_VERIFIED','arm_index':rview['arm_index'],'mode':policy['mode'],'manifest_id':out['manifest_id'],'raw_sha256':h(raw),'native_head':native,'private_head':private,'steps':n,'terminal':terminal,'contrast_events':contrasts,'receipt_semantics':semantic,'scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED','world_physics':'INDEPENDENT_WATER_CHANNEL_ONLY_NOT_FULL_WORLD_REPLAY','state_digests':'OBSERVER_HASHES_NOT_INDEPENDENT_STATE_REPLAY'}
