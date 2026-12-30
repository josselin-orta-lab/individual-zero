"""Independent stdlib-only readback for the detached acquisition fixture."""
from math import isfinite
WORK=('cycles','simulated_steps','memory_items','replays')
APP={'cycles':1,'simulated_steps':0,'memory_items':2,'replays':0};ACQ={'cycles':2,'simulated_steps':0,'memory_items':4,'replays':0}

def need(ok,msg):
    if not ok:raise ValueError(msg)

def num(x):return type(x) in (float,int) and isfinite(x)
def unit(x):return num(x) and 0<=x<=1

def add(a,b):return {k:a[k]+b[k] for k in WORK}
def bill(l,w):
    need(set(w)==set(WORK) and all(type(x) is int and x>=0 for x in w.values()),'cumulative work')
    return (l['energy_per_cycle']*w['cycles']+l['energy_per_simulated_step']*w['simulated_steps']+l['energy_per_memory_item']*w['memory_items']+l['energy_per_replay']*w['replays'],l['vigilance_per_cycle']*w['cycles']+l['vigilance_per_simulated_step']*w['simulated_steps']+l['vigilance_per_replay']*w['replays'])
def projection(start,l,w):
    e,v=bill(l,w)
    if e>start[0] or v>start[4]:return None
    a=start[:];a[0]-=e;a[4]-=v;return a

def verify(r):
    need(r['schema']=='i3-optional-acquisition-detached-dev/v1' and r['mode'] in ('visible','masked') and r['classification']=='ALLOWANCE_CONTRACT_FIXTURE_NOT_WORLD_SETTLEMENT' and r['scientific_verdict']=='NOT_ISSUED' and r['policy_integration']=='NOT_IMPLEMENTED','scope')
    l=r['body_laws'];need(l['version']=='i3-body-laws-v2' and all(num(x) and x>=0 for k,x in l.items() if k!='version') and all(x>0 for w in (APP,ACQ) for x in bill(l,w)),'declared costs')
    offer=r['pre_result_offer'];prior=r['known_prior'];need(set(offer)=={'channel_declared','reachable'} and all(type(v) is bool for v in offer.values()) and set(prior)=={'probability','urgency'} and all(unit(v) for v in prior.values()),'pre-result inputs')
    events=r['events'];names=[e['event'] for e in events];need(events and names[0]=='DESCRIPTOR_VERIFIED' and names[-1]=='TERMINAL' and all(e['sequence']==i for i,e in enumerate(events,1)),'event chronology')
    need(events[0]['channel_declared']==offer['channel_declared'] and events[0]['reachable']==offer['reachable'] and events[-1]['status']==r['status'],'descriptor/terminal link')
    start=events[0]['ledger']['starting_body'];w=events[0]['ledger']['cumulative_work'];need(len(start)==5 and all(num(x) and 0<=x<=100 for x in start),'initial body')
    # The exact expected event paths, including stopped outcomes. No path allows a read before debit.
    a=['DESCRIPTOR_VERIFIED','APPRAISAL_REQUEST'];b=a+['APPRAISAL_PAID','APPRAISAL_RESULT'];c=b+['ACQUISITION_REQUEST'];d=c+['ACQUISITION_PAID','SOURCE_READ_ENTERED'];term=['TERMINAL']
    paths={'OUT_OF_SCOPE_NO_APPRAISAL':['DESCRIPTOR_VERIFIED']+term,'APPRAISAL_UNFUNDED':a+term,'ACQUISITION_UNFUNDED_AFTER_PAID_APPRAISAL':b+term,'AFFORDABLE_DECLINED_WITHOUT_READ':b+term,'STOP_BUDGET_DRIFT_NO_READ':c+term,'STOP_PAID_READ_FAILED_NO_RETRY':d+['SOURCE_READ_FAILED']+term,'STOP_PAID_READ_MUTATED_ALLOWANCE':d+['SOURCE_MUTATED_ALLOWANCE']+term,'STOP_PAID_READ_INVALID_NO_RETRY':d+['SOURCE_RESULT_INVALID']+term,'PAID_RESULT_VISIBLE':d+['SOURCE_READ_COMPLETE','DELIVERY']+term,'PAID_RESULT_MASKED':d+['SOURCE_READ_COMPLETE','DELIVERY']+term}
    status=r['status'];need(status in paths and names==paths[status],'invalid exact event path')
    need((status=='OUT_OF_SCOPE_NO_APPRAISAL')==(not (offer['channel_declared'] and offer['reachable'])),'out-of-scope classification')
    paid_app='APPRAISAL_PAID' in names;paid_read='ACQUISITION_PAID' in names;initial=w.copy();possible_app=projection(start,l,add(initial,APP)) is not None
    if status!='OUT_OF_SCOPE_NO_APPRAISAL':need(possible_app==paid_app,'appraisal affordability classification')
    mutated=False
    for e in events:
        event=e['event'];ledger=e['ledger'];need(ledger['starting_body']==start,'starting body changed')
        if event=='APPRAISAL_PAID':need(e['work']==APP,'appraisal bill');w=add(w,APP)
        if event=='ACQUISITION_PAID':need(e['work']==ACQ,'acquisition bill');w=add(w,ACQ)
        if event=='SOURCE_MUTATED_ALLOWANCE':mutated=True;need(ledger['cumulative_work']!=w or ledger['remaining_body']!=projection(start,l,w),'mutation status false')
        if not mutated:need(ledger['cumulative_work']==w and ledger['remaining_body']==projection(start,l,w),'ledger sequence/debit mismatch')
        if event=='APPRAISAL_REQUEST':need(e['work']==APP,'appraisal request differs')
        if event=='ACQUISITION_REQUEST':need(e['work']==ACQ,'acquisition request differs')
        if event=='APPRAISAL_RESULT':
            v=(1.-abs(2.*prior['probability']-1.))*prior['urgency'];pr=projection(start,l,add(w,ACQ));rem=ledger['remaining_body'];en,vi=bill(l,ACQ);cost=en/rem[0]+vi/rem[4] if rem[0]>0 and rem[4]>0 else None;want=cost is not None and v>cost
            need(e['expected_value']==v and e['relative_cost']==cost and e['wants_result'] is want and e['acquisition_affordable'] is (pr is not None) and e['projected_remaining']==pr,'appraisal formula/feasibility mismatch')
            need((status=='ACQUISITION_UNFUNDED_AFTER_PAID_APPRAISAL')==(pr is None),'purchase funding classification')
            if pr is not None:need((status=='AFFORDABLE_DECLINED_WITHOUT_READ')==(not want),'affordable decline classification')
    if status in ('PAID_RESULT_VISIBLE','PAID_RESULT_MASKED'):
        raw=r['raw_read_value'];mode=r['mode'];deliv=events[-2];need(unit(raw) and status==('PAID_RESULT_VISIBLE' if mode=='visible' else 'PAID_RESULT_MASKED') and deliv['mode']==mode and r['consumer_value']==deliv['consumer_value']==(raw if mode=='visible' else None),'consumer delivery differs')
    else:need(r['raw_read_value'] is None and r['consumer_value'] is None,'unavailable/masked raw result leaked')
    return {'status':status,'appraisal_paid':paid_app,'acquisition_paid':paid_read,'source_entered':'SOURCE_READ_ENTERED' in names,'allowance_not_world_debit':True,'native_execution':'NOT_RUN'}
