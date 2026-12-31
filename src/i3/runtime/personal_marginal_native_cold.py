"""Engine-free marginal private settlement readback.

Caller must independently authenticate actual source, manifest, native funded
trace and each native step hash. No native runtime imports, no world replay,
no assertion of causal policy effect. The separate truth witness may be
joined later by exact native occurrence, not by trajectory arrival.
"""
from .personal_temporal_memory_witness import digest,hx,state,initial,delta,work,need
from .personal_marginal_memory_witness import verify_step as validate_step
SCHEMA='i3-internal-dev-marginal-settlement/v1';SCOPE='INTERNAL_DEV_NO_SCIENTIFIC_VERDICT';PULSE_LAW='LOCAL_SETTLED_BODY_PULSE_ZERO_EXTRA_METABOLIC_BILL_DEV_V1'
FIELDS={'previous','context_sha256','pre_native_state_sha256','capture_sha256','before','after_decision','info_sha256','storage','query','route','t','physical_body','dead','after_settlement','native_step_head','post_native_state_sha256','head'}

def check_receipt(row,record):
    info=record['info'];receipt=info['dev_personal_marginal'];decision=record['funding_phases']['decision'];learning=record['funding_phases']['learning']
    need(digest(info)==row['info_sha256'] and receipt['scope']=='INTERNAL_DEV_PERSONAL_MARGINAL_DECISION' and receipt['mode']=='masked' and receipt['world_settlement']=='NOT_ESTABLISHED','marginal actual decision binding')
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
    return validate_step(row['before'],row['after_decision'],row['after_settlement'],storage,query)

def cold_verify(witness,context,trace,native_step_heads,native_terminal_head,terminal,steps_lived):
    need(type(context) is dict and set(context)=={'manifest_id','admission_receipt_sha256','pulse_law'} and hx(context['manifest_id']) and hx(context['admission_receipt_sha256']) and context['pulse_law']==PULSE_LAW,'external marginal context')
    need(type(witness) is dict and set(witness)=={'schema','scope','context','rows','head','scientific_verdict'} and witness['schema']==SCHEMA and witness['scope']==SCOPE and witness['context']==context and witness['scientific_verdict']=='NOT_ISSUED','marginal witness context differs')
    need(type(steps_lived) is int and steps_lived>=0 and terminal in ('dead','censored') and hx(native_terminal_head) and len(witness['rows'])==len(trace)==len(native_step_heads)==steps_lived and len(set(native_step_heads))==steps_lived,'terminal or native head roster')
    head=digest(context);before=initial();previous_state=None;counts={'stored':0,'measured':0,'supported':0}
    for t,(r,tr,native) in enumerate(zip(witness['rows'],trace,native_step_heads),1):
        need(type(r) is dict and set(r)==FIELDS and r['previous']==head and r['context_sha256']==digest(context) and type(r['t']) is int and r['t']==tr['t']==t and hx(native) and r['native_step_head']==native and hx(r['capture_sha256']) and hx(r['pre_native_state_sha256']) and hx(r['post_native_state_sha256']),'native marginal occurrence differs')
        need(r['before']==before and r['before']['pulse']==t-1 and r['after_settlement']['pulse']==t and (previous_state is None or r['pre_native_state_sha256']==previous_state),'pre/post marginal continuity')
        report=check_receipt(r,tr);counts={k:counts[k]+int(report[k]) for k in counts};head=digest({k:v for k,v in r.items() if k!='head'});need(head==r['head'],'marginal row seal differs');before=r['after_settlement'];previous_state=r['post_native_state_sha256']
    end=digest({'previous':head,'context_sha256':digest(context),'native_terminal_head':native_terminal_head,'steps_lived':steps_lived,'terminal':terminal});need(witness['head']==end,'marginal terminal seal differs')
    return {'status':'COMPLETE_MARGINAL_NATIVE_WITNESS_REDUCED','settled_ticks':steps_lived,**counts,'scope':'ACTUAL_RECORDED_EVIDENCE_NOT_INDEPENDENT_WORLD_REPLAY','scientific_verdict':'NOT_ISSUED'}
