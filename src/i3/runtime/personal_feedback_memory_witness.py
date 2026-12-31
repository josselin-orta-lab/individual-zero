"""Independent supplied-event verifier for masked personal feedback.
Primitive snapshots/receipts only; imports no Mind, Life or World. It does
not authenticate a native occurrence or prove actual physical settlement.
"""
from fractions import Fraction
from copy import deepcopy
from .personal_temporal_memory_witness import work,delta,need
CAP=8
ZERO=(0,0,0,0);LOOKUP=(0,0,1,0);APPRAISE=(1,0,8,0);WRITE=(2,0,7,0)
def plus(a,b):return tuple(x+y for x,y in zip(a,b))
def process_work(n):return (1+3*n,0,18*n,0)
def initial():return {'buckets':[None]*CAP,'pending_count':0,'scores':[None]*CAP,'score_cursor':0}
def debt(d):
    need(type(d) is list and len(d)==4 and all(type(x) is int for x in d),'debt shape')
    i,t,pn,pd=d;need(1<=i<t<=i+CAP and pd>0 and 0<=pn<=pd,'debt chronology/probability')
    p=Fraction(pn,pd);need((p.numerator,p.denominator)==(pn,pd),'canonical probability')
    return d
def score(r):
    need(type(r) is list and len(r)==7 and type(r[4]) is bool and type(r[5]) is int and type(r[6]) is int and r[6]>0,'score shape')
    d=debt(r[:4]);loss=(Fraction(d[2],d[3])-int(r[4]))**2
    need([loss.numerator,loss.denominator]==r[5:],'score arithmetic')
    return r
def state(x):
    need(type(x) is dict and set(x)=={'buckets','pending_count','scores','score_cursor'} and type(x['buckets']) is list and len(x['buckets'])==CAP and type(x['scores']) is list and len(x['scores'])==CAP and type(x['pending_count']) is int and 0<=x['pending_count']<=CAP and type(x['score_cursor']) is int and 0<=x['score_cursor']<CAP,'state shape')
    ds=[];fs=[]
    for j,b in enumerate(x['buckets']):
        if b is None:continue
        need(type(b) is list and len(b)==2 and type(b[0]) is int and b[0]%CAP==j and type(b[1]) is list and 1<=len(b[1])<=CAP,'bucket identity')
        for d in b[1]:
            need(debt(d)[1]==b[0],'wrong deadline');ds.append(d[0])
        need([d[0] for d in b[1]]==sorted(d[0] for d in b[1]),'bucket insertion order')
    for r in x['scores']:
        if r is not None:fs.append(score(r)[0])
    need(len(ds)==x['pending_count']==len(set(ds)) and len(fs)==len(set(fs)) and not set(ds)&set(fs),'duplicate forecast or count')
    if len(fs)<CAP:need(x['score_cursor']==len(fs) and all((v is not None)==(i<len(fs)) for i,v in enumerate(x['scores'])),'feedback ring cursor')
    return x
def receipt(r,fields):
    need(type(r) is dict and set(r)=={'status','work_before','work_after'}|set(fields),'receipt shape')
    return delta(r['work_before'],r['work_after'])
def origin(s):
    need(type(s) is dict and set(s)=={'status','visible_bit','work_before','work_after'},'origin storage shape')
    d=delta(s['work_before'],s['work_after']);bit=s['visible_bit'];z=s['status']
    if z=='STAMP_STORED':need(d==(1,0,5,0) and type(bit) is bool,'paid origin stamp');return bit
    need(d==ZERO and ((z=='STAMP_UNFUNDED' and type(bit) is bool) or (z in ('NO_VISIBLE_OBSERVATION','NO_PROCESSING_BUDGET') and bit is None)),'unpaid origin stamp')
    return None
def process_phase(x,tick,s,r):
    a=deepcopy(state(x));need(type(tick) is int and tick>=1,'settled local tick')
    need(r['work_before']==s['work_after'],'feedback processing not after storage')
    status=r['status'];j=tick%CAP;b=a['buckets'][j]
    if status=='PROCESS_APPRAISAL_UNFUNDED':need(receipt(r,())==ZERO,'unfunded processing cost');return a
    if status=='NO_DUE_DEBT_APPRAISAL_PAID':
        need(receipt(r,('tick',))==LOOKUP and r['tick']==tick and (b is None or b[0]>tick),'not due receipt');return a
    need(b is not None and b[0]<=tick and r['tick']==tick and r['deadline']==b[0] and r['count']==len(b[1]),'due bucket identity')
    n=len(b[1])
    if status=='PROCESS_UNFUNDED_APPRAISAL_PAID':need(receipt(r,('tick','deadline','count'))==LOOKUP,'unfunded block changed work');return a
    need(status=='DEBT_PROCESSED_MASKED' and receipt(r,('tick','deadline','count','expired','missing','settled'))==plus(LOOKUP,process_work(n)),'processing price')
    scores=[];expired=missing=0
    bit=origin(s) if b[0]==tick else None
    for d in b[1]:
        i,target,pn,pd=d;need(i<tick,'future issue')
        if target<tick:expired+=1
        elif bit is None:missing+=1
        else:
            loss=(Fraction(pn,pd)-int(bit))**2;f=d+[bit,loss.numerator,loss.denominator];scores.append(f)
            a['scores'][a['score_cursor']]=f;a['score_cursor']=(a['score_cursor']+1)%CAP
    need((r['expired'],r['missing'],r['settled'])==(expired,missing,scores),'exact settled or missing feedback')
    a['buckets'][j]=None;a['pending_count']-=n;return state(a)
