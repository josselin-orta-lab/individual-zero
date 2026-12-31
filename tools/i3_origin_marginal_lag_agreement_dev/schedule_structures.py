"""Prospective design preview only. No World/life/coordinate allocation.
Select new 48-capture profiles with exact matched segment marginals, lag1/lag2,
three boundary bits and 3/13 versus 11/13 within-segment lag3 dependence.
Two static and two concealed switch profiles; 16 contexts, 64 pairs, 128 lives.
"""
from itertools import product
import hashlib,json,sys,pathlib
from tools.i3_origin_marginal_lag_three_dev.schedule_structures import templates,agreement,complement,design as old_design
from functools import lru_cache
BLOCKS=('primary','technical-repeat');ROOTS=('compact3x2','compact4x2');ALT=('persistent-alternative','intermittent-alternative');PROFILES={'steady-low':'LLL','steady-high':'HHH','low-to-high':'LHH','high-to-low':'HLL'};DOMAIN='lag-agreement-matched-design-v1';REPLICATES=2
ALTERNATIVES=ALT;REGIMES=tuple(PROFILES);HORIZON=48
OLD_DESIGN_SHA='d2bd2eae7e9ee5e51e513e44b59d4382a5de36300064210a8a42995aca52a734'
def need(ok,msg):
    if not ok:raise ValueError(msg)
def h(v):return hashlib.sha256(v).hexdigest()
def rank(label,value):return hashlib.sha256((DOMAIN+'/'+label+'/'+str(value)).encode()).digest()
def candidate(label,shape):
    lows=[];highs=[];meta=[]
    for i,(k,flip) in enumerate(shape):
        _,ls,hs=templates()[k];l=min(ls,key=lambda v:(rank(label+f'/seg{i}/lo',v),v));u=min(hs,key=lambda v:(rank(label+f'/seg{i}/hi',v),v));
        if flip:l,u=complement(l),complement(u)
        need(len(l)==len(u)==16 and sum(l)==sum(u)==8 and l[:3]==u[:3] and l[-3:]==u[-3:] and agreement(l,1)==agreement(u,1) and agreement(l,2)==agreement(u,2) and (agreement(l,3),agreement(u,3))==(3,11),'segment identity')
        lows.append(l);highs.append(u);meta.append({'segment':i+1,'template_class':k,'complement':bool(flip),'lag1':agreement(l,1),'lag2':agreement(l,2),'low_lag3':3,'high_lag3':11})
    prof={name:tuple(v for j,ch in enumerate(code) for v in (lows if ch=='L' else highs)[j]) for name,code in PROFILES.items()}
    need(len(set(prof.values()))==4 and all(len(v)==48 and sum(v)==24 for v in prof.values()) and len({(agreement(v,1),agreement(v,2)) for v in prof.values()})==1,'profile match')
    return prof,meta

def build_profiles(old):
    need(old['schema']=='i3-planned-arrival-lag-three-matched-design-preview/v1' and len(old['cells'])==32,'old design scope')
    used={tuple(c[k]) for c in old['cells'] for k in ('origin_low_capture_bits','origin_high_capture_bits')};old_count=len(used);out=[]
    pool=list(product(tuple(product(range(4),range(2))),repeat=3))
    for b,r,a,rep in product(BLOCKS,ROOTS,ALT,range(REPLICATES)):
        label=f'{b}/{r}/{a}/r{rep}'
        for shape in sorted(pool,key=lambda v:(rank(label+'/shape',v),v)):
            vals,meta=candidate(label,shape)
            if not (set(vals.values())&used):break
        else:raise ValueError('no new complete profile roster')
        used.update(vals.values());alt=[]
        for j in range(3):
            if a==ALT[0]:alt.extend([1]*16)
            else:
                wet=set(sorted(range(16),key=lambda x:(rank(label+f'/alt/{j}',x),x))[:8]);alt.extend(int(x in wet) for x in range(16))
        out.append({'block':b,'root':r,'alternative':a,'replicate':rep,'origin_profiles':{k:list(v) for k,v in vals.items()},'alternative_capture_bits':alt,'segments':meta,'switch_after_capture':16,'profile_codes':PROFILES,'cross_boundary_match_short_lags':True})
    need(len(out)==16 and len(used)==old_count+64,'new origin profile roster')
    return {'schema':'i3-lag-agreement-matched-schedule-preview/v1','status':'DESIGN_ONLY_NO_ALLOCATION_NO_NATIVE','old_design_sha256':OLD_DESIGN_SHA,'old_unique_origin_profiles':old_count,'new_unique_origin_profiles':64,'semantic_contexts':16,'prospective_truth_control_pairs':64,'prospective_lives':128,'horizon':48,'profiles':PROFILES,'cells':out,'scientific_verdict':'NOT_ISSUED'}
@lru_cache(None)
def design():
    old=old_design();raw=json.dumps(old,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n';need(h(raw)==OLD_DESIGN_SHA,'exact prior structural schedule')
    return build_profiles(old)
def stock_capture_profiles(block,root,alternative,rep):
    need(block in BLOCKS and root in ROOTS and alternative in ALTERNATIVES and type(rep) is int and 0<=rep<REPLICATES,'fixed context')
    rows=[c for c in design()['cells'] if (c['block'],c['root'],c['alternative'],c['replicate'])==(block,root,alternative,rep)];need(len(rows)==1,'unique profile context');return rows[0]
