"""Design-only lag-three positive/negative control at equal prevalence.
No life/genome/World constructor, no coordinate allocation, no native exposure.
The two stock patterns match *assigned* predecision capture marginals per
16-capture block, both short lag agreement counts and all three boundary bits.
"""
from itertools import combinations
from functools import lru_cache
from collections import defaultdict
from hashlib import sha256
import json,sys
BLOCKS=('primary','technical-repeat')
ROOTS=('compact3x2','compact4x2')
ALTERNATIVES=('persistent-alternative','intermittent-alternative')
REGIMES=('lag3-low','lag3-high')
HORIZON=48
REPLICATES=4
def need(ok,msg):
    if not ok:raise ValueError(msg)
def agreement(bits,k):return sum(a==b for a,b in zip(bits,bits[k:]))
def complement(bits):return tuple(1-x for x in bits)
def hash_rank(label,pattern):return sha256((label+'/'+''.join(map(str,pattern))).encode()).digest()
@lru_cache(None)
def templates():
    groups=defaultdict(list)
    for indices in combinations(range(16),8):
        s=set(indices);b=tuple(int(i in s) for i in range(16))
        key=(b[:3],b[-3:],agreement(b,1),agreement(b,2))
        groups[key].append((agreement(b,3),b))
    # Pure structural rule decided before native data: all maximal contrast
    # classes with endpoints 3/13 and 11/13, one representative of each complement class. Retain all
    # admissible low/high patterns in each key, not a result-driven choice.
    maxdiff=max(max(v for v,_ in rows)-min(v for v,_ in rows) for rows in groups.values())
    chosen=[]
    for key,rows in sorted(groups.items()):
        lo=min(v for v,_ in rows);hi=max(v for v,_ in rows)
        if hi-lo!=maxdiff or key[0][0]!=0 or (lo,hi)!=(3,11):continue
        chosen.append((key,tuple(sorted(p for v,p in rows if v==lo)),tuple(sorted(p for v,p in rows if v==hi))))
    need(maxdiff==8 and len(chosen)==4,'maximal contrast class roster')
    return tuple(chosen)
def stock_capture_pair(block,root,alternative,rep):
    need(block in BLOCKS and root in ROOTS and alternative in ALTERNATIVES and type(rep) is int and 0<=rep<REPLICATES,'fixed context')
    bi=BLOCKS.index(block);ri=ROOTS.index(root);ei=ALTERNATIVES.index(alternative)
    low=[];high=[];alt=[];meta=[]
    label=f'lag-three-design-v1/{block}/{root}/{alternative}/r{rep}'
    for segment in range(3):
        idx=(rep+segment+ri+ei)%4;key,ls,hs=templates()[idx];flip=(bi+rep+segment)%2
        l=min(ls,key=lambda p:(hash_rank(label+f'/segment{segment}/low',p),p));h=min(hs,key=lambda p:(hash_rank(label+f'/segment{segment}/high',p),p))
        if flip:l,h=complement(l),complement(h)
        need(sum(l)==sum(h)==8 and l[:3]==h[:3] and l[-3:]==h[-3:] and agreement(l,1)==agreement(h,1) and agreement(l,2)==agreement(h,2) and (agreement(l,3),agreement(h,3))==(3,11),'segment identity')
        low.extend(l);high.extend(h)
        if ei==0:alt.extend([1]*16)
        else:
            ranked=sorted(range(16),key=lambda j:(sha256(f'{label}/alternative/{segment}/{j}'.encode()).digest(),j));wet=set(ranked[:8]);alt.extend(int(j in wet) for j in range(16))
        meta.append({'segment':segment,'template_class':idx,'complement':bool(flip),'low_lag1':agreement(l,1),'low_lag2':agreement(l,2),'low_lag3':3,'high_lag3':11})
    need(len(low)==len(high)==len(alt)==48 and sum(low)==sum(high)==24,'capture roster')
    need(agreement(low,1)==agreement(high,1) and agreement(low,2)==agreement(high,2) and agreement(high,3)-agreement(low,3)==24,'full horizon matching/contrast')
    # World changes at the end of each motor tick. stock[0:48] are the
    # predecision capture bits; stock[48] is not a T48 capture. Use the same
    # post-horizon bit, taken from the shared last capture, not counted.
    return {'block':block,'root':root,'alternative':alternative,'replicate':rep,
            'origin_low_capture_bits':low,'origin_high_capture_bits':high,'alternative_capture_bits':alt,
            'origin_low_world_stock':low+[low[-1]],'origin_high_world_stock':high+[high[-1]],'alternative_world_stock':alt+[alt[-1]],
            'lag1_agreement':agreement(low,1),'lag2_agreement':agreement(low,2),'low_lag3_agreement':agreement(low,3),'high_lag3_agreement':agreement(high,3),'segments':meta}
def design():
    cells=[stock_capture_pair(b,r,a,rep) for b in BLOCKS for r in ROOTS for a in ALTERNATIVES for rep in range(REPLICATES)]
    need(len(cells)==32,'schedule context count')
    return {'schema':'i3-planned-arrival-lag-three-matched-design-preview/v1','status':'DESIGN_ONLY_NO_COORDINATE_ALLOCATION_NO_NATIVE','schedule_contexts':32,'proposed_world_regimes':64,'proposed_truth_control_pairs':64,'proposed_lives':128,'horizon':48,'lag3_agreement_ranges':{'low':[min(c['low_lag3_agreement'] for c in cells),max(c['low_lag3_agreement'] for c in cells)],'high':[min(c['high_lag3_agreement'] for c in cells),max(c['high_lag3_agreement'] for c in cells)]},'same_lag1_lag2_marginal_every_context':True,'cells':cells,'scientific_verdict':'NOT_ISSUED'}
if __name__=='__main__':
    from pathlib import Path
    raw=json.dumps(design(),sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'
    with Path(sys.argv[1]).open('xb') as f:f.write(raw)
    print(sha256(raw).hexdigest(),design()['lag3_agreement_ranges'])
