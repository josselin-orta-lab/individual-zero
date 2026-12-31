"""Private paid feedback readout only; no external label input.
A settled forecast and a distinct acquired target stamp are different units.
Caller must already have independently verified the native occurrence chain.
"""
from collections import Counter
from fractions import Fraction
from tools.i3_history_nonperiodic_support_dev.phase_contract import need

def summarize(trace,settled,semantic):
    need(len(trace)==len(settled)==semantic['settled_ticks'],'occurrence roster')
    debts={};rows=[];counts=Counter();captures=set()
    for t,(r,s) in enumerate(zip(trace,settled),1):
        need(r['t']==s['t']==t,'occurrence identity')
        f=r['info']['dev_personal_feedback']['feedback'];q=r['info']['dev_personal_feedback']['query'];p=f['process'];rg=f['register']
        # Process due before a new issue. The independent chain already
        # validates snapshots, paid work, exact score and private receipt.
        if p is not None and p['status']=='DEBT_PROCESSED_MASKED':
            b=s['feedback_before']['buckets'][t%8];need(b is not None and b[0]==p['deadline'] and len(b[1])==p['count'],'process bucket roster')
            scores={v[0]:v for v in p['settled']};need(len(scores)==len(p['settled']),'duplicate settled debt')
            for d in b[1]:
                i,target,pn,pd=d;need(i in debts and debts[i]['debt']==d and debts[i]['disposition']=='PENDING','registered debt identity')
                z=debts[i];z['disposition_tick']=t
                if i in scores:
                    v=scores[i];need(v[:4]==d and t==target and type(v[4]) is bool,'paid target identity')
                    loss=Fraction(v[5],v[6]);need(loss==(Fraction(pn,pd)-int(v[4]))**2,'paid personal score')
                    z.update(disposition='SETTLED_PERSONAL_PAID_CAPTURE',paid_bit=v[4],squared_error=str(loss))
                    captures.add(t)
                elif target<t:z['disposition']='EXPIRED_WITHOUT_PERSONAL_WITNESS'
                else:need(target==t,'future debt processed');z['disposition']='DUE_WITHOUT_PAID_CAPTURE'
        if q['status']!='MEASURED':need(rg is None or rg['status']=='NO_MEASURED_QUERY','non-measured query registered');continue
        need(rg is not None,'missing measured-query registration disposition');v=q['raw_receipt']
        target=t+v['planned_moves'];source=t-v['elapsed_gap'];need(1<=source<t<target and target-source==v['arrival_gap'],'paid source and planned capture identity');z={'issue_tick':t,'target_capture':target,'source_paid_capture':source,'gap':v['arrival_gap'],'support':v['support'],'defined_forecast':v['support']>=2,'registration_status':rg['status'],'disposition':'NOT_REGISTERED','paid_bit':None,'squared_error':None,'disposition_tick':None,'debt':None}
        if target>len(trace):z.update(target_storage_status='BEYOND_NATIVE_TERMINAL',target_process_status='BEYOND_NATIVE_TERMINAL')
        else:
            tz=trace[target-1]['info']['dev_personal_feedback'];pr=tz['feedback']['process']
            z.update(target_storage_status=tz['storage']['status'],target_process_status='NOT_RUN' if pr is None else pr['status'])
        if rg['status']=='DEBT_STORED_MASKED':
            d=rg['debt'];need(d[:2]==[t,target],'registration target');z.update(debt=d,disposition='PENDING');debts[t]=z
        rows.append(z)
    pending={d[0] for b in settled[-1]['feedback_after_settlement']['buckets'] if b is not None for d in b[1]} if settled else set()
    for i,z in debts.items():
        if z['disposition']=='PENDING':need(i in pending,'lost pending debt');z['disposition']='TERMINAL_PENDING_NO_PERSONAL_SCORE'
        else:need(i not in pending,'resolved debt still pending')
    need(len(pending)==semantic['feedback_terminal_pending'],'terminal pending count')
    counts.update(z['disposition'] for z in rows)
    supported=[z for z in rows if z['defined_forecast']]
    opportunities=[z for z in supported if z['target_storage_status']=='STAMP_STORED']
    need(all(z['target_storage_status']=='STAMP_STORED' and z['target_process_status']=='DEBT_PROCESSED_MASKED' for z in rows if z['disposition']=='SETTLED_PERSONAL_PAID_CAPTURE'),'score without paid target storage/process')
    for z in rows:
        if z['disposition']=='DUE_WITHOUT_PAID_CAPTURE':need(z['target_storage_status']!='STAMP_STORED','missing bit despite paid storage')
    target_coverage=Counter(z['target_storage_status'] for z in supported)
    need(len(rows)==semantic['measured'] and len(debts)==semantic['feedback_registered'] and counts['SETTLED_PERSONAL_PAID_CAPTURE']==semantic['feedback_settled'] and counts['DUE_WITHOUT_PAID_CAPTURE']==semantic['feedback_missing_at_due'] and counts['EXPIRED_WITHOUT_PERSONAL_WITNESS']==semantic['feedback_expired_without_witness'] and counts['TERMINAL_PENDING_NO_PERSONAL_SCORE']==semantic['feedback_terminal_pending'] and len(captures)==semantic['feedback_distinct_paid_target_captures'],'personal readout counts')
    losses=[Fraction(z['squared_error']) for z in rows if z['squared_error'] is not None]
    mse=sum(losses,Fraction(0))/len(losses) if losses else None
    return {'schema':'i3-personal-paid-feedback-readout/v1','scope':'PAID_PERSONAL_RETURNS_ONLY_NOT_EXTERNAL_ACCURACY_NOT_ACTUAL_ARRIVAL_NOT_POLICY_GAIN','measured_queries':len(rows),'registered_debts':len(debts),'defined_paid_forecasts':len(supported),'paid_target_opportunities':len(opportunities),'target_storage_coverage':dict(sorted(target_coverage.items())),'dispositions':dict(sorted(counts.items())),'distinct_paid_target_captures':len(captures),'conditional_personal_mse':None if mse is None else {'exact':str(mse),'decimal':float(mse)},'rows':rows,'scientific_verdict':'NOT_ISSUED'}
