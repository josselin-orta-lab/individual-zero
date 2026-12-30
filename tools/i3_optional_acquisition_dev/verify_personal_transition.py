"""Independent stdlib terminal cold check for bounded observed-transition fixture."""
from tools.i3_optional_acquisition_dev.verify_gate import need,num,unit,add,bill,projection,WORK
ZERO={k:0 for k in WORK};STORE=ZERO|{'cycles':1,'memory_items':4};APP=ZERO|{'cycles':1};SCAN=ZERO|{'cycles':1,'memory_items':26};CAP=8;MIN=2

def ledger(l,s):
    need(type(s) is dict and set(s)=={'starting_body','remaining_body','cumulative_work'},'ledger keys');start=s['starting_body'];w=s['cumulative_work'];need(len(start)==5 and all(num(x) and 0<=x<=100 for x in start),'initial body');out=projection(start,l,w);need(out is not None and out==s['remaining_body'],'declared allowance differs');return start,w

def verify(r):
    need(set(r)=={'schema','status','events','capacity','minimum_support','world_settlement','native_life','scientific_verdict'} and r['schema']=='i3-personal-observed-transition-fixture/v1' and r['capacity']==CAP and r['minimum_support']==MIN and r['world_settlement']=='NOT_ESTABLISHED' and r['native_life']=='NOT_RUN' and r['scientific_verdict']=='NOT_ISSUED','scope');need(r['status']=='CLOSED','faulted fixture is not accepted');slots=[(0,False,False)]*CAP;cursor=0;stores=reads=0;supports=[]
    for i,e in enumerate(r['events'],1):
        need(e['sequence']==i,'event sequence');l=e['laws'];need(l['version']=='i3-body-laws-v2' and all(num(x) and x>=0 for k,x in l.items() if k!='version'),'body laws');start,w=ledger(l,e['before']);ending,after=ledger(l,e['after']);need(start==ending and type(e['source_entered']) is bool,'allowance identity');desc=e['descriptor'];status=e['status']
        if e['kind']=='record':
            need(set(desc)=={'direct_paid_visible','previous_paid_stamp'} and all(type(v) is bool for v in desc.values()),'record eligibility');v=e['transition'];in_scope=desc['direct_paid_visible'] and desc['previous_paid_stamp'];total=add(w,STORE)
            if not in_scope:expected='STORE_OUT_OF_SCOPE';actual=w
            elif projection(start,l,total) is None:expected='STORE_UNFUNDED';actual=w
            else:expected='STORED';actual=total
            need(status==expected and after==actual,'store funding differs')
            if expected=='STORED':
                need(e['source_entered'] and type(v) is dict and set(v)=={'paid_epoch_gap','previous_retained_bit','current_retained_bit'} and type(v['paid_epoch_gap']) is int and v['paid_epoch_gap']>0 and type(v['previous_retained_bit']) is bool and type(v['current_retained_bit']) is bool,'stored transition differs');slots[cursor]=(v['paid_epoch_gap'],v['previous_retained_bit'],v['current_retained_bit']);cursor=(cursor+1)%CAP;stores+=1
            else:need(not e['source_entered'] and v is None,'unpaid transition leaked')
            continue
        need(e['kind']=='estimate','unknown event');need(set(desc)=={'eligible','prior','mode'} and type(desc['eligible']) is bool and desc['mode'] in ('visible','masked') and set(desc['prior'])=={'probability','urgency'} and all(unit(v) for v in desc['prior'].values()),'estimate descriptor');app=add(w,APP);purchase=add(app,SCAN);raw=e['raw'];delivered=e['consumer_value']
        if not desc['eligible']:expected='ESTIMATE_OUT_OF_SCOPE';actual=w
        elif projection(start,l,app) is None:expected='EVALUATION_UNFUNDED';actual=w
        elif projection(start,l,purchase) is None:expected='MEASUREMENT_UNAFFORDABLE';actual=app
        else:
            rem=projection(start,l,app);en,vi=bill(l,SCAN);need(en>0 and bill(l,APP)[0]>0,'positive helper energy price');cost=en/rem[0]+vi/rem[4] if rem[0]>0 and rem[4]>0 else None;p=desc['prior'];want=cost is not None and (1.-abs(2.*p['probability']-1.))*p['urgency']>cost;expected='MEASURED' if want else 'DECLINED_WHILE_AFFORDABLE';actual=purchase if want else app
        need(status==expected and after==actual,'estimate funding/request differs')
        if expected=='MEASURED':
            need(e['source_entered'] and type(raw) is dict,'missing paid estimate');q=raw['query'];need(set(q)=={'paid_epoch_gap','previous_retained_bit'} and type(q['paid_epoch_gap']) is int and q['paid_epoch_gap']>0 and type(q['previous_retained_bit']) is bool,'invalid query');matches=[c for g,b,c in slots if (g,b)==(q['paid_epoch_gap'],q['previous_retained_bit'])];s=len(matches);wet=sum(matches);want={'target':'PERSONALLY_RETAINED_NEXT_OBSERVATION_AT_EXACT_PAID_GAP','query':q,'support_count':s,'wet_count':wet,'probability':wet/s if s>=MIN else None,'support_status':'SUPPORTED_EMPIRICAL_FRACTION' if s>=MIN else 'INSUFFICIENT_PERSONAL_MATCHES','slots_inspected':CAP};need(raw==want and delivered==(want if desc['mode']=='visible' else None),'age support/fraction or delivery differs');reads+=1;supports.append(s)
        else:need(not e['source_entered'] and raw is None and delivered is None,'unpaid read leaked')
    return {'status':'VERIFIED_DETACHED_OBSERVED_TRANSITION_FIXTURE','recorded_transitions':stores,'paid_queries':reads,'support_counts':supports,'world_settlement':'NOT_ESTABLISHED','native_life':'NOT_RUN','scientific_verdict':'NOT_ISSUED'}
