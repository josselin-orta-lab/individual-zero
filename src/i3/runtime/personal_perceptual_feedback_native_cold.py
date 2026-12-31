"""Engine-free feedback private settlement readback draft; no native admission.

Caller must independently authenticate actual source, manifest, native funded
trace and each native step hash. No native runtime imports, no world replay,
no assertion of causal policy effect. The separate truth witness may be
joined later by exact native occurrence, not by trajectory arrival.
"""
from math import isfinite
from collections import Counter
from i3.runtime.personal_temporal_memory_witness import digest,hx,state,initial,delta,work,need
from i3.runtime.personal_marginal_memory_witness import verify_step as validate_step
from i3.runtime.personal_feedback_memory_witness import initial as feedback_initial
from i3.runtime.personal_perceptual_feedback_memory_witness import verify_step as verify_feedback
SCHEMA='i3-internal-dev-perceptual-feedback-settlement/v1';SCOPE='INTERNAL_DEV_NO_SCIENTIFIC_VERDICT';PULSE_LAW='LOCAL_SETTLED_BODY_PULSE_ZERO_EXTRA_METABOLIC_BILL_DEV_V1'
FIELDS={'previous','context_sha256','pre_native_state_sha256','capture_sha256','before','after_decision','info_sha256','storage','query','route','t','physical_body','dead','after_settlement','native_step_head','post_native_state_sha256','head','feedback_before','feedback_after_decision','feedback_after_settlement','pre_world_pos','relative_position','post_world_pos'}

def verify_debit(receipt,decision):
    laws=receipt['laws'];need(type(laws) is dict and laws.get('version')=='i3-body-laws-v2','body law identity')
    ks=('energy_per_cycle','energy_per_simulated_step','energy_per_memory_item','energy_per_replay','vigilance_per_cycle','vigilance_per_simulated_step','vigilance_per_replay')
    rates=[laws[k] for k in ks];need(all(type(x) in (float,int) and isfinite(x) and x>=0 for x in rates),'body law costs')
    c,sim,m,replay=work(decision['work'])
    e=rates[0]*c+rates[1]*sim+rates[2]*m+rates[3]*replay
    v=rates[4]*c+rates[5]*sim+rates[6]*replay
    body=decision['body_before'];need(type(body) is list and len(body)==5 and all(type(x) in (float,int) and isfinite(x) and 0<=x<=100 for x in body) and e<=body[0] and v<=body[4],'declared work not fundable from pre-body')
    want=list(body);want[0]-=e;want[4]-=v
    need(decision['body_after_debit']==want,'decision debit does not match declared work')

def check_receipt(row,record,relative_position):
    info=record['info'];receipt=info['dev_personal_perceptual_feedback'];decision=record['funding_phases']['decision'];learning=record['funding_phases']['learning']
    need(digest(info)==row['info_sha256'] and receipt['scope']=='INTERNAL_DEV_PERSONAL_PERCEPTUAL_FEEDBACK_DECISION' and receipt['mode']=='masked' and receipt['world_settlement']=='NOT_ESTABLISHED','marginal actual decision binding')
    verify_debit(receipt,decision)
    need(receipt['storage']==row['storage'] and receipt['query']==row['query'] and receipt['total_work']==decision['work'] and receipt['body']==decision['body_before'],'marginal settled work receipt differs')
    need(row['physical_body']==learning['body_before'] and row['dead']==record['dead'],'physical motor settlement differs from learning pre-body')
    storage=row['storage'];query=row['query'];bill=work(decision['work'])
    if receipt['refresh']=='UNFUNDED':
        need(storage['status']=='NO_PROCESSING_BUDGET' and bill==(0,0,0,0) and info['funding']=='NO_PROCESSING_BUDGET' and record['action'] is None,'unfunded processing claimed cognition')
    else:
        need(receipt['refresh']=='PAID' and storage['status']!='NO_PROCESSING_BUDGET' and storage['work_before']==receipt['base_declared'],'paid base/refresh mismatch')
    need(all(x<=y for x,y in zip(work(query['work_after']),bill)),'query bill not contained in actual decision work')
    route=row['route']
    if query['status']=='NOT_OFFERED':need(route is None and 'branch_mix' not in receipt,'unoffered target route or mix')
    else:
        need(receipt['target']=='BRANCH_MIX_WITH_OPTIONAL_DISPOSITION' and type(route) is dict and set(route)=={'target','travel_moves','travel_sha256','baseline_p'} and route['target']=='goto-boire:0,0','funded marginal route missing')
        moves=route['travel_moves'];p=route['baseline_p'];need(type(moves) is int and 1<=moves<=4096 and route['travel_sha256']==digest([['se_deplacer']]*moves) and p==query['baseline_p']==query['used_p'],'route primitive differs')
        if query['status']=='MEASURED':need(query['raw_receipt']['planned_moves']==moves,'query route offset differs')
        mix=receipt['branch_mix'];h=mix['simulation_horizon'];need(type(h) is int and h>0 and info['horizon']==h,'simulation horizon differs');chunks=(moves+h-1)//h
        need(type(mix['success_steps']) is int and type(mix['failure_steps']) is int and chunks==mix['travel_chunks'] and mix['success_steps']>chunks and mix['failure_steps']>=chunks,'funded target branches truncated')
        expected=p*mix['success_return']+(1.-p)*mix['failure_return'];scores=[x for x in info['observer']['score_witness'] if x['option']==route['target']]
        need(len(scores)==1 and mix['baseline_p']==p and mix['content_applied'] is False and expected==mix['baseline_mixed_return']==mix['consumed_mixed_return']==scores[0]['base_return'],'native score differs from masked mix')
    need(receipt['feedback']['before']==row['feedback_before'] and receipt['feedback']['after_decision']==row['feedback_after_decision']==row['feedback_after_settlement'],'feedback trace and physical persistence')
    need(type(row['t']) is int and row['t']==record['t'],'feedback occurrence')
    f=verify_feedback(receipt['feedback'],storage,query,receipt['refresh'],receipt['total_work'],row['t'],relative_position)
    m=validate_step(row['before'],row['after_decision'],row['after_settlement'],storage,query)
    return m|{'feedback_registered':f['stored'],'feedback_settled':f['settled']}

