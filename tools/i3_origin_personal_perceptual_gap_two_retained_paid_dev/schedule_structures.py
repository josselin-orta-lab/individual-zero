"""Local structural-only five-profile control design, no allocation or motor.
The 18-capture strong 3/8/13 triple is impossible under matched boundaries,
lag1 and lag3. Use the supported 4/8/12 triple for all later segments;
retain 3/5/7 for the initial 12. This is chosen by structural feasibility,
not outcomes. The neutral pattern has balanced prevalence and lag2 count,
not probabilistic independence of the full world or selected histories.
"""
import collections,functools,hashlib,itertools
from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev import schedule_structures as prior
DOMAIN='i3-gap-two-retention-matched-neutral-development-structure-preview-v1'
LENGTHS=prior.LENGTHS;HORIZON=prior.HORIZON;REPLICATES=prior.REPLICATES;BLOCKS=prior.BLOCKS;ROOTS=prior.ROOTS;ALTERNATIVES=prior.ALTERNATIVES
PROFILES={'stable-low':'LLL','balanced-lag2-neutral':'NNN','stable-high':'HHH','switch-low-high':'LHH','switch-high-low':'HLL'}
need,canon,h,agreement=prior.need,prior.canon,prior.h,prior.agreement
def rank(label,value):return hashlib.sha256((DOMAIN+'/'+label+'/'+str(value)).encode()).digest()
@functools.lru_cache(None)
def templates(n):
    need(n in (12,18),'segment length');rates=(3,5,7) if n==12 else (4,8,12)
    groups=collections.defaultdict(lambda:[[],[],[]])
    for cmb in itertools.combinations(range(n),n//2):
        wet=set(cmb);b=tuple(int(i in wet) for i in range(n));a=agreement(b,2)
        if a in rates:groups[(b[:3],b[-3:],agreement(b,1),agreement(b,3))][rates.index(a)].append(b)
    out=tuple(sorted((l,m,u) for lows,mids,ups in groups.values() for l in lows for m in mids for u in ups));need(len(out)=={12:8,18:43776}[n],'exact structural triple pool');return out

def prior_roster():
    used=prior.prior_roster();p=prior.design();new={tuple(q) for z in p['cells'] for q in z['origin_profiles'].values()};need(len(new)==64 and not used&new,'prior strongest overlap');used|=new;need(len(used)==615,'reviewed structural roster');return used

def variants(label,nonce):
    by=[];meta=[]
    for j,n in enumerate(LENGTHS):
        pool=templates(n);ix=int.from_bytes(rank(f'{label}/attempt{nonce}/segment{j}',n),'big')%len(pool);l,m,u=pool[ix];rates=(3,5,7) if n==12 else (4,8,12)
        need(all(len(x)==n and sum(x)==n//2 for x in (l,m,u)) and len({(x[:3],x[-3:],agreement(x,1),agreement(x,3)) for x in (l,m,u)})==1 and tuple(agreement(x,2) for x in (l,m,u))==rates,'matched structural triple')
        by.append(dict(zip('LNH',(l,m,u))));meta.append({'phase':j+1,'length':n,'lag1':agreement(l,1),'low_lag2':rates[0],'neutral_lag2':rates[1],'high_lag2':rates[2],'lag3':agreement(l,3)})
    v={k:tuple(q for j,ch in enumerate(code) for q in by[j][ch]) for k,code in PROFILES.items()}
    need(len(set(v.values()))==5 and all(len(q)==HORIZON and sum(q)==24 for q in v.values()),'unique balanced profiles')
    need(len({(agreement(q,1),agreement(q,3)) for q in v.values()})==1,'whole-profile lag1/3 parity')
    for boundary in (12,30):
        for lag in (1,2,3):need(len({tuple(q[i]==q[i+lag] for i in range(boundary-lag,boundary)) for q in v.values()})==1,'cross-boundary identity')
    return v,meta

@functools.lru_cache(None)
def design():
    used=prior_roster();prior_pin=h(canon(sorted(used)));out=[]
    for block,root,altern,rep in itertools.product(prior.BLOCKS,prior.ROOTS,prior.ALTERNATIVES,range(prior.REPLICATES)):
        label=f'{block}/{root}/{altern}/r{rep}'
        for nonce in range(256):
            v,m=variants(label,nonce)
            if not set(v.values())&used:break
        else:raise ValueError('fresh profiles unavailable')
        used.update(v.values());alt=[]
        for j,n in enumerate(LENGTHS):
            if altern==ALTERNATIVES[0]:alt.extend([1]*n)
            else:
                wet=set(sorted(range(n),key=lambda i:(rank(f'{label}/alternative/{j}',i),i))[:n//2]);alt.extend(int(i in wet) for i in range(n))
        out.append({'semantic_context':label,'block':block,'root':root,'alternative':altern,'replicate':rep,'selection_nonce':nonce,'origin_profiles':{k:list(q) for k,q in v.items()},'alternative_capture_bits':alt,'segments':m})
    need(len(out)==32 and len(used)==775,'exact prospective structural roster')
    return {'scope':'LOCAL_STRUCTURE_ONLY_NO_COORDINATES_RESERVATIONS_NO_NATIVE','status':'PREVIEW_NO_ALLOCATION','scientific_verdict':'NOT_ISSUED','prior_unique_origin_profiles':615,'prior_profile_set_sha256':prior_pin,'new_unique_origin_profiles':160,'semantic_contexts':32,'hypothetical_pairs':160,'hypothetical_lives':320,'profiles':PROFILES,'horizon':HORIZON,'cells':out}
REGIMES=tuple(PROFILES)
phase=prior.phase
def stock_capture_profiles(block,root,alternative,rep):
    need(block in BLOCKS and root in ROOTS and alternative in ALTERNATIVES and type(rep) is int and rep in range(REPLICATES),'fixed context')
    rows=[c for c in design()['cells'] if (c['block'],c['root'],c['alternative'],c['replicate'])==(block,root,alternative,rep)]
    need(len(rows)==1,'unique profile context');return rows[0]
