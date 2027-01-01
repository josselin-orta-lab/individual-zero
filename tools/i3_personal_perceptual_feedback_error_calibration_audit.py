"""Fixed detached personal loss-calibration probe on prospectively restored #31.
At issue, use only already settled subjective loss records visible in the
bounded score ring, never external labels or later score content. Exclude
shared source observation and greedily choose latest vertex-disjoint edges.
No actual new estimate, charge, policy input or causal claim.
"""
import collections,gzip,hashlib,json,pathlib,sys
from fractions import Fraction as F
def need(x,msg):
    if not x:raise ValueError(msg)
def h(x):return hashlib.sha256(x).hexdigest()
def load(p,sha):
    need(p.is_file() and not p.is_symlink() and p.resolve()==p,'unsafe evidence path');b=p.read_bytes();need(h(b)==sha,'evidence digest');return json.loads(b)
def phase(t):return 1 if t<=12 else 2 if t<=30 else 3
def primary(z):
    s,t=z['source_paid_capture'],z['target_capture']
    return z['defined_forecast'] and z['gap']==2 and s>=13 and t>=13 and t<=48 and phase(s)==phase(t)
def fmt(v):return None if v is None else {'exact':str(v),'decimal':float(v)}
def mean(a):
    a=list(a);return sum(a,F(0))/len(a) if a else None
def estimate(z,score_slots,by_issue):
    need(type(score_slots) is list and len(score_slots)==8,'bounded prior ring')
    source=z['source_paid_capture'];issue=z['issue_tick'];seen=set();rows=[]
    for f in score_slots:
        if f is None:continue
        need(type(f) is list and len(f)==7 and f[0] not in seen and f[0]<f[1]<=issue,'prior paid settlement chronology')
        seen.add(f[0]);a=by_issue[f[0]]
        need(a['disposition']=='SETTLED_PERSONAL_PAID_CAPTURE' and a['disposition_tick']==f[1] and a['debt']==f[:4] and a['paid_bit'] is f[4] and F(a['squared_error'])==F(f[5],f[6]),'paid prior score identity')
        if source in (a['source_paid_capture'],f[1]):continue
        rows.append((f[1],f[0],a['source_paid_capture'],F(f[5],f[6])))
    used=set();selected=[]
    for t,i,s,loss in sorted(rows,reverse=True):
        if s in used or t in used:continue
        used.update((s,t));selected.append((t,i,s,loss))
    # Fixed regularization toward .25 with two pseudo-observations.
    p=(sum((r[3] for r in selected),F(1,2))/(len(selected)+2))
    return {'support':len(selected),'predicted_personal_loss':str(p),'selected_prior_issues':[r[1] for r in selected],'prior_settlements_in_ring':len(seen)}
def summary(rows):
    by=collections.defaultdict(list);eligible=[z for z in rows if z['support']>=2 and z['actual_loss'] is not None]
    for z in eligible:by[z['pair']].append(z)
    def err(z,p):return (F(z['actual_loss'])-F(p))**2
    return {'forecast_rows':len(rows),'forecast_support':dict(sorted(collections.Counter(str(z['support']) for z in rows).items())),'settled_rows':sum(z['actual_loss'] is not None for z in rows),'supported_settled_rows':len(eligible),'supported_settled_pairs':len(by),'equal_pair_loss_prediction_mse':{'personal_history':fmt(mean(mean(err(z,z['predicted_personal_loss']) for z in r) for r in by.values())),'constant_quarter':fmt(mean(mean(err(z,'1/4') for z in r) for r in by.values()))}}
