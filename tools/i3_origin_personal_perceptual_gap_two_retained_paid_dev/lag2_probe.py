"""Fixed detached gap-two agreement probe for a fresh matched signal control.
Only the eight paid observation stamps available at issue are used to estimate.
Never read world schedule, future labels or score ring for the estimate.
No additional work is charged, no score/policy input, no native gain verdict.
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
def estimate(z,stamps,receipt):
    need(type(stamps) is dict and set(stamps)=={'cursor','latest','pulse','slots'} and type(stamps['slots']) is list and len(stamps['slots'])==8,'bounded paid ring')
    pulse,latest=stamps['pulse'],stamps['latest']
    need(type(pulse) is int and pulse==z['issue_tick']-1 and type(latest) is int and latest==z['source_paid_capture']-1 and pulse>latest,'source chronology')
    slots={}
    for s in stamps['slots']:
        if s is None:continue
        need(type(s) is list and len(s)==2 and type(s[0]) is int and 0<=s[0]<=latest and type(s[1]) is bool and s[0] not in slots,'paid stamp identity');slots[s[0]]=s[1]
    need(latest in slots and max(slots)==latest and receipt['support']==len(slots) and receipt['wet']==sum(slots.values()) and receipt['elapsed_gap']==pulse-latest and receipt['arrival_gap']-1==z['gap'],'query vs ring')
    native=F(receipt['wet']+1,receipt['support']+2)
    need(receipt['beta11_p']==float(native),'actual paid estimate identity')
    if z['gap']!=2:return {'support':0,'available_disjoint':0,'selected_edges':[],'native':str(native),'conditional':None,'refusal':'TARGET_NOT_GAP2'}
    # Greedy newest two vertex-disjoint exact-gap observations; exclude query source.
    edges=[];used={latest}
    for t in sorted(slots,reverse=True):
        if t in used or t-2 in used or t-2 not in slots:continue
        used.update((t,t-2));edges.append([t-2,t,slots[t-2]==slots[t]])
    selected=edges[:2];conditional=None
    if len(selected)==2:
        agree=sum(e[2] for e in selected);q=F(agree+1,4);conditional=q if slots[latest] else 1-q
    return {'support':len(selected),'available_disjoint':len(edges),'selected_edges':selected,'native':str(native),'conditional':None if conditional is None else str(conditional),'refusal':None if conditional is not None else 'INSUFFICIENT_DISJOINT_PRIOR_PAID_LAG2'}
def summary(rows,label):
    eligible=[z for z in rows if z['conditional'] is not None and z[label] is not None];by=collections.defaultdict(list)
    for z in eligible:by[z['pair']].append(z)
    def err(z,p):return (F(p)-int(z[label]))**2
    return {'rows':len(rows),'label_rows':sum(z[label] is not None for z in rows),'supported_label_rows':len(eligible),'supported_label_pairs':len(by),'engineering_coverage':len(eligible)>=8 and len(by)>=4,'equal_pair_mse':{k:fmt(mean(mean(err(z,('1/2' if k=='constant' else z[k])) for z in r) for r in by.values())) for k in ('conditional','native','constant')}}
def audit(root,ps,cs,is_):
    root=pathlib.Path(root);need(root.is_absolute() and root.resolve()==root,'restore root')
    plan,cold,inv=load(root/'PLAN.json',ps),load(root/'COLD_REPORT.json',cs),load(root/'CUSTODY_INVENTORY.json',is_)
    need(plan['schema']=='i3-native-personal-perceptual-gap-two-retained-paid-dev-20270101/v1' and plan['source_lock']['source_commit']=='fec802a3a0149212ea5b9caa49e6a22f6b3c3586' and plan['source_lock']['source_sha256']=='f6a9a0a5e8b1918b7dc5730e39d426abf04245d8176e0ae5fb904722a2fdeced' and cold['complete_pairs']==160 and cold['sealed']==320 and cold['scientific_verdict']=='NOT_ISSUED','complete DEV')
    files={f['path']:f for f in inv['files']};rec={v['unit']:v for v in cold['receipts']};pairs={v['pair']:v for v in cold['pairs']}
    rows=[];names=set()
    for i,u in enumerate(plan['units']):
        if u['arm']!='perceptual-feedback-truth':continue
        rel=f'unit-{i:02}/ORIGINAL.json.gz';p=root/rel;f=files[rel];q=rec[u['unit']];name=u['pair'];pair=pairs[name];need(name not in names and p.is_file() and not p.is_symlink() and p.resolve()==p,'original path or duplicate');names.add(name)
        b=p.read_bytes();need(len(b)==f['bytes']==q['gzip_bytes'] and h(b)==f['sha256']==q['gzip_sha256'],'gzip identity')
        raw=gzip.decompress(b);need(len(raw)==q['raw_bytes'] and h(raw)==q['raw_sha256'],'raw identity');x=json.loads(raw)
        need(x['manifest_id']==q['manifest_id'] and x['manifest']['world']==u['world'] and x['manifest']['experimental_policy']['name']==u['policy'] and pair['status']=='DEV_MATCHED_PERCEPTUAL_FEEDBACK_OBSERVER_PARITY_WITNESSED','original and paired identity')
        ss=x['private_perceptual_feedback_settlement']['rows'];tr=x['trace'];ext={z['t']:z for z in pair['external_diagnostic']['rows']};need(len(ext)==len(pair['external_diagnostic']['rows']),'duplicate external issue')
        for z in pair['personal_feedback_diagnostic']['rows']:
            if not z['defined_forecast']:continue
            t=z['issue_tick'];r=ss[t-1];q=tr[t-1]['info']['dev_personal_perceptual_feedback']['query'];need(r['t']==t and r['query']==q and q['status']=='MEASURED','query occurrence')
            # Estimate is deliberately computed before retrieving current labels.
            v=estimate(z,r['after_decision'],q['raw_receipt'])
            e=ext.get(t);actual=None
            if e is not None:
                need(e['perceptual_target']==z['target_capture'] and e['support']==z['support'] and F(e['wet']+1,e['support']+2)==F(v['native']),'external query identity');actual=e['actual_future_bit'];need(actual is None or type(actual) is bool,'typed actual label')
            personal=z['paid_bit'] if z['disposition']=='SETTLED_PERSONAL_PAID_CAPTURE' else None
            if personal is not None:need(type(personal) is bool and (F(v['native'])-int(personal))**2==F(z['squared_error']),'subjective score identity')
            rows.append(v|{'pair':name,'block':u['block'],'profile':u['stock_pattern'],'issue_tick':t,'external_bit':actual,'personal_bit':personal,'primary':primary(z)})
    need(len(names)==160 and len(rows)==sum(z['defined_forecasts'] for z in (c['all_measured'] for c in cold['cohort_readout']['cells'])),'defined forecast denominator')
    def both(rr):return {label:summary(rr,label) for label in ('external_bit','personal_bit')}
    cells=[]
    for b in ('primary','technical-repeat'):
        for p in ('stable-low','balanced-lag2-neutral','stable-high','switch-low-high','switch-high-low'):
            rr=[z for z in rows if (z['block'],z['profile'])==(b,p)];cells.append({'block':b,'profile':p,'all':both(rr),'primary':both([z for z in rr if z['primary']])})
    return {'schema':'i3-dev-detached-perceptual-gap-two-conditional-agreement-probe/v1','scope':'PAID_PRIOR_STAMP_RING_ONLY_FIXED_NEWEST_TWO_DISJOINT_AGREEMENT_NOT_NATIVE_FEE_OR_CAUSAL_GAIN','scientific_verdict':'NOT_ISSUED','plan_sha256':ps,'cold_sha256':cs,'inventory_sha256':is_,'all':both(rows),'primary':both([z for z in rows if z['primary']]),'cells':cells,'rows':rows}
if __name__=='__main__':
    root,ps,cs,is_,out=sys.argv[1:];v=audit(root,ps,cs,is_);b=json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'
    with pathlib.Path(out).open('xb') as f:f.write(b)
    print(h(b),v['primary'])
