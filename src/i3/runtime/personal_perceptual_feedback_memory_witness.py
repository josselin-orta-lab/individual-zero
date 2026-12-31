"""Supplied-event verifier for a new nominal perceptual-opportunity debt.
Independent from Mind, perception implementation, World and new memory.
The caller supplies actual pre-action local relative position, not a future
position or a target-derived substitute; full native binding is separate.
"""
from copy import deepcopy
from i3.runtime.personal_feedback_memory_witness import (CAP,ZERO,WRITE,plus,state,process_phase,query_debt,work,delta,need)
SCOPE='NOMINAL_EARLIEST_NEIGHBOR_ACCESS_IF_FUNDED_SHORTEST_ROUTE_FOLLOWED_NOT_ACTUAL_ARRIVAL'
APPRAISE=(2,0,10,0)
MODE='PERCEPTUAL_MASKED_NO_SCORE_APPLICATION'

def receipt(r,fields):
    need(type(r) is dict and set(r)=={'status','work_before','work_after','scope'}|set(fields) and r['scope']==SCOPE,'perceptual receipt shape/scope')
    return delta(r['work_before'],r['work_after'])
def register_phase(x,tick,q,r,relative_position):
    a=deepcopy(state(x));need(type(tick) is int and tick>=1,'settled local tick')
    need(type(relative_position) is list and len(relative_position)==2 and all(type(v) is int for v in relative_position),'independent relative position')
    need(r['work_before']==q['work_after'],'perceptual registration not directly after query')
    status=r['status']
    if q['status']!='MEASURED':
        need(status=='NO_MEASURED_QUERY' and receipt(r,())==ZERO,'unmeasured debt');return a
    if status=='PERCEPTUAL_APPRAISAL_UNFUNDED':
        need(receipt(r,())==ZERO,'unfunded perceptual appraisal');return a
    if status=='PENDING_FULL_APPRAISAL_PAID':
        need(receipt(r,())==APPRAISE and a['pending_count']==CAP,'pending capacity');return a
    need(a['pending_count']<CAP,'full state')
    d=query_debt(q,tick)
    if d is None:
        need(status=='INSUFFICIENT_SUPPORT_APPRAISAL_PAID' and receipt(r,('tick',))==APPRAISE and r['tick']==tick,'insufficient query support');return a
    arrival=d[1];moves=arrival-tick;dist=sum(abs(v) for v in relative_position)
    context=('tick','arrival_target','planned_moves','relative_position','manhattan_distance')
    need(r['tick']==tick and r['arrival_target']==arrival and r['planned_moves']==moves and type(r['relative_position']) is list and all(type(v) is int for v in r['relative_position']) and r['relative_position']==relative_position and type(r['manhattan_distance']) is int and r['manhattan_distance']==dist,'exact issue geometry or funded route')
    if moves!=dist or dist<2:
        need(status=='NOT_UNSEEN_SHORTEST_ROUTE_APPRAISAL_PAID' and receipt(r,context)==APPRAISE,'nonshortest or already visible route');return a
    target=arrival-1;fields=context+('perceptual_target',);need(type(r['perceptual_target']) is int and r['perceptual_target']==target and target>tick,'nominal target identity')
    if target-tick>CAP:
        need(status=='PERCEPTUAL_OFFSET_OUTSIDE_BUCKET_BOUND_APPRAISAL_PAID' and receipt(r,fields)==APPRAISE,'offset bound');return a
    j=target%CAP;b=a['buckets'][j]
    if b is not None and b[0]!=target:
        need(status=='OCCUPIED_OTHER_DEADLINE_APPRAISAL_PAID' and receipt(r,fields)==APPRAISE,'different deadline collision');return a
    if status=='WRITE_UNFUNDED_APPRAISAL_PAID':
        need(receipt(r,fields)==APPRAISE,'unfunded write changed work');return a
    debt=[tick,target,d[2],d[3]]
    need(status=='PERCEPTUAL_DEBT_STORED_MASKED' and receipt(r,fields+('debt',))==plus(APPRAISE,WRITE) and r['debt']==debt,'paid perceptual debt')
    if b is None:a['buckets'][j]=[target,[debt]]
    else:b[1].append(debt)
    a['pending_count']+=1
    return state(a)
def verify_step(feedback,storage,query,refresh,total_work,tick,relative_position):
    need(type(feedback) is dict and set(feedback)=={'before','after_decision','process','register','mode','content_applied'} and feedback['mode']==MODE and feedback['content_applied'] is False,'perceptual mask')
    a=state(feedback['before']);p,r=feedback['process'],feedback['register'];after=state(feedback['after_decision'])
    if refresh=='UNFUNDED':
        need(p is None and r is None and a==after and work(total_work)==ZERO and storage['status']=='NO_PROCESSING_BUDGET' and query['status']=='NOT_OFFERED','unfunded feedback altered state')
        return {'status':'SUPPLIED_PERCEPTUAL_FEEDBACK_STEP_VERIFIED','stored':0,'settled':0,'scope':'FIXTURE_ONLY'}
    need(refresh=='PAID' and p is not None,'paid refresh disposition')
    v=process_phase(a,tick,storage,p)
    need(all(x<=y for x,y in zip(work(p['work_after']),work(query['work_before']))),'query predates feedback process')
    if r is None:need(query['status']=='NOT_OFFERED','query lacks registration disposition')
    else:v=register_phase(v,tick,query,r,relative_position)
    last=r['work_after'] if r is not None else query['work_after']
    need(v==after and all(x<=y for x,y in zip(work(last),work(total_work))),'perceptual feedback state or work')
    return {'status':'SUPPLIED_PERCEPTUAL_FEEDBACK_STEP_VERIFIED','stored':int(r is not None and r['status']=='PERCEPTUAL_DEBT_STORED_MASKED'),'settled':len(p.get('settled',[])),'scope':'FIXTURE_ONLY'}
