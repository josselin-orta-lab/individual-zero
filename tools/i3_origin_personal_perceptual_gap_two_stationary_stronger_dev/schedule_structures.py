"""Structural-only stronger stationary-direction lag-two positive control.
No outcomes, motor, world allocation or native experiment. Increase only the
later segment contrast from 4/16 vs 12/16 to 3/16 vs 13/16, preserving direction,
balanced prevalence and exact matching of lag one / lag three and boundary bits.
"""
import collections,functools,hashlib,itertools
from tools.i3_origin_personal_perceptual_gap_two_stationary_dev import schedule_structures as prior
DOMAIN='i3-perceptual-gap-two-stationary-stronger-control-design-v1'
LENGTHS=prior.LENGTHS;HORIZON=prior.HORIZON;REPLICATES=prior.REPLICATES;BLOCKS=prior.BLOCKS;ROOTS=prior.ROOTS;ALTERNATIVES=prior.ALTERNATIVES
PROFILES={'steady-strong-low':'LLL','steady-strong-high':'HHH'}
need,canon,h,agreement=prior.need,prior.canon,prior.h,prior.agreement
def rank(label,v):return hashlib.sha256((DOMAIN+'/'+label+'/'+str(v)).encode()).digest()
@functools.lru_cache(None)
def templates(n):
    need(n in (12,18),'length');low,high=(3,7) if n==12 else (3,13)
    groups=collections.defaultdict(lambda:[[],[]])
    for comb in itertools.combinations(range(n),n//2):
        wet=set(comb);v=tuple(int(i in wet) for i in range(n));a=agreement(v,2)
        if a not in (low,high):continue
        groups[(v[:3],v[-3:],agreement(v,1),agreement(v,3))][a==high].append(v)
    out=tuple(sorted((l,u) for lows,highs in groups.values() for l in lows for u in highs))
    need(len(out)=={12:8,18:48}[n],'exact structural pool')
    return out
def prior_roster():
    used=prior.prior_roster();p=prior.design()
    need(h(canon(p))=='70a471ab69f339e5fae66ae07e9074cb14bdc1c756b028e01469c399bdb3598c','exact #33 structural design')
    v={tuple(q) for z in p['cells'] for q in z['origin_profiles'].values()};need(len(v)==64 and not used&v,'#33 structure overlap');used|=v;need(len(used)==551,'prior roster');return used
def variants(label,nonce):
    lows=[];highs=[];meta=[]
    for j,n in enumerate(LENGTHS):
        l,u=min(templates(n),key=lambda q:(rank(f'{label}/attempt{nonce}/segment{j}',q),q));lo,hi=(3,7) if n==12 else (3,13)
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
        out.append({'block':block,'root':root,'alternative':altern,'replicate':rep,'selection_nonce':nonce,'origin_profiles':{k:list(q) for k,q in v.items()},'alternative_capture_bits':alt,'segments':meta,'switch_after_capture':None,'profile_codes':PROFILES})
    need(len(out)==32 and len(used)==615,'new profile roster')
    return {'schema':'i3-perceptual-gap-two-stationary-stronger-control-preview/v1','status':'DESIGN_ONLY_NO_ALLOCATION_NO_NATIVE','scope':'STATIONARY_DIRECTION_STRONGER_LATER_LAG2_CONTRAST_MATCHED_LAG1_LAG3_AND_BOUNDARIES_NO_OUTCOME_SELECTION','prior_unique_origin_profiles':551,'prior_profile_set_sha256':prior_sha,'new_unique_origin_profiles':64,'semantic_contexts':32,'prospective_truth_control_pairs':64,'prospective_lives':128,'horizon':48,'segment_lengths':list(LENGTHS),'profiles':PROFILES,'switch_after_capture':None,'scientific_verdict':'NOT_ISSUED','cells':out}
REGIMES=tuple(PROFILES)
phase=prior.phase
def stock_capture_profiles(block,root,alternative,rep):
    need(block in BLOCKS and root in ROOTS and alternative in ALTERNATIVES and type(rep) is int and rep in range(REPLICATES),'fixed context')
    rows=[c for c in design()['cells'] if (c['block'],c['root'],c['alternative'],c['replicate'])==(block,root,alternative,rep)]
    need(len(rows)==1,'unique profile context');return rows[0]
if __name__=='__main__':print(canon(design()).decode(),end='')
