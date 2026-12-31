"""Design-only candidate: earlier concealed lag-agreement switch.

No world, coordinates, life, observer or scientific result. Fixed lengths
12+18+18; both replicate offsets balance lag3 contrasts around 1/2.
Only prior exact full schedules are excluded, not selected by outcomes.
"""
import collections, functools, hashlib, itertools, json, pathlib, sys
LENGTHS=(12,18,18)
BLOCKS=('primary','technical-repeat')
ROOTS=('compact3x2','compact4x2')
ALTERNATIVES=('persistent-alternative','intermittent-alternative')
PROFILES={'steady-low':'LLL','steady-high':'HHH','low-to-high':'LHH','high-to-low':'HLL'}
DOMAIN='i3-early-agreement-matched-design-candidate-v1'
HORIZON=48
REPLICATES=2
def need(ok,msg):
    if not ok: raise ValueError(msg)
def canon(v):return json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'
def h(v):return hashlib.sha256(v).hexdigest()
def rank(label,v):return hashlib.sha256((DOMAIN+'/'+label+'/'+str(v)).encode()).digest()
def agreement(v,g):return sum(a==b for a,b in zip(v,v[g:]))
def contrast(n,rep):
    need(type(rep) is int and rep in (0,1) and n in (12,18),'fixed block and replicate')
    return (2+rep,(6 if n==12 else 12)+rep)
