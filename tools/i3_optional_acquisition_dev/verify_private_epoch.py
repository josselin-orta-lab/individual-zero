"""Independent stdlib-only cold reducer of terminal private-epoch fixtures."""
from tools.i3_optional_acquisition_dev.verify_gate import need,num,unit,add,bill,projection,WORK
ZERO={k:0 for k in WORK};REFRESH=ZERO|{'memory_items':2};APP=ZERO|{'cycles':1};READ=ZERO|{'cycles':1,'memory_items':2}

def ledger(l,s):
    need(type(s) is dict and set(s)=={'starting_body','remaining_body','cumulative_work'},'ledger keys');start=s['starting_body'];w=s['cumulative_work'];need(len(start)==5 and all(num(x) and 0<=x<=100 for x in start),'initial body');out=projection(start,l,w);need(out is not None and out==s['remaining_body'],'declared allowance differs');return start,w

def verify(r):
    need(set(r)=={'scope','status','events','world_settlement','native_life','scientific_verdict'} and r['scope']=='DETACHED_ALLOWANCE_AND_PRIVATE_PAID_EPOCH_FIXTURE_ONLY' and r['world_settlement']=='NOT_ESTABLISHED' and r['native_life']=='NOT_RUN' and r['scientific_verdict']=='NOT_ISSUED','scope differs');need(r['status']=='CLOSED','faulted fixture is not successful evidence')
    epoch=0;stamp=None;active=None;reads=0;unfunded=0;paid_refreshes=0;ages=[];events=r['events'];need(type(events) is list,'event roster')
    for i,e in enumerate(events,1):
        need(e['sequence']==i,'event sequence');l=e['laws'];need(l['version']=='i3-body-laws-v2' and all(num(x) and x>=0 for k,x in l.items() if k!='version'),'laws');start,w=ledger(l,e['before']);ending,after=ledger(l,e['after']);need(start==ending and type(e['source_entered']) is bool,'settlement identity')
        if e['kind']=='refresh':
            active=None;base=e['base_work'];need(w==ZERO and set(base)==set(WORK) and all(type(v) is int and v>=0 for v in base.values()) and base['cycles']==3 and base['memory_items']>0 and base['simulated_steps']==base['replays']==0,'base work or fresh allowance differs');total=add(base,REFRESH);can=projection(start,l,total) is not None;obs=e['observation']
            if not can:need(e['status']=='REFRESH_UNFUNDED' and after==ZERO and not e['source_entered'] and obs is None,'unfunded refresh differs');unfunded+=1;continue
            need(e['status']=='REFRESH_PAID' and after==total and e['source_entered'] and type(obs) is dict and set(obs)=={'visible','known','bit'} and type(obs['visible']) is bool and type(obs['known']) is bool,'paid refresh differs')
            if obs['visible']:need(obs['known'] and type(obs['bit']) is bool,'visible provenance');epoch+=1;stamp=(epoch,obs['bit'])
            else:need(obs['bit'] is None and obs['known']==(stamp is not None),'nonvisible cannot introduce bit');epoch+=1
            active=(obs,start,after,l);paid_refreshes+=1;continue
        need(e['kind']=='age' and active is not None,'foreign/stale age event');obs,prior_start,minimum,old_laws=active;active=None;need(start==prior_start and l==old_laws and all(w[k]>=minimum[k] for k in WORK),'age is not linked to paid refresh')
        desc=e['descriptor'];need(set(desc)=={'visible','known','reachable','prior','mode'} and desc['visible']==obs['visible'] and desc['known']==obs['known'] and type(desc['reachable']) is bool and desc['mode'] in ('visible','masked') and set(desc['prior'])=={'probability','urgency'} and all(unit(v) for v in desc['prior'].values()),'age descriptor differs');raw=e['raw_paid_age'];value=e['consumer_value'];status=e['status'];p=desc['prior'];out_of_scope=desc['visible'] or not desc['known'] or not desc['reachable'];app=add(w,APP);purchase=add(app,READ)
        if out_of_scope:expected='AGE_OUT_OF_SCOPE';cost_work=w
        elif projection(start,l,app) is None:expected='EVALUATION_UNFUNDED';cost_work=w
        elif projection(start,l,purchase) is None:expected='MEASUREMENT_UNAFFORDABLE';cost_work=app
        else:
            rem=projection(start,l,app);en,vi=bill(l,READ);need(en>0 and bill(l,APP)[0]>0,'positive helper energy price');cost=en/rem[0]+vi/rem[4] if rem[0]>0 and rem[4]>0 else None;want=cost is not None and (1.-abs(2.*p['probability']-1.))*p['urgency']>cost
            expected='MEASURED' if want else 'DECLINED_WHILE_AFFORDABLE';cost_work=purchase if want else app
        need(status==expected and after==cost_work,'age funding/request disposition differs')
        if status=='MEASURED':
            need(stamp is not None and epoch>stamp[0] and e['source_entered'],'paid age lacks personal stamp');age={'paid_perception_epochs':epoch-stamp[0],'last_retained_bit':stamp[1]};need(raw==age and value==(age if desc['mode']=='visible' else None),'age or masked consumer differs');reads+=1;ages.append(age['paid_perception_epochs'])
        else:need(not e['source_entered'] and raw is None and value is None,'unpaid age leaked')
    return {'status':'VERIFIED_DETACHED_PRIVATE_EPOCH_FIXTURE','paid_refreshes':paid_refreshes,'unfunded_refreshes':unfunded,'paid_age_reads':reads,'observed_paid_epoch_ages':ages,'motor_tick_age':'NOT_AVAILABLE','world_settlement':'NOT_ESTABLISHED','native_life':'NOT_RUN','scientific_verdict':'NOT_ISSUED'}
