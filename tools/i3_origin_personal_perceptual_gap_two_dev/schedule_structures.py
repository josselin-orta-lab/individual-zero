"""Structural-only prospective gap-two signal contrast for perceptual return.
No World, Life, seed allocation, reservation, or exposure. Match lag1/lag3,
marginal stock and first/last3 bits; only contrast lag2 within each phase.
"""
import collections,functools,hashlib,itertools,json,sys
from tools.i3_origin_personal_perceptual_feedback_dev import schedule_structures as last
DOMAIN='i3-perceptual-gap-two-matched-signal-control-design-v1'
LENGTHS=(12,18,18);HORIZON=48;REPLICATES=4
BLOCKS=last.BLOCKS;ROOTS=last.ROOTS;ALTERNATIVES=last.ALTERNATIVES
PROFILES={'low-to-high':'LHH','high-to-low':'HLL'}
def need(x,msg):
    if not x:raise ValueError(msg)
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'
def h(x):return hashlib.sha256(x).hexdigest()
def rank(label,v):return hashlib.sha256((DOMAIN+'/'+label+'/'+str(v)).encode()).digest()
def agreement(v,g):return sum(a==b for a,b in zip(v,v[g:]))
@functools.lru_cache(None)
def templates(n):
    need(n in (12,18),'length');low,high=(3,7) if n==12 else (4,12)
    groups=collections.defaultdict(lambda:[[],[]])
    for comb in itertools.combinations(range(n),n//2):
        wet=set(comb);v=tuple(int(i in wet) for i in range(n));a=agreement(v,2)
        if a not in (low,high):continue
        groups[(v[:3],v[-3:],agreement(v,1),agreement(v,3))][a==high].append(v)
    out=tuple(sorted((l,u) for lows,highs in groups.values() for l in lows for u in highs))
    need(len(out)=={12:8,18:936}[n],'exact structural pool')
    return out
def prior_roster():
    prior=last.prior;early=last.early
    a,b,c,d,e=prior.old25(),prior.old26(),early.design(),prior.old28.design(),prior.design()
    used=prior.prior_roster(a,b,c,d)
    for count,x in ((295,e),(359,last.feedback.design()),(423,last.design())):
        v={tuple(q) for z in x['cells'] for q in z['origin_profiles'].values()};need(len(v)==64 and not used&v,'prior profiles overlap')
        used|=v;need(len(used)==count,'prior roster count')
    return used
def variants(label,nonce):
    lows=[];highs=[];meta=[]
    for j,n in enumerate(LENGTHS):
        l,u=min(templates(n),key=lambda q:(rank(f'{label}/attempt{nonce}/segment{j}',q),q))
        lo,hi=(3,7) if n==12 else (4,12)
        need(len(l)==len(u)==n and sum(l)==sum(u)==n//2 and l[:3]==u[:3] and l[-3:]==u[-3:] and agreement(l,1)==agreement(u,1) and agreement(l,3)==agreement(u,3) and (agreement(l,2),agreement(u,2))==(lo,hi),'segment contrast')
        lows.append(l);highs.append(u);meta.append({'phase':j+1,'length':n,'lag1':agreement(l,1),'low_lag2':lo,'high_lag2':hi,'lag3':agreement(l,3)})
    v={k:tuple(q for j,ch in enumerate(code) for q in (lows if ch=='L' else highs)[j]) for k,code in PROFILES.items()}
    need(len(set(v.values()))==2 and all(len(q)==HORIZON and sum(q)==24 for q in v.values()),'paired profiles')
    need(len({(agreement(q,1),agreement(q,3)) for q in v.values()})==1,'whole-profile lag1/3 parity')
    for boundary in (12,30):
        for lag in (1,2,3):need(len({tuple(q[i]==q[i+lag] for i in range(boundary-lag,boundary)) for q in v.values()})==1,'cross-boundary identity')
    return v,meta
@functools.lru_cache(None)
def design():
    used=prior_roster();out=[];prior_sha=h(canon(sorted(used)))
    for block,root,altern,rep in itertools.product(BLOCKS,ROOTS,ALTERNATIVES,range(REPLICATES)):
        label=f'{block}/{root}/{altern}/r{rep}'
        for nonce in range(256):
            v,meta=variants(label,nonce)
            if not set(v.values())&used:break
        else:raise ValueError('fresh profiles unavailable')
        used.update(v.values());alt=[]
        for j,n in enumerate(LENGTHS):
            if altern==ALTERNATIVES[0]:alt.extend([1]*n)
            else:
                wet=set(sorted(range(n),key=lambda i:(rank(f'{label}/alternative/{j}',i),i))[:n//2]);alt.extend(int(i in wet) for i in range(n))
        out.append({'block':block,'root':root,'alternative':altern,'replicate':rep,'selection_nonce':nonce,'origin_profiles':{k:list(q) for k,q in v.items()},'alternative_capture_bits':alt,'segments':meta,'switch_after_capture':12,'profile_codes':PROFILES})
    need(len(out)==32 and len(used)==487,'new profile roster')
    return {'schema':'i3-perceptual-gap-two-matched-signal-control-preview/v1','status':'DESIGN_ONLY_NO_ALLOCATION_NO_NATIVE','scope':'BALANCED_LAG2_CONTRAST_MATCHED_LAG1_LAG3_AND_BOUNDARIES_NO_OUTCOME_SELECTION','prior_unique_origin_profiles':423,'prior_profile_set_sha256':prior_sha,'new_unique_origin_profiles':64,'semantic_contexts':32,'prospective_truth_control_pairs':64,'prospective_lives':128,'horizon':48,'segment_lengths':list(LENGTHS),'profiles':PROFILES,'cells':out,'scientific_verdict':'NOT_ISSUED'}
REGIMES=tuple(PROFILES)
phase=last.phase
def stock_capture_profiles(block,root,alternative,rep):
    need(block in BLOCKS and root in ROOTS and alternative in ALTERNATIVES and type(rep) is int and rep in range(REPLICATES),'fixed context')
    rows=[c for c in design()['cells'] if (c['block'],c['root'],c['alternative'],c['replicate'])==(block,root,alternative,rep)]
    need(len(rows)==1,'unique profile context');return rows[0]
if __name__=='__main__':print(canon(design()).decode(),end='')