@functools.lru_cache(None)
def templates(n,rep):
    lo,hi=contrast(n,rep)
    groups=collections.defaultdict(lambda:[[],[]])
    for comb in itertools.combinations(range(n),n//2):
        wet=set(comb);v=tuple(int(i in wet) for i in range(n));q=agreement(v,3)
        if q not in (lo,hi):continue
        key=(v[:3],v[-3:],agreement(v,1),agreement(v,2))
        groups[key][q==hi].append(v)
    out=tuple(sorted((l,u) for lows,highs in groups.values() for l in lows for u in highs))
    need(len(out)=={(12,0):12,(12,1):12,(18,0):16,(18,1):20}[(n,rep)],'exact structural pool')
    return out
def phase(capture):
    need(type(capture) is int and 1<=capture<=48,'capture identity')
    return 1 if capture<=12 else 2 if capture<=30 else 3
def variants(label,rep,nonce):
    lows=[];highs=[];meta=[]
    for j,n in enumerate(LENGTHS):
        l,u=min(templates(n,rep),key=lambda v:(rank(f'{label}/attempt{nonce}/segment{j}',v),v))
        lo,hi=contrast(n,rep)
        need(len(l)==len(u)==n and sum(l)==sum(u)==n//2 and l[:3]==u[:3] and l[-3:]==u[-3:] and agreement(l,1)==agreement(u,1) and agreement(l,2)==agreement(u,2) and (agreement(l,3),agreement(u,3))==(lo,hi),'segment contrast')
        lows.append(l);highs.append(u)
        meta.append({'phase':j+1,'length':n,'lag1':agreement(l,1),'lag2':agreement(l,2),'low_lag3':lo,'high_lag3':hi})
    profiles={name:tuple(v for j,ch in enumerate(code) for v in (lows if ch=='L' else highs)[j]) for name,code in PROFILES.items()}
    need(len(set(profiles.values()))==4 and all(len(v)==48 and sum(v)==24 for v in profiles.values()),'unique balanced profile roster')
    need(len({(agreement(v,1),agreement(v,2)) for v in profiles.values()})==1,'whole-profile short lag parity')
    # Explicit cross-boundary lag3 identity; within-block differences only.
    for boundary in (12,30):
        for lag in (1,2,3):
            edges={tuple(v[i]==v[i+lag] for i in range(boundary-lag,boundary)) for v in profiles.values()}
            need(len(edges)==1,'identical cross-boundary agreements')
    return profiles,meta
def prior_roster(old25,old26):
    need(old25['schema']=='i3-planned-arrival-lag-three-matched-design-preview/v1' and len(old25['cells'])==32,'prior25 scope')
    need(old26['schema']=='i3-lag-agreement-matched-schedule-preview/v1' and len(old26['cells'])==16,'prior26 scope')
    p25={tuple(c[k]) for c in old25['cells'] for k in ('origin_low_capture_bits','origin_high_capture_bits')}
    p26={tuple(v) for c in old26['cells'] for v in c['origin_profiles'].values()}
    need(len(p25)==39 and len(p26)==64 and not p25&p26,'prior full-pattern roster')
    return p25|p26
def build(old25,old26):
    used=prior_roster(old25,old26);out=[]
    for b,r,a,rep in itertools.product(BLOCKS,ROOTS,ALTERNATIVES,range(2)):
        label=f'{b}/{r}/{a}/r{rep}'
        for nonce in range(256):
            v,meta=variants(label,rep,nonce)
            if not set(v.values())&used:break
        else:raise ValueError('unique prior-excluded profiles unavailable')
        used.update(v.values())
        alt=[]
        for j,n in enumerate(LENGTHS):
            if a==ALTERNATIVES[0]:alt.extend([1]*n)
            else:
                wet=set(sorted(range(n),key=lambda x:(rank(f'{label}/alt/{j}',x),x))[:n//2]);alt.extend(int(x in wet) for x in range(n))
        out.append({'block':b,'root':r,'alternative':a,'replicate':rep,'selection_nonce':nonce,'origin_profiles':{k:list(vv) for k,vv in v.items()},'alternative_capture_bits':alt,'segments':meta,'switch_after_capture':12,'profile_codes':PROFILES,'cross_boundary_match_short_lags':True,'cross_boundary_match_lag3':True})
    need(len(out)==16 and len(used)==167,'exact 64 new full profiles')
    return {'schema':'i3-early-lag-agreement-matched-schedule-preview/v1','status':'DESIGN_ONLY_NO_ALLOCATION_NO_NATIVE','old25_design_sha256':h(canon(old25)),'old26_design_sha256':h(canon(old26)),'old_unique_origin_profiles':103,'new_unique_origin_profiles':64,'semantic_contexts':16,'prospective_truth_control_pairs':64,'prospective_lives':128,'horizon':48,'segment_lengths':list(LENGTHS),'profiles':PROFILES,'cells':out,'scientific_verdict':'NOT_ISSUED'}
def verify(p,old25,old26):
    need(p==build(old25,old26),'deterministic full design mismatch')
    return {'profiles':p['new_unique_origin_profiles'],'contexts':p['semantic_contexts'],'prior_full_patterns':103,'switch_after_capture':12,'segment_lengths':list(LENGTHS),'freshness':'NOT_ESTABLISHED_FULL_HISTORY_AND_PAYLOAD_SCAN_REQUIRED'}

@functools.lru_cache(None)
def design():
    from tools.i3_origin_marginal_lag_three_dev.schedule_structures import design as old25
    from tools.i3_origin_marginal_lag_agreement_dev.schedule_structures import design as old26
    a,b=old25(),old26()
    need(h(canon(a))=='d2bd2eae7e9ee5e51e513e44b59d4382a5de36300064210a8a42995aca52a734' and h(canon(b))=='26406256c6ba9e0bef03367e9ba230602e699aaa9bda817910ba025eeb47466f','prior exact structural schedules')
    v=build(a,b);need(h(canon(v))=='0b6fc002d264217968169068a9411aad34c578573c3032fb9b3d9de3c6ea34d3','fixed early structural schedule')
    return v
REGIMES=tuple(PROFILES)
def stock_capture_profiles(block,root,alternative,rep):
    need(block in BLOCKS and root in ROOTS and alternative in ALTERNATIVES and type(rep) is int and rep in (0,1),'fixed context')
    rows=[c for c in design()['cells'] if (c['block'],c['root'],c['alternative'],c['replicate'])==(block,root,alternative,rep)]
    need(len(rows)==1,'unique profile context');return rows[0]