def query_debt(q,tick):
    need(q['status']=='MEASURED' and delta(q['work_before'],q['work_after'])==(12,0,13,0) and q['used_p']==q['baseline_p'],'paid masked query')
    z=q['raw_receipt'];need(type(z) is dict and set(z)=={'elapsed_gap','planned_moves','arrival_gap','support','wet','empirical_p','beta11_p','slots_inspected'},'raw receipt')
    n,w,m,e=z['support'],z['wet'],z['planned_moves'],z['elapsed_gap']
    need(all(type(v) is int for v in (n,w,m,e)) and 1<=n<=8 and 0<=w<=n and 1<=m<=4096 and e>=1 and z['arrival_gap']==e+m and z['slots_inspected']==8,'query roster')
    if n<2:need(z['empirical_p'] is None and z['beta11_p'] is None,'insufficient query result');return None
    p=Fraction(w+1,n+2);need(z['beta11_p']==float(p) and z['empirical_p']==w/n,'paid query arithmetic')
    return [tick,tick+m,p.numerator,p.denominator]
def register_phase(x,tick,q,r):
    a=deepcopy(state(x));need(r['work_before']==q['work_after'],'debt write not after query')
    status=r['status']
    if q['status']!='MEASURED':need(status=='NO_MEASURED_QUERY' and receipt(r,())==ZERO,'unmeasured debt');return a
    if status=='WRITE_APPRAISAL_UNFUNDED':need(receipt(r,())==ZERO,'unfunded appraisal');return a
    if status=='PENDING_FULL_APPRAISAL_PAID':need(receipt(r,())==APPRAISE and a['pending_count']==CAP,'capacity');return a
    need(a['pending_count']<CAP,'full state')
    d=query_debt(q,tick)
    if d is None:need(status=='INSUFFICIENT_SUPPORT_APPRAISAL_PAID' and receipt(r,('tick',))==APPRAISE and r['tick']==tick,'insufficient query');return a
    target=d[1];j=target%CAP;b=a['buckets'][j]
    if status=='OFFSET_OUTSIDE_BUCKET_BOUND_APPRAISAL_PAID':need(receipt(r,('tick','target'))==APPRAISE and r['tick']==tick and r['target']==target and target-tick>CAP,'offset bound');return a
    need(target-tick<=CAP,'offset not eligible')
    if status=='OCCUPIED_OTHER_DEADLINE_APPRAISAL_PAID':need(receipt(r,('tick','target'))==APPRAISE and r['tick']==tick and r['target']==target and b is not None and b[0]!=target,'occupied deadline');return a
    need(b is None or b[0]==target,'occupied deadline')
    if status=='WRITE_UNFUNDED_APPRAISAL_PAID':need(receipt(r,('tick','target'))==APPRAISE and r['tick']==tick and r['target']==target,'unfunded debt');return a
    need(status=='DEBT_STORED_MASKED' and receipt(r,('debt',))==plus(APPRAISE,WRITE) and r['debt']==d,'exact paid debt')
    if b is None:a['buckets'][j]=[target,[d]]
    else:b[1].append(d)
    a['pending_count']+=1;return state(a)
def verify_step(feedback,storage,query,refresh,total_work,tick):
    need(type(feedback) is dict and set(feedback)=={'before','after_decision','process','register','mode','content_applied'} and feedback['mode']=='MASKED_NO_SCORE_APPLICATION' and feedback['content_applied'] is False,'masked receipt')
    a=state(feedback['before']);p,r=feedback['process'],feedback['register'];after=state(feedback['after_decision'])
    if refresh=='UNFUNDED':
        need(p is None and r is None and a==after and work(total_work)==ZERO and storage['status']=='NO_PROCESSING_BUDGET' and query['status']=='NOT_OFFERED','unfunded feedback altered state')
        return {'status':'SUPPLIED_FEEDBACK_STEP_VERIFIED','stored':0,'settled':0,'scope':'FIXTURE_ONLY'}
    need(refresh=='PAID' and p is not None,'paid refresh disposition')
    v=process_phase(a,tick,storage,p)
    need(all(x<=y for x,y in zip(work(p['work_after']),work(query['work_before']))),'query predates feedback process')
    if r is None:need(query['status']=='NOT_OFFERED','query lacks registration disposition')
    else:v=register_phase(v,tick,query,r)
    last=r['work_after'] if r is not None else query['work_after']
    need(v==after and all(x<=y for x,y in zip(work(last),work(total_work))),'feedback state or total work')
    return {'status':'SUPPLIED_FEEDBACK_STEP_VERIFIED','stored':int(r is not None and r['status']=='DEBT_STORED_MASKED'),'settled':len(p.get('settled',[])),'scope':'FIXTURE_ONLY'}
