"""Privileged posthoc diagnostic, not native information or a new predictor.
The fixed ecological agreement rate from the preregistered design is deliberately
unavailable to the individual. Use only actual paid source stamp to apply it.
No learned parameter, cost, motor rerun, causal or scientific test.
"""
import collections,gzip,hashlib,json,pathlib,sys
from fractions import Fraction as F

P_SHA='cf683486b5b5bca7e4503b9f183850ec257d07b1c07a176a57a5d2467afc9808'
C_SHA='aa88b5bdb02a1bf6a6e00b0ed1dcddd7ee6bd113aa482005129f6c3842ee0402'
I_SHA='127039994b6b5f3b805a98e8593bb8231a02b16f041bb63e43b669d1c02b7f46'
B_SHA='280726b0b25a0669561f685cf416372bcf425043a2931f7e3099f7b57b43d428'

def need(x,msg):
    if not x:raise ValueError(msg)
def h(x):return hashlib.sha256(x).hexdigest()
def load(p,sha):
    need(p.is_file() and not p.is_symlink() and p.resolve()==p,'unsafe path')
    b=p.read_bytes();need(h(b)==sha,'evidence digest');return json.loads(b)
def phase(t):return 1 if t<=12 else 2 if t<=30 else 3
def seq(w):
    origin=w['spawn'];a=[v for p,v in w['water'] if p==origin];need(len(a)==1,'origin source')
    e={};need(type(a[0]['stock']) is int and a[0]['stock'] in (0,1),'stock bit')
    for t,k,p,b in w['changes']:
        need(k=='water_stock' and type(b) is int and b in (0,1),'change shape')
        if p==origin:need(t not in e,'duplicate');e[t]=b
    need(set(e)==set(range(1,49)),'stock time')
    return [a[0]['stock']]+[e[t] for t in range(1,48)]
def privileged(profile,s,t,source):
    need(type(s) is int and type(t) is int and 13<=s<t<=48 and t-s==2 and phase(s)==phase(t) and type(source) is bool,'primary and paid stamp')
    need(profile in ('low-to-high','high-to-low'),'fixed switch profile')
    q=F(3,4) if profile=='low-to-high' else F(1,4)
    return q if source else 1-q
def mean(a):
    a=list(a);return sum(a,F(0))/len(a) if a else None
def fmt(x):return None if x is None else {'exact':str(x),'decimal':float(x)}
def summary(z,label):
    eligible=[r for r in z if r[label] is not None];by=collections.defaultdict(list)
    for r in eligible:by[r['pair']].append(r)
    def err(r,k):return (F(r[k] if k!='constant' else '1/2')-int(r[label]))**2
    return {'rows':len(eligible),'pairs':len(by),'target_agreement':sum(r['source_paid_bit']==r[label] for r in eligible),
            'equal_pair_mse':{k:fmt(mean(mean(err(x,k) for x in v) for v in by.values())) for k in ('privileged','conditional','native','constant')},
            'paid_source_strata':[{'source_wet':s,'rows':len(q),'target_wet':sum(r[label] for r in q),'agrees':sum(r['source_paid_bit']==r[label] for r in q)} for s in (False,True) for q in ([r for r in eligible if r['source_paid_bit'] is s],)]}
