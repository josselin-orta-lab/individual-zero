"""Prospective comparison contract, synthetic fixture only; no native scoring.
One factual label row per occurrence. Abstention and unavailable label are
separate. Equal-pair MSE on each predictor's support, and exact common set.
No pooled efficacy gate, no activation, no scientific verdict.
"""
from fractions import Fraction as F
from collections import defaultdict
from .retention_counter import need
PROFILES=('stable-low','balanced-lag2-neutral','stable-high','switch-low-high','switch-high-low')
BLOCKS=('primary','technical-repeat')
LABELS=('external_bit','personal_bit')
KEYS={'pair','block','profile','issue_tick','external_bit','personal_bit','retained','recent','native'}
def fmt(v):return None if v is None else str(v)
def mean(a):return sum(a,F(0))/len(a) if a else None
def risk(rows,label,methods):
    pairs=defaultdict(list)
    for r in rows:pairs[r['pair']].append(r)
    def err(r,k):return ((F(1,2) if k=='constant' else r[k])-int(r[label]))**2
    return {'rows':len(rows),'pairs':len(pairs),'engineering_coverage':len(rows)>=8 and len(pairs)>=4,'equal_pair_mse':{k:fmt(mean([mean([err(r,k) for r in group]) for group in pairs.values()])) for k in methods}}
def compare(rows):
    need(type(rows) is list,'row type');seen=set();pair_context={}
    for r in rows:
        need(type(r) is dict and set(r)==KEYS and type(r['pair']) is str and r['pair'] and r['block'] in BLOCKS and r['profile'] in PROFILES and type(r['issue_tick']) is int and r['issue_tick']>=1,'row identity')
        key=(r['pair'],r['issue_tick']);need(key not in seen,'duplicate occurrence');seen.add(key)
        context=(r['block'],r['profile']);need(pair_context.setdefault(r['pair'],context)==context,'pair context drift')
        need(all(r[k] is None or type(r[k]) is bool for k in LABELS),'typed labels')
        need(type(r['native']) is F and 0<=r['native']<=1 and all(r[k] is None or (type(r[k]) is F and 0<=r[k]<=1) for k in ('retained','recent')),'probability shape')
        # Retention summarizes all paid history, and recent candidates require
        # at least two edges in a strict subset. Recent support cannot exceed retained.
        need(r['recent'] is None or r['retained'] is not None,'recent support impossible beyond retained history')
    out=[]
    for b in BLOCKS:
        for p in PROFILES:
            cell=[r for r in rows if (r['block'],r['profile'])==(b,p)];labels={}
            for k in LABELS:
                observed=[r for r in cell if r[k] is not None];a=[r for r in observed if r['retained'] is not None];c=[r for r in observed if r['recent'] is not None];both=[r for r in a if r['recent'] is not None]
                labels[k]={'issued':len(cell),'label_available':len(observed),'label_unavailable':len(cell)-len(observed),'retained_abstained_with_label':len(observed)-len(a),'recent_abstained_with_label':len(observed)-len(c),'retained_only_with_label':len(a)-len(both),'retained_support':risk(a,k,('retained','native','constant')),'recent_support':risk(c,k,('recent','native','constant')),'common_support':risk(both,k,('retained','recent','native','constant'))}
            out.append({'block':b,'profile':p,**labels})
    return {'scope':'PROSPECTIVE_EQUAL_PAIR_COMPARISON_CONTRACT_ONLY_NO_NATIVE_OR_CAUSAL_CLAIM','scientific_verdict':'NOT_ISSUED','activation':'NOT_AUTHORIZED','cells':out}
