"""Diagnostic of failed recency cells: fixed equal-pair decomposition, no fitting or new gate."""
import hashlib,json,sys
from fractions import Fraction as F
from collections import defaultdict
from pathlib import Path
C=F(1,2)
def mean(xs):
    xs=list(xs);return sum(xs,F(0))/len(xs) if xs else None
def scalar(x):
    return None if x is None else {'exact':str(x),'decimal':float(x)}
def need(x,m):
    if not x:raise ValueError(m)
def stats(rows):
    need(rows,'empty pair')
    ds=[];align=[];full=[];native=[];old=[];support=[];source=[]
    for r in rows:
        need(type(r['label']) is bool and type(r['source_truth_external']) is bool and type(r['prediction']['subjective_bit']) is bool,'label types')
        y=F(int(r['label']));p=F(r['prediction']['p']);q=F(r['full_agreement']);n=F(str(r['native_reference']));o=F(r['oldest_disjoint'])
        need(all(0<=x<=1 for x in (p,q,n,o)),'probability')
        d=p-C;ds.append(d*d);align.append(d*(2*y-1));full.append((q-y)**2);native.append((n-y)**2);old.append((o-y)**2)
        support.append(r['prediction']['support']);source.append(r['prediction']['subjective_bit']==r['source_truth_external'])
    disp=mean(ds);a=mean(align);mse=F(1,4)+disp-a
    return {'labels':len(rows),'positive_sign':sum(x>0 for x in align),'negative_sign':sum(x<0 for x in align),'ties':sum(x==0 for x in align),'source_truth_matches':sum(source),'support_counts':{str(k):support.count(k) for k in sorted(set(support))},'dispersion':disp,'alignment':a,'newest_mse':mse,'full_mse':mean(full),'native_mse':mean(native),'oldest_mse':mean(old)}
def cell(rows):
    g=defaultdict(list)
    for r in rows:g[r['pair']].append(r)
    p={k:stats(rs) for k,rs in sorted(g.items())};need(len(p)>=2,'at least two pairs')
    keys=('dispersion','alignment','newest_mse','full_mse','native_mse','oldest_mse')
    avg={k:mean(x[k] for x in p.values()) for k in keys};row=stats(rows)
    loo={k:mean(v['newest_mse']-F(1,4) for j,v in p.items() if j!=k) for k in p}
    f=lambda x:{k:(scalar(v) if isinstance(v,F) else v) for k,v in x.items()}
    return {'labels':len(rows),'pairs':len(p),'row_weighted':f(row),'equal_pair':f(avg),'pairs_above_constant':sum(v['newest_mse']>F(1,4) for v in p.values()),'pairs_below_constant':sum(v['newest_mse']<F(1,4) for v in p.values()),'pairs_equal_constant':sum(v['newest_mse']==F(1,4) for v in p.values()),'pair_rows':[{'pair':k,**f(v)} for k,v in p.items()],'leave_one_pair_out_delta_vs_constant':{'min':scalar(min(loo.values())),'max':scalar(max(loo.values())),'negative_count':sum(x<0 for x in loo.values()),'positive_count':sum(x>0 for x in loo.values()),'zero_count':sum(x==0 for x in loo.values())}}
def audit(obj):
    need(obj['schema']=='i3-fresh-switch-newest-two-disjoint-agreement-prospective-readout/v1' and obj['scientific_verdict']=='NOT_ISSUED','scope')
    rows=[r for r in obj['rows'] if r['gap']==3 and r['same_segment'] is True and r['post_switch_both'] is True]
    need(len(rows)==obj['overall_primary_descriptive_not_gate']['labels'],'primary count')
    result=[]
    for c in obj['cells']:
        rows_c=[r for r in rows if (r['block'],r['profile'])==(c['block'],c['profile'])]
        z=cell(rows_c);w=c['switch_post_both_primary'];need(z['labels']==w['labels'] and z['pairs']==w['pairs'],'cell roster')
        for k,r in [('newest_mse','agreement'),('full_mse','full_agreement'),('native_mse','native_reference'),('oldest_mse','oldest_disjoint')]:
            need(F(z['equal_pair'][k]['exact'])==F(w['equal_pair_mse'][r]['exact']),'paired arithmetic mismatch '+k)
        result.append({'block':c['block'],'profile':c['profile'],**z})
    need(len(result)==4 and sum(z['labels'] for z in result)==len(rows),'four cell count')
    return {'schema':'i3-fresh-switch-pair-alignment-diagnostic/v1','scope':'POSTHOC_PAIR_WEIGHT_AND_ALIGNMENT_NO_MODEL_SELECTION_NO_CAUSAL_EFFECT','scientific_verdict':'NOT_ISSUED','cells':result}
if __name__=='__main__':
    source,out,pin=sys.argv[1:];raw=Path(source).read_bytes();need(hashlib.sha256(raw).hexdigest()==pin,'source digest')
    obj=json.loads(raw);v=audit(obj);v['source_sha256']=pin
    b=json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()+b'\n'
    with Path(out).open('xb') as f:f.write(b)
    print(hashlib.sha256(b).hexdigest())