def cold_verify(witness,context,trace,native_step_heads,native_terminal_head,terminal,steps_lived):
    need(type(context) is dict and set(context)=={'manifest_id','admission_receipt_sha256','pulse_law','origin_world'} and hx(context['manifest_id']) and hx(context['admission_receipt_sha256']) and context['pulse_law']==PULSE_LAW and type(context['origin_world']) is list and len(context['origin_world'])==2 and all(type(v) is int for v in context['origin_world']),'external perceptual context')
    need(type(witness) is dict and set(witness)=={'schema','scope','context','rows','head','scientific_verdict'} and witness['schema']==SCHEMA and witness['scope']==SCOPE and witness['context']==context and witness['scientific_verdict']=='NOT_ISSUED','marginal witness context differs')
    need(type(steps_lived) is int and steps_lived>=0 and terminal in ('dead','censored') and hx(native_terminal_head) and len(witness['rows'])==len(trace)==len(native_step_heads)==steps_lived and len(set(native_step_heads))==steps_lived,'terminal or native head roster')
    pos=context['origin_world'];head=digest(context);before=initial();private=feedback_initial();previous_state=None;counts={'stored':0,'measured':0,'supported':0,'feedback_registered':0,'feedback_settled':0};proc=Counter();reg=Counter();missing=expired=distinct_capture=0
    for t,(r,tr,native) in enumerate(zip(witness['rows'],trace,native_step_heads),1):
        need(type(r) is dict and set(r)==FIELDS and r['previous']==head and r['context_sha256']==digest(context) and type(r['t']) is int and r['t']==tr['t']==t and hx(native) and r['native_step_head']==native and hx(r['capture_sha256']) and hx(r['pre_native_state_sha256']) and hx(r['post_native_state_sha256']),'native marginal occurrence differs')
        need(r['before']==before and r['feedback_before']==private and r['before']['pulse']==t-1 and r['after_settlement']['pulse']==t and (previous_state is None or r['pre_native_state_sha256']==previous_state),'pre/post marginal continuity')
        need(type(tr['pos']) is list and len(tr['pos'])==2 and all(type(v) is int for v in tr['pos']) and type(r['pre_world_pos']) is list and all(type(v) is int for v in r['pre_world_pos']) and type(r['post_world_pos']) is list and all(type(v) is int for v in r['post_world_pos']) and r['pre_world_pos']==pos and r['post_world_pos']==tr['pos'],'native occurrence pre/post position')
        relative=[p-o for p,o in zip(pos,context['origin_world'],strict=True)];need(type(r['relative_position']) is list and all(type(v) is int for v in r['relative_position']) and r['relative_position']==relative,'local geometry bound to actual pre-action position')
        report=check_receipt(r,tr,relative);pos=tr['pos'];counts={k:counts[k]+int(report[k]) for k in counts}
        f=tr['info']['dev_personal_perceptual_feedback']['feedback'];pf=f['process'];rg=f['register'];proc['NOT_RUN' if pf is None else pf['status']]+=1;reg['NOT_RUN' if rg is None else rg['status']]+=1
        if pf is not None and pf['status']=='DEBT_PROCESSED_MASKED':
            missing+=pf['missing'];expired+=pf['expired'];distinct_capture+=int(bool(pf['settled']))
        head=digest({k:v for k,v in r.items() if k!='head'});need(head==r['head'],'marginal row seal differs');before=r['after_settlement'];private=r['feedback_after_settlement'];previous_state=r['post_native_state_sha256']
    end=digest({'previous':head,'context_sha256':digest(context),'native_terminal_head':native_terminal_head,'steps_lived':steps_lived,'terminal':terminal});need(witness['head']==end,'marginal terminal seal differs')
    pending=private['pending_count'];need(counts['feedback_registered']==counts['feedback_settled']+missing+expired+pending,'feedback debt conservation');need(distinct_capture<=counts['feedback_settled'],'capture count exceeds settled forecasts')
    return {'status':'COMPLETE_PERCEPTUAL_FEEDBACK_NATIVE_WITNESS_REDUCED','settled_ticks':steps_lived,**counts,'feedback_missing_at_due':missing,'feedback_expired_without_witness':expired,'feedback_terminal_pending':pending,'feedback_distinct_paid_target_captures':distinct_capture,'feedback_process_statuses':dict(sorted(proc.items())),'feedback_register_statuses':dict(sorted(reg.items())),'scope':'ACTUAL_RECORDED_EVIDENCE_NOT_INDEPENDENT_WORLD_REPLAY','scientific_verdict':'NOT_ISSUED'}
