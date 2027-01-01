"""Ancillary read-only accounting of actual paid feedback work on #32 prospective originals.
Defined before native execution; not a new gate, price, no-feedback
counterfactual, policy intervention, or scientific verdict.
"""
import collections,gzip,hashlib,json,pathlib,sys
from fractions import Fraction as F

KEYS=('cycles','simulated_steps','memory_items','replays')
ZERO=(0,0,0,0)
LOOKUP=(0,0,1,0)
APPRAISE=(2,0,10,0)
WRITE=(2,0,7,0)
REGISTER_APPRAISED={'PENDING_FULL_APPRAISAL_PAID','INSUFFICIENT_SUPPORT_APPRAISAL_PAID','PERCEPTUAL_OFFSET_OUTSIDE_BUCKET_BOUND_APPRAISAL_PAID','NOT_UNSEEN_SHORTEST_ROUTE_APPRAISAL_PAID','OCCUPIED_OTHER_DEADLINE_APPRAISAL_PAID','WRITE_UNFUNDED_APPRAISAL_PAID'}
RATE_E=(F(1,50),F(1,500),F(1,5000),F(1,200))
RATE_V=(F(1,20),F(1,500),F(0),F(1,100))
def need(x,msg):
    if not x:raise ValueError(msg)
def h(raw):return hashlib.sha256(raw).hexdigest()
def exact_read(p,digest):
    p=pathlib.Path(p);need(p.is_file() and not p.is_symlink() and p.resolve()==p,'unsafe evidence file')
    b=p.read_bytes();need(h(b)==digest,'evidence digest');return json.loads(b)
def add(a,b):return tuple(x+y for x,y in zip(a,b,strict=True))
def vec(x):
    need(type(x) is dict and set(x)==set(KEYS) and all(type(x[k]) is int and x[k]>=0 for k in KEYS),'work vector')
    return tuple(x[k] for k in KEYS)
def delta(r):
    a,b=vec(r['work_before']),vec(r['work_after']);v=tuple(y-x for x,y in zip(a,b,strict=True));need(min(v)>=0,'negative work');return v
def reduce_tick(r):
    q=r['info']['dev_personal_perceptual_feedback'];f=q['feedback'];need(f['mode']=='PERCEPTUAL_MASKED_NO_SCORE_APPLICATION' and f['content_applied'] is False,'mask')
    p,g=f['process'],f['register'];ps='NOT_RUN' if p is None else p['status'];gs='NOT_RUN' if g is None else g['status']
    lookup=due=appraise=write=ZERO;settled=missing=expired=0
    if p is not None:
        if ps=='PROCESS_APPRAISAL_UNFUNDED':pass
        elif ps in ('NO_DUE_DEBT_APPRAISAL_PAID','PROCESS_UNFUNDED_APPRAISAL_PAID'):lookup=LOOKUP
        elif ps=='DEBT_PROCESSED_MASKED':
            n=p['count'];need(type(n) is int and 1<=n<=8,'bucket count');lookup=LOOKUP;due=(1+3*n,0,18*n,0)
            settled=len(p['settled']);missing=p['missing'];expired=p['expired'];need(type(missing) is int and type(expired) is int and min(missing,expired)>=0 and settled+missing+expired==n,'due conservation')
        else:raise ValueError('unknown process status')
        need(delta(p)==add(lookup,due),'process actual paid work')
    if g is not None:
        if gs in ('NO_MEASURED_QUERY','PERCEPTUAL_APPRAISAL_UNFUNDED'):pass
        elif gs in REGISTER_APPRAISED:appraise=APPRAISE
        elif gs=='PERCEPTUAL_DEBT_STORED_MASKED':appraise=APPRAISE;write=WRITE
        else:raise ValueError('unknown register status')
        need(delta(g)==add(appraise,write),'register actual paid work')
    total=add(add(lookup,due),add(appraise,write));dw=vec(r['funding_phases']['decision']['work'])
    need(all(a<=b for a,b in zip(total,dw,strict=True)) and vec(q['total_work'])==dw,'actual decision work')
    if q['refresh']=='UNFUNDED':need(p is None and g is None and total==dw==ZERO,'unfunded refresh')
    return {'process_status':ps,'register_status':gs,'lookup':lookup,'due':due,'appraisal':appraise,'write':write,'total':total,'decision':dw,'settled':settled,'missing':missing,'expired':expired,'registered':int(gs=='PERCEPTUAL_DEBT_STORED_MASKED'),'distinct_capture':int(settled>0)}
def charge(v):
    e=sum((F(x)*y for x,y in zip(v,RATE_E,strict=True)),F(0));w=sum((F(x)*y for x,y in zip(v,RATE_V,strict=True)),F(0))
    return {'energy_exact':str(e),'energy':float(e),'vigilance_exact':str(w),'vigilance':float(w)}
def summarize(rows):
    out={'ticks':len(rows),'process_status':dict(sorted(collections.Counter(z['process_status'] for z in rows).items())),'register_status':dict(sorted(collections.Counter(z['register_status'] for z in rows).items()))}
    for k in ('lookup','due','appraisal','write','total','decision'):
        v=tuple(sum(z[k][i] for z in rows) for i in range(4));out[k]={'work':dict(zip(KEYS,v,strict=True)),**charge(v)}
    for k in ('registered','settled','missing','expired','distinct_capture'):out[k]=sum(z[k] for z in rows)
    need(out['distinct_capture']<=out['settled'],'distinct capture conservation');return out
