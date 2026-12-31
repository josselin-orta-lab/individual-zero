"""Prospective bounded-agreement readout draft; no native execution or exposure.
Predictions are function of paid ring only; regime/phase enter grouping after
prediction. All exact within-segment gap-three actual labels including support 0.
"""
from collections import defaultdict,Counter
from fractions import Fraction as F
from .predictor import forecast,need
BLOCKS=('primary','technical-repeat');PROFILES=('steady-low','steady-high','low-to-high','high-to-low');SWITCHES=('low-to-high','high-to-low')
def mean(v):return sum(v,F(0))/len(v) if v else None
def enc(v):return None if v is None else {'exact':str(v),'decimal':float(v)}
def row(snapshot,issue,target,paid_receipt,label,pair,block,profile,native_p,full_p):
    p=forecast(snapshot,issue,target)  # all prediction completed before withheld label/context
    need(type(label) is bool and type(pair) is str and pair and block in BLOCKS and profile in PROFILES,'held-out row identity')
    need(type(paid_receipt) is dict and paid_receipt['status']=='MEASURED' and paid_receipt['used_p']==paid_receipt['baseline_p']==native_p,'paid masked identity')
    need(paid_receipt['raw_receipt']['arrival_gap']==p['gap'] and paid_receipt['raw_receipt']['planned_moves']==target-issue,'declared exact elapsed target')
    need(0<=native_p<=1 and 0<=full_p<=1,'reference probability')
    source=p['source_paid_capture'];return {'pair':pair,'block':block,'profile':profile,'issue_tick':issue,'target_capture':target,'source_paid_capture':source,'same_segment':(source-1)//16==(target-1)//16,'gap':p['gap'],'phase':(target-1)//16+1,'post_switch_both':source>=17 and target>=17 and profile in SWITCHES,'label':label,'native_reference':native_p,'full_beta11':full_p,'last_stamp_beta11':str(F(1+int(p['subjective_bit']),3)),'prediction':p}
def summarize(rows):
    by=defaultdict(list)
    for r in rows:by[r['pair']].append(r)
    methods=('agreement','constant','native_reference','full_beta11','last_stamp_beta11')
    def err(z,k):
        p=F(z['prediction']['p']) if k=='agreement' else F(1,2) if k=='constant' else F(str(z[k]));return (p-int(z['label']))**2
    em={k:mean([mean([err(z,k) for z in rr]) for rr in by.values()]) for k in methods};rm={k:mean([err(z,k) for z in rows]) for k in methods};d={k:mean([mean([err(z,'agreement')-err(z,k) for z in rr]) for rr in by.values()]) for k in methods if k!='agreement'}
    return {'labels':len(rows),'pairs':len(by),'minimum_descriptive_coverage':len(rows)>=16 and len(by)>=4,'row_mse':{k:enc(v) for k,v in rm.items()},'equal_pair_mse':{k:enc(v) for k,v in em.items()},'agreement_minus_reference_equal_pair':{k:enc(v) for k,v in d.items()},'support_counts':dict(sorted(Counter(z['prediction']['support'] for z in rows).items())),'q_sign_counts':{'positive':sum(F(z['prediction']['q'])>F(1,2) for z in rows),'negative':sum(F(z['prediction']['q'])<F(1,2) for z in rows),'zero':sum(F(z['prediction']['q'])==F(1,2) for z in rows)}}
def reduce(rows):
    seen=set();contexts={};groups=defaultdict(list)
    for z in rows:
        k=(z['pair'],z['issue_tick']);need(k not in seen,'duplicate paid occurrence');seen.add(k);k2=(z['block'],z['profile']);need(k2[0] in BLOCKS and k2[1] in PROFILES and contexts.setdefault(z['pair'],k2)==k2,'pair context')
        need(z['gap']==z['target_capture']-z['source_paid_capture'] and z['same_segment']==((z['source_paid_capture']-1)//16==(z['target_capture']-1)//16) and z['post_switch_both']==(z['source_paid_capture']>=17 and z['target_capture']>=17 and z['profile'] in SWITCHES),'scope recheck');groups[k2].append(z)
    out=[]
    for b in BLOCKS:
        for p in PROFILES:
            rr=groups[b,p];primary=[z for z in rr if z['gap']==3 and z['same_segment']];cross=[z for z in rr if z['gap']==3 and not z['same_segment']];other=[z for z in rr if z['gap']!=3];need(len(rr)==len(primary)+len(cross)+len(other),'complete primary partition')
            out.append({'block':b,'profile':p,'all':summarize(rr),'primary_gap3_within_segment':summarize(primary),'gap3_cross_segment':summarize(cross),'other_gaps':summarize(other),'switch_post_both_primary':summarize([z for z in primary if z['post_switch_both']]),'primary_by_target_phase':[{'phase':j,**summarize([z for z in primary if z['phase']==j])} for j in (1,2,3)]})
    need(sum(c['all']['labels'] for c in out)==len(rows),'all denominator');return {'schema':'i3-bounded-personal-agreement-prospective-readout/v1','scope':'DETACHED_PAID_RING_NO_NATIVE_COST_OR_POLICY_EFFECT','scientific_verdict':'NOT_ISSUED','cells':out,'overall_primary':summarize([z for z in rows if z['gap']==3 and z['same_segment']]),'rows':rows}