def audit(root,probe):
    root,probe=map(pathlib.Path,(root,probe));need(root.is_absolute() and root.resolve()==root,'restore root')
    plan,cold,inv,read=(load(root/'PLAN.json',P_SHA),load(root/'COLD_REPORT.json',C_SHA),load(root/'CUSTODY_INVENTORY.json',I_SHA),load(probe,B_SHA))
    need(plan['schema']=='i3-native-personal-perceptual-gap-two-signal-switch-dev-20270101/v1' and cold['complete_pairs']==64 and cold['sealed']==128 and cold['scientific_verdict']==read['scientific_verdict']=='NOT_ISSUED','complete DEV')
    rr={(z['pair'],z['issue_tick']):z for z in read['rows'] if z['primary']};need(len(rr)==113,'fixed primary roster')
    files={f['path']:f for f in inv['files']};rec={v['unit']:v for v in cold['receipts']};pairs={v['pair']:v for v in cold['pairs']}
    rows=[];names=set()
    for i,u in enumerate(plan['units']):
        if u['arm']!='perceptual-feedback-truth':continue
        rel=f'unit-{i:02}/ORIGINAL.json.gz';p=root/rel;f=files[rel];q=rec[u['unit']];name=u['pair'];pair=pairs[name];need(name not in names and p.is_file() and not p.is_symlink() and p.resolve()==p,'original path or duplicate');names.add(name)
        b=p.read_bytes();need(len(b)==f['bytes']==q['gzip_bytes'] and h(b)==f['sha256']==q['gzip_sha256'],'gzip identity')
        raw=gzip.decompress(b);need(len(raw)==q['raw_bytes'] and h(raw)==q['raw_sha256'],'raw identity');x=json.loads(raw)
        need(x['manifest_id']==q['manifest_id'] and x['manifest']['world']==u['world'] and pair['status']=='DEV_MATCHED_PERCEPTUAL_FEEDBACK_OBSERVER_PARITY_WITNESSED','original and paired identity')
        world=seq(u['world']);prof=u['stock_pattern'];q=12 if prof=='low-to-high' else 4
        need(all(sum(a==b for a,b in zip(w,w[2:]))==q and sum(w)==9 for w in (world[12:30],world[30:48])),'fixed later segment structural rate')
        ss=x['private_perceptual_feedback_settlement']['rows'];by={z['issue_tick']:z for z in pair['personal_feedback_diagnostic']['rows']}
        for issue,z in by.items():
            a=rr.get((name,issue))
            if a is None:continue
            s,t=z['source_paid_capture'],z['target_capture']
            need(a['conditional'] is not None and a['support']==2 and len(a['selected_edges'])==2 and z['gap']==2 and a['block']==u['block'] and a['profile']==prof,'predeclared probe roster identity')
            stamps=ss[issue-1]['after_decision'];ring={v[0]:v[1] for v in stamps['slots'] if v is not None}
            need(stamps['latest']==s-1 and s-1 in ring and type(ring[s-1]) is bool,'actual latest paid source')
            # Calculate before reading labels, with fixed exogenous profile
            # (deliberately privileged, not accessible to Mind).
            pp=privileged(prof,s,t,ring[s-1])
            need(a['external_bit']==bool(world[t-1]) and (a['personal_bit'] is not None)==(z['disposition']=='SETTLED_PERSONAL_PAID_CAPTURE'),'label identity')
            if a['personal_bit'] is not None:need(a['personal_bit'] is z['paid_bit'],'paid identity')
            rows.append({'pair':name,'block':u['block'],'profile':prof,'issue_tick':issue,'source_paid_bit':ring[s-1],'privileged':str(pp),**{k:a[k] for k in ('conditional','native','external_bit','personal_bit')}})
    need(len(names)==64 and len(rows)==len(rr)==113 and sum(r['personal_bit'] is not None for r in rows)==82,'exact primary denominators')
    def both(z):return {label:summary(z,label) for label in ('external_bit','personal_bit')}
    cells=[{'block':b,'profile':p,**both([r for r in rows if (r['block'],r['profile'])==(b,p)])} for b in ('primary','technical-repeat') for p in ('low-to-high','high-to-low')]
    return {'schema':'i3-dev-gap-two-privileged-known-regime-diagnostic/v1','scope':'POSTHOC_PRIVILEGED_PREREGISTERED_ECOLOGICAL_RATE_NOT_AVAILABLE_TO_INDIVIDUAL_NO_LEARNING_NO_COST_NO_POLICY_OR_CAUSAL_CLAIM','scientific_verdict':'NOT_ISSUED','plan_sha256':P_SHA,'cold_sha256':C_SHA,'inventory_sha256':I_SHA,'probe_sha256':B_SHA,'all':both(rows),'cells':cells,'rows':rows}
if __name__=='__main__':
    root,probe,out=sys.argv[1:];v=audit(root,probe);b=json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'
    with pathlib.Path(out).open('xb') as f:f.write(b)
    print(h(b))
