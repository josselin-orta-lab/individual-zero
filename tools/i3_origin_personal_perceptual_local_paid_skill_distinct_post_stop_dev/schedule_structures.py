"""Structural-only candidate design for a new independent allocation after the interrupted local paid-skill DEV study.

No prior scores, native motor, allocations, coordinates or actual world.
Manipulate marginal prevalence while matching boundary bits and lag1/2/3.
Balanced control is not IID. Select fresh whole origin sequences by fixed
hash, double the semantic context roster uniformly, no selective cell sizing.
"""
import collections,functools,hashlib,itertools
from tools.i3_origin_personal_perceptual_gap_two_retained_paid_dev import schedule_structures as prior
from tools.i3_origin_personal_perceptual_local_paid_skill_dev import schedule_structures as interrupted
DOMAIN='i3-local-paid-skill-distinct-post-stop-structure-preview-v1'
PROFILES={'stable-low-prevalence':'LLL','balanced-prevalence':'NNN','stable-high-prevalence':'HHH','switch-low-high-prevalence':'LHH','switch-high-low-prevalence':'HLL'}
COUNTS={12:(3,6,9),18:(5,9,13)}
LAG2={12:8,18:8}
REPLICATES=8
agreement=prior.agreement
LENGTHS=prior.LENGTHS;HORIZON=prior.HORIZON;BLOCKS=prior.BLOCKS;ROOTS=prior.ROOTS;ALTERNATIVES=prior.ALTERNATIVES
def need(x,msg):
    if not x:raise ValueError(msg)
def rank(label,v):return hashlib.sha256((DOMAIN+'/'+label+'/'+str(v)).encode()).digest()
@functools.lru_cache(None)
def templates(n):
    need(n in COUNTS,'fixed segment')
    groups=collections.defaultdict(lambda:[[],[],[]])
    for j,w in enumerate(COUNTS[n]):
        for c in itertools.combinations(range(n),w):
            a=set(c);b=tuple(int(i in a) for i in range(n))
            if prior.agreement(b,2)!=LAG2[n]:continue
            groups[(b[:3],b[-3:],prior.agreement(b,1),prior.agreement(b,2),prior.agreement(b,3))][j].append(b)
    rows=tuple(sorted((l,m,u) for aa,bb,cc in groups.values() for l in aa for m in bb for u in cc))
    need(len(rows)=={12:2,18:19740}[n],'exact structural triple pool')
    return rows
def prior_roster():
    used=interrupted.prior_roster();p=interrupted.design()
    new={tuple(q) for z in p['cells'] for q in z['origin_profiles'].values()}
    need(len(used)==775 and len(new)==320 and not used&new,'previous #36 consumed structure roster')
    return used|new
def variants(label,nonce):
    by=[];meta=[]
    for j,n in enumerate(prior.LENGTHS):
        pool=templates(n);ix=int.from_bytes(rank(f'{label}/attempt{nonce}/segment{j}',n),'big')%len(pool)
        triple=pool[ix];need(tuple(sum(q) for q in triple)==COUNTS[n],'marginal prevalence')
        need(len({(q[:3],q[-3:],*(prior.agreement(q,l) for l in (1,2,3))) for q in triple})==1 and prior.agreement(triple[0],2)==LAG2[n],'exact lag/boundary parity')
        by.append(dict(zip('LNH',triple)))
        meta.append({'phase':j+1,'length':n,'wet_counts':list(COUNTS[n]),'common_agreements':[prior.agreement(triple[0],l) for l in (1,2,3)]})
    v={k:tuple(q for j,ch in enumerate(code) for q in by[j][ch]) for k,code in PROFILES.items()}
    need(len(set(v.values()))==5 and all(len(q)==48 for q in v.values()),'unique full profiles')
    need(len({tuple(prior.agreement(q,l) for l in (1,2,3)) for q in v.values()})==1,'whole-profile agreements')
    for boundary in (12,30):
        for lag in (1,2,3):need(len({tuple(q[i]==q[i+lag] for i in range(boundary-lag,boundary)) for q in v.values()})==1,'cross-boundary identity')
    return v,meta
@functools.lru_cache(None)
def design():
    used=prior_roster();need(len(used)==1095,'known prior completed and stopped structure roster');pin=hashlib.sha256(prior.canon(sorted(used))).hexdigest();rows=[]
    for block,root,altern,rep in itertools.product(prior.BLOCKS,prior.ROOTS,prior.ALTERNATIVES,range(REPLICATES)):
        label=f'{block}/{root}/{altern}/r{rep}'
        for nonce in range(1024):
            v,m=variants(label,nonce)
            if not set(v.values())&used:break
        else:raise ValueError('fresh profiles unavailable')
        used.update(v.values());alt=[]
        for j,n in enumerate(prior.LENGTHS):
            if altern==prior.ALTERNATIVES[0]:alt.extend([1]*n)
            else:
                wet=set(sorted(range(n),key=lambda i:(rank(f'{label}/alternative/{j}',i),i))[:n//2]);alt.extend(int(i in wet) for i in range(n))
        rows.append({'semantic_context':label,'block':block,'root':root,'alternative':altern,'replicate':rep,'selection_nonce':nonce,'origin_profiles':{k:list(q) for k,q in v.items()},'alternative_capture_bits':alt,'segments':m})
    need(len(rows)==64 and len(used)==1415,'fresh complete prospective structure')
    return {'scope':'LOCAL_STRUCTURE_ONLY_NO_ALLOCATION_NO_COORDINATES_NO_NATIVE','status':'PREVIEW_NO_RESERVATION','scientific_verdict':'NOT_ISSUED','prior_unique_origin_profiles':1095,'prior_profile_set_sha256':pin,'new_unique_origin_profiles':320,'semantic_contexts':64,'hypothetical_pairs':320,'hypothetical_lives':640,'profiles':PROFILES,'horizon':48,'segment_lengths':list(prior.LENGTHS),'replicates':REPLICATES,'cells':rows}
REGIMES=tuple(PROFILES)
phase=prior.phase
def stock_capture_profiles(block,root,alternative,rep):
    need(block in BLOCKS and root in ROOTS and alternative in ALTERNATIVES and type(rep) is int and rep in range(REPLICATES),'fixed context')
    rows=[c for c in design()['cells'] if (c['block'],c['root'],c['alternative'],c['replicate'])==(block,root,alternative,rep)]
    need(len(rows)==1,'unique profile context');return rows[0]
