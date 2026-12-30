"""Independent stdlib readback of synthetic unregistered Mind decision receipts.

Checks declared work, private chronological storage/scan, actual target score
and optional direct World accounting. Not a signed runtime witness or life.
"""
from tools.i3_optional_acquisition_dev.verify_gate import need,num,unit,add,bill,projection,WORK
ZERO={k:0 for k in WORK};STORE=ZERO|{'cycles':1,'memory_items':4};APP=ZERO|{'cycles':1};SCAN=ZERO|{'cycles':1,'memory_items':26};CAP=8;MIN=2;TARGET='goto-boire:0,0'
def work(w):need(type(w) is dict and set(w)==set(WORK) and all(type(v) is int and v>=0 for v in w.values()),'invalid decision work');return w

def _verify(rows,scope):
    slots=[(0,False,False)]*CAP;cursor=0;epoch=0;stamp=None;mode=None;reads=applied=changed=settled=stores=0
    for row in rows:
        need(set(row)=={'action','param','work','info','world_accounting'},'fixture decision row');info=row['info'];r=info['dev_personal_transition'];need(r['scope']==scope and r['world_settlement']=='NOT_ESTABLISHED' and r['mode'] in ('visible','masked'),'scope differs');mode=r['mode'] if mode is None else mode;need(mode==r['mode'],'mode drift')
        l=r['laws'];need(l['version']=='i3-body-laws-v2' and all(num(x) and x>=0 for k,x in l.items() if k!='version'),'invalid body laws');body=r['body'];need(len(body)==5 and all(num(x) and 0<=x<=100 for x in body),'invalid body');base=work(r['base_declared']);total=work(row['work']);need(base['cycles']==3 and base['simulated_steps']==base['replays']==0 and base['memory_items']>2 and r['total_work']==total and projection(body,l,total) is not None,'base/actual allowance differs');paid=projection(body,l,base) is not None
        if not paid:need(r['refresh']=='UNFUNDED' and total==ZERO and info['funding']=='NO_PROCESSING_BUDGET' and row['action'] is None and 'memory' not in r and 'optional' not in r,'unfunded processing invented evidence')
        else:
            need(r['refresh']=='PAID','paid refresh missing');m=r['memory'];epoch+=1;need(m['paid_epoch']==epoch and type(m['origin_visible']) is bool and type(m['origin_known']) is bool and m['storage_before']==base,'private epoch/storage identity differs');before=base;current=m['current_retained_bit'];stored=None
            if m['origin_visible']:
                need(m['origin_known'] and type(current) is bool,'personal bit differs');old=stamp;stamp=(epoch,current)
                if old is None:status='NO_PRIOR_PAID_STAMP';after=before
                elif projection(body,l,add(before,STORE)) is None:status='STORE_UNFUNDED';after=before
                else:
                    status='STORED';after=add(before,STORE);stored=(epoch-old[0],old[1],current);slots[cursor]=stored;cursor=(cursor+1)%CAP;stores+=1
            else:need(current is None and m['origin_known']==(stamp is not None),'nonvisible introduced a bit');status='NOT_DIRECTLY_VISIBLE';after=before
            need(m['storage_status']==status and m['storage_after']==after and m['stored_transition']==(list(stored) if stored is not None else None) and all(total[k]>=after[k] for k in WORK),'storage receipt differs')
            observer=info['observer'];target=[s for s in observer['score_witness'] if s['option']==TARGET];need(len(target)<=1,'duplicate target score');kind=r['target']
            if kind=='BRANCH_MIX_WITH_OPTIONAL_DISPOSITION':
                need(len(target)==1 and not m['origin_visible'] and stamp is not None,'optional use lacks existing target/known nonvisible origin');q=r['optional'];start=work(q['work_before']);end=work(q['work_after']);need(all(start[k]>=after[k] and total[k]>=end[k] for k in WORK),'optional work outside decision bill');pr=q['baseline_p'];urgency=q['personal_urgency'];need(unit(pr) and 0<pr<=1 and unit(urgency),'appraisal context differs');app=add(start,APP);purchase=add(app,SCAN)
                if projection(body,l,app) is None:status='EVALUATION_UNFUNDED';actual=start
                elif projection(body,l,purchase) is None:status='MEASUREMENT_UNAFFORDABLE';actual=app
                else:
                    rem=projection(body,l,app);en,vi=bill(l,SCAN);need(en>0 and bill(l,APP)[0]>0,'positive helper price');cost=en/rem[0]+vi/rem[4] if rem[0]>0 and rem[4]>0 else None;want=cost is not None and (1.-abs(2.*pr-1.))*urgency>cost;status='MEASURED' if want else 'DECLINED_WHILE_AFFORDABLE';actual=purchase if want else app
                need(q['status']==status and end==actual and q['source_entered']==(status=='MEASURED'),'optional purchase/entry differs');raw=None
                if status=='MEASURED':
                    gap=epoch-stamp[0];need(gap>0,'nonvisible gap');matching=[c for g,b,c in slots if (g,b)==(gap,stamp[1])];support=len(matching);wet=sum(matching);raw={'paid_epoch_gap':gap,'previous_bit':stamp[1],'support':support,'wet':wet,'probability':wet/support if support>=MIN else None,'slots_inspected':CAP};reads+=1
                need(q['raw_paid_estimate']==raw,'paid empirical support differs');delivered=raw['probability'] if raw is not None and mode=='visible' else None;used=pr if delivered is None else delivered;need(q['delivered_p']==delivered and q['used_p']==used and q['content_applied']==(delivered is not None),'masked/content consumer differs');a,b=q['success_return'],q['failure_return'];need(num(a) and num(b),'branch result invalid');baseline=pr*a+(1.-pr)*b;mix=used*a+(1.-used)*b;need(q['baseline_mixed_return']==baseline and q['consumed_mixed_return']==mix and target[0]['base_return']==mix,'actual native target mix differs');applied+=int(delivered is not None);changed+=int(mix!=baseline)
            else:
                need('optional' not in r and kind in ('TARGET_NOT_OFFERED','TARGET_OFFERED_NOT_SCORED','NOT_NONVISIBLE_KNOWN_ORIGIN','RESOURCE_SIMULATION_UNREACHED'),'unexpected target/receipt');need(bool(target)==(kind in ('NOT_NONVISIBLE_KNOWN_ORIGIN','RESOURCE_SIMULATION_UNREACHED')),'target scored status differs')
        acct=row['world_accounting']
        if acct is not None:
            need(set(acct)=={'energy','vigilance'},'accounting channels')
            for k,price in zip(('energy','vigilance'),bill(l,total)):need(acct[k]=={'requested':price,'paid':price,'unpaid':0.},'actual synthetic World debit differs')
            settled+=1
    return {'status':'VERIFIED_SYNTHETIC_UNREGISTERED_DECISION_RECEIPTS' if scope=='UNREGISTERED_DEV_DECISION_FIXTURE_ONLY' else 'VERIFIED_REGISTERED_DEV_RECEIPT_SEMANTICS_ONLY','mode':mode,'paid_refreshes':epoch,'stored_transitions':stores,'actual_paid_reads':reads,'content_applied_scores':applied,'changed_branch_mix_scores':changed,'direct_world_settlements':settled,'native_life':'NOT_RUN' if scope=='UNREGISTERED_DEV_DECISION_FIXTURE_ONLY' else 'BOUND_ORIGINAL_REQUIRES_SEPARATE_CUSTODY_VERIFICATION','scientific_verdict':'NOT_ISSUED'}

def verify(rows):
    return _verify(rows,'UNREGISTERED_DEV_DECISION_FIXTURE_ONLY')

def verify_registered(rows):
    # Explicit registered DEV receipt schema; not interchangeable with fixtures.
    return _verify(rows,'INTERNAL_DEV_PERSONAL_TRANSITION_DECISION')
