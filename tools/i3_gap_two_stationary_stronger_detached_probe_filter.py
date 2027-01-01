"""Fixed pre-specified DEV follow-up filter, not an efficacy verdict."""
import hashlib,json,pathlib,sys
from fractions import Fraction as F
def need(x,msg):
    if not x:raise ValueError(msg)
def summarize(x):
    need(x['schema']=='i3-dev-detached-perceptual-gap-two-conditional-agreement-probe/v1' and x['scientific_verdict']=='NOT_ISSUED','scope')
    cells=x['cells'];need([(c['block'],c['profile']) for c in cells]==[(b,p) for b in ('primary','technical-repeat') for p in ('steady-strong-low','steady-strong-high')],'exact cells')
    out=[]
    for c in cells:
        for label in ('external_bit','personal_bit'):
            r=c['primary'][label];n,np=r['supported_label_rows'],r['supported_label_pairs'];need(type(n) is int and type(np) is int and 0<=np<=n<=r['label_rows']<=r['rows'],'denominator')
            cov=n>=8 and np>=4;need(r['engineering_coverage'] is cov,'coverage gate')
            e=r['equal_pair_mse'];need(set(e)=={'conditional','native','constant'},'metric roster')
            if n==0:need(all(v is None for v in e.values()),'no evidence scored');wins=False
            else:
                q={k:F(v['exact']) for k,v in e.items()};need(all(0<=v<=1 for v in q.values()) and q['constant']==F(1,4),'MSE range/comparator')
                wins=q['conditional']<q['native'] and q['conditional']<q['constant']
            out.append({'block':c['block'],'profile':c['profile'],'label':label,'rows':n,'pairs':np,'coverage':cov,'beats_both':wins,'mse':e})
    if not all(r['coverage'] for r in out):status='INCOMPLETE_DETACHED_SUPPORT_NO_ACTIVATION'
    elif not all(r['beats_both'] for r in out):status='DETACHED_GAIN_NOT_CONSISTENT_NO_ACTIVATION'
    else:status='DETACHED_FILTER_PASS_CONSIDER_FUTURE_COSTED_PROTOCOL_NOT_ACTIVATION'
    return {'schema':'i3-dev-gap-two-fixed-detached-filter/v1','status':status,'scope':'DESCRIPTIVE_FOLLOWUP_FILTER_NO_NATIVE_CHARGE_POLICY_OR_SCIENTIFIC_VERDICT','scientific_verdict':'NOT_ISSUED','cells':out,'coverage_cells':sum(r['coverage'] for r in out),'beat_both_cells':sum(r['beats_both'] for r in out),'required_cells':8}
def main(a,b,out):
    a,b,out=map(pathlib.Path,(a,b,out));need(a.is_absolute() and b.is_absolute() and out.is_absolute() and a.resolve()==a and b.resolve()==b and out.parent.resolve()==out.parent,'absolute paths')
    raw=a.read_bytes();need(raw==b.read_bytes(),'dual output differs');v=summarize(json.loads(raw))|{'dual_probe_sha256':hashlib.sha256(raw).hexdigest()}
    data=json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'
    with out.open('xb') as f:f.write(data)
    print(hashlib.sha256(data).hexdigest(),v['status'])
if __name__=='__main__':main(*sys.argv[1:])
