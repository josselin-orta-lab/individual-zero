"""Fresh design-only switch patterns for nominal perceptual-opportunity feedback engineering.
No World, Life, allocation, reservation, launch or scientific verdict.
"""
import functools,hashlib,itertools,json,sys
from tools.i3_origin_marginal_fresh_switch_agreement_dev import schedule_structures as prior
from tools.i3_origin_marginal_early_lag_agreement_dev import schedule_structures as early
from tools.i3_origin_personal_feedback_dev import schedule_structures as feedback
DOMAIN='i3-personal-perceptual-feedback-switch-coverage-design-v1'
LENGTHS=prior.LENGTHS;BLOCKS=prior.BLOCKS;ROOTS=prior.ROOTS;ALTERNATIVES=prior.ALTERNATIVES
PROFILES=prior.PROFILES;REGIMES=tuple(PROFILES);REPLICATES=4;HORIZON=48
need,canon,h,agreement,phase=prior.need,prior.canon,prior.h,prior.agreement,prior.phase

def rank(label,v):return hashlib.sha256((DOMAIN+'/'+label+'/'+str(v)).encode()).digest()
@functools.lru_cache(None)
def design():
    a,b,c,d,e=prior.old25(),prior.old26(),early.design(),prior.old28.design(),prior.design()
    need(h(canon(e))=='ad5792e727023e7e239aaed769ffdd141d0a667e4efc55fd52e13c908e9101c7','frozen #29 design')
    used=prior.prior_roster(a,b,c,d);fifth={tuple(v) for z in e['cells'] for v in z['origin_profiles'].values()};need(len(fifth)==64 and not used&fifth,'prior #29 profiles');used|=fifth
    need(len(used)==295,'prior reviewed patterns')
    f=feedback.design();need(h(canon(f))=='90dab48d5fcc8f6c0c363862d040589136eec1e51a16307cf7cde888c875a331','frozen #30 design')
    sixth={tuple(v) for z in f['cells'] for v in z['origin_profiles'].values()};need(len(sixth)==64 and not used&sixth,'prior #30 profiles');used|=sixth
    need(len(used)==359,'prior reviewed patterns through #30')
    out=[]
    for block,root,altern,rep in itertools.product(BLOCKS,ROOTS,ALTERNATIVES,range(REPLICATES)):
        offset=rep%2;label=f'{block}/{root}/{altern}/r{rep}'
        for nonce in range(256):
            v,meta=early.variants(DOMAIN+'/'+label,offset,nonce);actual={k:v[k] for k in PROFILES}
            if not set(actual.values())&used:break
        else:raise ValueError('unique patterns unavailable')
        need(len(set(actual.values()))==2 and all(len(w)==HORIZON and sum(w)==24 for w in actual.values()),'paired profiles')
        need(len({(agreement(w,1),agreement(w,2)) for w in actual.values()})==1,'whole profile short-lag identity')
        for boundary in (12,30):
            for lag in (1,2,3):
                need(len({tuple(w[i]==w[i+lag] for i in range(boundary-lag,boundary)) for w in actual.values()})==1,'cross-boundary predictor context')
        used.update(actual.values());alt=[]
        for j,n in enumerate(LENGTHS):
            if altern==ALTERNATIVES[0]:alt.extend([1]*n)
            else:
                wet=set(sorted(range(n),key=lambda x:(rank(f'{label}/alternative/{j}',x),x))[:n//2]);alt.extend(int(x in wet) for x in range(n))
        out.append({'block':block,'root':root,'alternative':altern,'replicate':rep,'contrast_offset':offset,'selection_nonce':nonce,'origin_profiles':{k:list(w) for k,w in actual.items()},'alternative_capture_bits':alt,'segments':meta,'switch_after_capture':12,'profile_codes':PROFILES,'cross_boundary_match_short_lags':True,'cross_boundary_match_lag3':True})
    need(len(out)==32 and len(used)==423,'fresh pattern roster')
    return {'schema':'i3-personal-perceptual-feedback-switch-coverage-preview/v1','status':'DESIGN_ONLY_NO_ALLOCATION_NO_NATIVE','old29_design_sha256':h(canon(e)),'old30_design_sha256':h(canon(f)),'prior_unique_origin_profiles':359,'new_unique_origin_profiles':64,'semantic_contexts':32,'prospective_truth_control_pairs':64,'prospective_lives':128,'assigned_strata':16,'assigned_pairs_per_primary_block_direction':16,'horizon':48,'segment_lengths':list(LENGTHS),'profiles':PROFILES,'cells':out,'scientific_verdict':'NOT_ISSUED'}
def stock_capture_profiles(block,root,alternative,rep):
    need(block in BLOCKS and root in ROOTS and alternative in ALTERNATIVES and type(rep) is int and 0<=rep<REPLICATES,'fixed context')
    rows=[c for c in design()['cells'] if (c['block'],c['root'],c['alternative'],c['replicate'])==(block,root,alternative,rep)]
    need(len(rows)==1,'unique profile context');return rows[0]
if __name__=='__main__':print(canon(design()).decode(),end='')