def audit(root,ps,cs,is_):
    root=pathlib.Path(root);need(root.is_absolute() and root.resolve()==root,'restore root')
    plan,cold,inv=load(root/'PLAN.json',ps),load(root/'COLD_REPORT.json',cs),load(root/'CUSTODY_INVENTORY.json',is_)
    need(plan['schema']=='i3-native-personal-perceptual-feedback-switch-dev-20270101/v1' and plan['source_lock']['source_commit']=='fec802a3a0149212ea5b9caa49e6a22f6b3c3586' and plan['source_lock']['source_sha256']=='f6a9a0a5e8b1918b7dc5730e39d426abf04245d8176e0ae5fb904722a2fdeced' and cold['complete_pairs']==64 and cold['sealed']==128 and cold['scientific_verdict']=='NOT_ISSUED','complete DEV')
    files={f['path']:f for f in inv['files']};rec={v['unit']:v for v in cold['receipts']};pairs={v['pair']:v for v in cold['pairs']}
    rows=[];names=set()
    for i,u in enumerate(plan['units']):
        if u['arm']!='perceptual-feedback-truth':continue
        rel=f'unit-{i:02}/ORIGINAL.json.gz';p=root/rel;f=files[rel];q=rec[u['unit']];name=u['pair'];pair=pairs[name];need(name not in names and p.is_file() and not p.is_symlink() and p.resolve()==p,'original path or duplicate');names.add(name)
        b=p.read_bytes();need(len(b)==f['bytes']==q['gzip_bytes'] and h(b)==f['sha256']==q['gzip_sha256'],'gzip identity')
        raw=gzip.decompress(b);need(len(raw)==q['raw_bytes'] and h(raw)==q['raw_sha256'],'raw identity');x=json.loads(raw)
        need(x['manifest_id']==q['manifest_id'] and x['manifest']['world']==u['world'] and x['manifest']['experimental_policy']['name']==u['policy'] and pair['status']=='DEV_MATCHED_PERCEPTUAL_FEEDBACK_OBSERVER_PARITY_WITNESSED','original and paired identity')
        ss=x['private_perceptual_feedback_settlement']['rows'];tr=x['trace'];by={z['issue_tick']:z for z in pair['personal_feedback_diagnostic']['rows']};need(len(by)==len(pair['personal_feedback_diagnostic']['rows']),'duplicate issue')
        for z in by.values():
            if z['disposition']=='NOT_REGISTERED':continue
            i=z['issue_tick'];need(z['registration_status']=='PERCEPTUAL_DEBT_STORED_MASKED','registered source')
            f=tr[i-1]['info']['dev_personal_perceptual_feedback']['feedback'];need(f['after_decision']==ss[i-1]['feedback_after_decision'],'score ring occurrence')
            v=estimate(z,f['after_decision']['scores'],by)
            rows.append(v|{'pair':name,'block':u['block'],'profile':u['stock_pattern'],'issue_tick':i,'actual_loss':z['squared_error'],'primary':primary(z)})
    need(len(names)==64 and len(rows)==sum(p['receipt_semantics']['feedback_registered'] for p in cold['pairs']) and sum(z['actual_loss'] is not None for z in rows)==sum(p['receipt_semantics']['feedback_settled'] for p in cold['pairs']),'registered denominator')
    cells=[]
    for b in ('primary','technical-repeat'):
        for p in ('low-to-high','high-to-low'):
            rr=[z for z in rows if (z['block'],z['profile'])==(b,p)];cells.append({'block':b,'profile':p,'all':summary(rr),'primary':summary([z for z in rr if z['primary']])})
    return {'schema':'i3-dev-perceptual-feedback-personal-loss-calibration-ancillary/v1','scope':'PAST_PAID_DISJOINT_PERSONAL_SCORE_RING_ONLY_CONDITIONAL_ON_FUTURE_PAID_RETURN_NOT_NATIVE_COST_OR_POLICY_GAIN','scientific_verdict':'NOT_ISSUED','plan_sha256':ps,'cold_sha256':cs,'inventory_sha256':is_,'all':summary(rows),'primary':summary([z for z in rows if z['primary']]),'cells':cells,'rows':rows}
if __name__=='__main__':
    root,ps,cs,is_,out=sys.argv[1:];v=audit(root,ps,cs,is_);b=json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'
    with pathlib.Path(out).open('xb') as f:f.write(b)
    print(h(b),v['all'],v['primary'])
