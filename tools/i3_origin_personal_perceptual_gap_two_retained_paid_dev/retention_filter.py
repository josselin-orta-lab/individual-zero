"""Conservative DEV consideration filter; no policy activation.
Fixed common-set cell controls: positive stable comparisons, no deterioration
in balanced-lag2/switch controls, separate label coverage. Not efficacy.
"""
from fractions import Fraction as F
import json,sys
from pathlib import Path
from hashlib import sha256
from .retention_compare import PROFILES,BLOCKS,LABELS,need

def summarize(readout):
    need(type(readout) is dict and readout['schema']=='i3-dev-detached-retained-paid-lag2-comparison/v1' and readout['scientific_verdict']=='NOT_ISSUED' and readout['activation']=='NOT_AUTHORIZED','exact detached scope')
    p=readout['primary'];need(p['scientific_verdict']=='NOT_ISSUED' and p['activation']=='NOT_AUTHORIZED','primary scope')
    cells=p['cells'];expected=[(b,p) for b in BLOCKS for p in PROFILES]
    need([(x['block'],x['profile']) for x in cells]==expected,'exact ten-cell roster');out=[]
    for cell in cells:
        stable=cell['profile'] in ('stable-low','stable-high')
        for label in LABELS:
            y=cell[label];x=y['common_support'];n=x['rows'];k=x['pairs']
            need(type(n) is int and type(k) is int and 0<=k<=n<=y['label_available'] and type(y['label_available']) is int,'common support denominator')
            covered=n>=8 and k>=4
            need(type(x['engineering_coverage']) is bool and x['engineering_coverage']==covered,'coverage flag identity')
            v=x['equal_pair_mse'];need(set(v)=={'retained','recent','native','constant'},'comparison roster')
            need(all(a is None if n==0 else type(a) is str and 0<=F(a)<=1 and str(F(a))==a for a in v.values()),'rational error shape')
            passes=False
            if covered:
                r=F(v['retained']);passes=all(r<F(v[a]) for a in ('recent','native','constant')) if stable else all(r<=F(v[a]) for a in ('recent','constant'))
            out.append({'block':cell['block'],'profile':cell['profile'],'label':label,'rows':n,'pairs':k,'coverage':covered,'stable_positive_control':stable,'mse':v,'passes_fixed_comparison':passes})
    passed=sum(x['passes_fixed_comparison'] for x in out);covered=sum(x['coverage'] for x in out)
    need(len(out)==20,'twenty comparison cells')
    status='DETACHED_FILTER_PASS_CONSIDER_FUTURE_COSTED_PROTOCOL_NOT_ACTIVATION' if passed==covered==len(out) else 'DETACHED_FILTER_NO_POSITIVE_ELIGIBILITY_NO_ACTIVATION'
    return {'schema':'i3-dev-retained-paid-comparison-filter/v1','scope':'CONSERVATIVE_ENGINEERING_FILTER_ON_FIXED_COMMON_SUPPORT_NO_SCIENTIFIC_VERDICT','scientific_verdict':'NOT_ISSUED','activation':'NOT_AUTHORIZED','status':status,'covered_comparisons':covered,'passed_comparisons':passed,'required_comparisons':20,'cells':out}
if __name__=='__main__':
    a,b,out=map(Path,sys.argv[1:]);raw=a.read_bytes();need(raw==b.read_bytes(),'dual interpreter readouts differ');x=summarize(json.loads(raw))|{'dual_readout_sha256':sha256(raw).hexdigest()};v=json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'
    with out.open('xb') as f:f.write(v)
    print(sha256(v).hexdigest(),x['status'])
