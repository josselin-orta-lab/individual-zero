"""Design-only candidate: fresh switch coverage design after consumed pre-native stop.
No new allocations/World/lives. Same 12+18+18 and predictor; no steady profiles.
"""
import functools,hashlib,itertools,json,pathlib,sys
from tools.i3_origin_marginal_lag_three_dev.schedule_structures import design as old25
from tools.i3_origin_marginal_lag_agreement_dev.schedule_structures import design as old26
from tools.i3_origin_marginal_early_lag_agreement_dev import schedule_structures as early
from tools.i3_origin_marginal_switch_only_agreement_dev import schedule_structures as old28
LENGTHS=early.LENGTHS;BLOCKS=early.BLOCKS;ROOTS=early.ROOTS;ALTERNATIVES=early.ALTERNATIVES
PROFILES={'low-to-high':'LHH','high-to-low':'HLL'}
REGIMES=tuple(PROFILES);REPLICATES=4;HORIZON=48
DOMAIN='i3-fresh-switch-only-agreement-after-technical-stop-design-v1'
need,canon,h,agreement,phase=early.need,early.canon,early.h,early.agreement,early.phase
def rank(label,v):return hashlib.sha256((DOMAIN+'/'+label+'/'+str(v)).encode()).digest()
def prior_roster(a,b,c,d):
    prior=early.prior_roster(a,b)
    need(c['schema']=='i3-early-lag-agreement-matched-schedule-preview/v1' and len(c['cells'])==16,'prior27 scope')
    third={tuple(v) for z in c['cells'] for v in z['origin_profiles'].values()}
    need(len(third)==64 and not prior&third,'prior27 full patterns');prior|=third
    need(d['schema']=='i3-switch-only-agreement-coverage-preview/v1' and len(d['cells'])==32,'consumed #28 design scope')
    fourth={tuple(v) for z in d['cells'] for v in z['origin_profiles'].values()}
    need(len(fourth)==64 and not prior&fourth,'prior #28 consumed full patterns')
    return prior|fourth
def build(a,b,c,d):
    used=prior_roster(a,b,c,d);out=[]
    for block,root,alternative,rep in itertools.product(BLOCKS,ROOTS,ALTERNATIVES,range(REPLICATES)):
        offset=rep%2;label=f'{block}/{root}/{alternative}/r{rep}'
        for nonce in range(256):
            v,meta=early.variants(DOMAIN+'/'+label,offset,nonce)
            actual={k:v[k] for k in PROFILES}
            if not set(actual.values())&used:break
        else:raise ValueError('unique prior-excluded switch profiles unavailable')
        need(len(set(actual.values()))==2 and all(len(w)==48 and sum(w)==24 for w in actual.values()),'paired profiles')
        need(len({(agreement(w,1),agreement(w,2)) for w in actual.values()})==1,'whole profile short-lag identity')
        for boundary in (12,30):
            for lag in (1,2,3):
                need(len({tuple(w[i]==w[i+lag] for i in range(boundary-lag,boundary)) for w in actual.values()})==1,'cross-boundary paired identity')
        used.update(actual.values());alt=[]
        for j,n in enumerate(LENGTHS):
            if alternative==ALTERNATIVES[0]:alt.extend([1]*n)
            else:
                wet=set(sorted(range(n),key=lambda x:(rank(f'{label}/alternative/{j}',x),x))[:n//2]);alt.extend(int(x in wet) for x in range(n))
        out.append({'block':block,'root':root,'alternative':alternative,'replicate':rep,'contrast_offset':offset,'selection_nonce':nonce,'origin_profiles':{k:list(w) for k,w in actual.items()},'alternative_capture_bits':alt,'segments':meta,'switch_after_capture':12,'profile_codes':PROFILES,'cross_boundary_match_short_lags':True,'cross_boundary_match_lag3':True})
    need(len(out)==32 and len(used)==295,'exact coverage-focused full profile roster')
    return {'schema':'i3-fresh-switch-only-agreement-after-technical-stop-preview/v1','status':'DESIGN_ONLY_NO_ALLOCATION_NO_NATIVE','old25_design_sha256':h(canon(a)),'old26_design_sha256':h(canon(b)),'old27_design_sha256':h(canon(c)),'old28_consumed_design_sha256':h(canon(d)),'old_unique_origin_profiles':231,'new_unique_origin_profiles':64,'semantic_contexts':32,'prospective_truth_control_pairs':64,'prospective_lives':128,'assigned_strata':16,'assigned_pairs_per_primary_block_direction':16,'horizon':48,'segment_lengths':list(LENGTHS),'profiles':PROFILES,'cells':out,'scientific_verdict':'NOT_ISSUED'}
@functools.lru_cache(None)
def design():
    a,b,c=old25(),old26(),early.design();need(h(canon(a))=='d2bd2eae7e9ee5e51e513e44b59d4382a5de36300064210a8a42995aca52a734' and h(canon(b))=='26406256c6ba9e0bef03367e9ba230602e699aaa9bda817910ba025eeb47466f' and h(canon(c))=='0b6fc002d264217968169068a9411aad34c578573c3032fb9b3d9de3c6ea34d3','exact old structural rosters')
    d=old28.design();need(h(canon(d))=='e544da73b1e950a796b493898959854cba433ffec3922a4d53dcf77a70fd08c2','frozen consumed #28 structure');return build(a,b,c,d)
def stock_capture_profiles(block,root,alternative,rep):
    need(block in BLOCKS and root in ROOTS and alternative in ALTERNATIVES and type(rep) is int and 0<=rep<REPLICATES,'fixed context')
    rows=[c for c in design()['cells'] if (c['block'],c['root'],c['alternative'],c['replicate'])==(block,root,alternative,rep)]
    need(len(rows)==1,'unique profile context');return rows[0]