def phase(t):return 1 if t<=12 else 2 if t<=30 else 3
def audit(root,ps,cs,is_):
    root=pathlib.Path(root);need(root.is_absolute() and root.resolve()==root,'restore root')
    plan=exact_read(root/'PLAN.json',ps);cold=exact_read(root/'COLD_REPORT.json',cs);inv=exact_read(root/'CUSTODY_INVENTORY.json',is_)
    need(plan['schema']=='i3-native-personal-perceptual-gap-two-retained-paid-dev-20270101/v1' and plan['source_lock']['source_commit']=='fec802a3a0149212ea5b9caa49e6a22f6b3c3586' and plan['source_lock']['source_sha256']=='f6a9a0a5e8b1918b7dc5730e39d426abf04245d8176e0ae5fb904722a2fdeced','exact source')
    need(cold['schema']=='i3-origin-perceptual-gap-two-retained-paid-cohort-cold/v1' and cold['status'] in ('DEV_PERCEPTUAL_FEEDBACK_PARITY_AND_PERSONAL_COVERAGE_PASS','DEV_PERCEPTUAL_FEEDBACK_PARITY_PASS_PERSONAL_COVERAGE_INCOMPLETE') and cold['scientific_verdict']=='NOT_ISSUED' and cold['assigned']==cold['sealed']==320 and cold['complete_pairs']==160,'complete DEV only')
    files={f['path']:f for f in inv['files']};rec={v['unit']:v for v in cold['receipts']};pairs={v['pair']:v for v in cold['pairs']}
    need(len(rec)==len(cold['receipts'])==320 and len(pairs)==len(cold['pairs'])==160 and all(v['status']=='DEV_MATCHED_PERCEPTUAL_FEEDBACK_OBSERVER_PARITY_WITNESSED' and 'custody' not in v for v in pairs.values()),'paired cold scope')
    observed={};truth=[];allrows=[]
    for i,u in enumerate(plan['units']):
        rel=f'unit-{i:02}/ORIGINAL.json.gz';p=root/rel;f=files[rel];q=rec[u['unit']];name=u['pair'];pair=pairs[name];need(p.is_file() and not p.is_symlink() and p.resolve()==p,'original path')
        b=p.read_bytes();need(len(b)==f['bytes']==q['gzip_bytes'] and h(b)==f['sha256']==q['gzip_sha256'],'compressed identity')
        raw=gzip.decompress(b);need(len(raw)==q['raw_bytes'] and h(raw)==q['raw_sha256'],'raw identity');x=json.loads(raw)
        need(x['manifest_id']==q['manifest_id'] and x['manifest']['world']==u['world'] and x['manifest']['experimental_policy']['name']==u['policy'],'original identity')
        trace=x['trace'];need(len(trace)==q['steps']==pair['steps'] and [r['t'] for r in trace]==list(range(1,len(trace)+1)),'occurrence roster')
        rr=[]
        for r in trace:
            z=reduce_tick(r);t=r['t'];rr.append(z|{'phase':phase(t),'block':u['block'],'profile':u['stock_pattern'],'pair':name,'t':t})
        summary=summarize(rr);sem=q['receipt_semantics']
        for k,sk in [('registered','feedback_registered'),('settled','feedback_settled'),('missing','feedback_missing_at_due'),('expired','feedback_expired_without_witness'),('distinct_capture','feedback_distinct_paid_target_captures')]:need(summary[k]==sem[sk],'semantic count '+k)
        need(summary['registered']==summary['settled']+summary['missing']+summary['expired']+sem['feedback_terminal_pending'],'terminal debt conservation')
        key=(name,u['arm']);need(key not in observed,'duplicate arm');observed[key]=rr;allrows.extend(rr)
        if u['arm']=='perceptual-feedback-truth':truth.extend(rr)
    need(len(observed)==320 and len(allrows)==cold['motor_ticks'] and all(observed[(p,'perceptual-feedback-truth')]==observed[(p,'perceptual-feedback-control')] for p in pairs),'actual feedback work parity')
    cells=[]
    for block in ('primary','technical-repeat'):
        for profile in ('stable-low','balanced-lag2-neutral','stable-high','switch-low-high','switch-high-low'):
            rr=[z for z in truth if z['block']==block and z['profile']==profile];need(len({z['pair'] for z in rr})==16,'cell roster')
            cells.append({'block':block,'profile':profile,'one_arm_per_pair':summarize(rr),'phases':[{'phase':ph,**summarize([z for z in rr if z['phase']==ph])} for ph in (1,2,3)]})
    return {'schema':'i3-dev-perceptual-feedback-actual-paid-work-ancillary/v1','scope':'ACTUAL_RECORDED_COMPONENT_BILL_NOT_NO_FEEDBACK_COUNTERFACTUAL_NOT_CAUSAL_OR_ADAPTIVE','scientific_verdict':'NOT_ISSUED','plan_sha256':ps,'cold_sha256':cs,'inventory_sha256':is_,'both_arms':summarize(allrows),'one_arm_per_pair':summarize(truth),'cells':cells}
if __name__=='__main__':
    root,ps,cs,is_,out=sys.argv[1:];v=audit(root,ps,cs,is_);b=json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'
    with pathlib.Path(out).open('xb') as f:f.write(b)
    print(h(b),v['one_arm_per_pair'])
