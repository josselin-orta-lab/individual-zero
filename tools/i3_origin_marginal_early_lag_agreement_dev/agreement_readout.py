"""Prospective bounded-agreement readout draft; no native execution or exposure.
Predictions are function of paid ring only; regime/phase enter grouping after
prediction. All exact within-segment gap-three actual labels including support 0.
"""
from collections import defaultdict,Counter
from fractions import Fraction as F
from .predictor import forecast,need,all_edges_forecast,oldest_control
from .schedule_structures import phase
BLOCKS=('primary','technical-repeat');PROFILES=('steady-low','steady-high','low-to-high','high-to-low');SWITCHES=('low-to-high','high-to-low')
def mean(v):return sum(v,F(0))/len(v) if v else None
def enc(v):return None if v is None else {'exact':str(v),'decimal':float(v)}
def row(snapshot,issue,target,paid_receipt,label,pair,block,profile,native_p,full_p):
    p=forecast(snapshot,issue,target);full=all_edges_forecast(snapshot,issue,target);oldest=oldest_control(snapshot,issue,target)  # prediction before withheld label/context
    need(p['support']==oldest['support'] and p['source_paid_capture']==oldest['source_paid_capture'] and p['gap']==oldest['gap'],'capacity matched secondary control')
    need(type(label) is bool and type(pair) is str and pair and block in BLOCKS and profile in PROFILES,'held-out row identity')
    need(type(paid_receipt) is dict and paid_receipt['status']=='MEASURED' and paid_receipt['used_p']==paid_receipt['baseline_p']==native_p,'paid masked identity')
    need(paid_receipt['raw_receipt']['arrival_gap']==p['gap'] and paid_receipt['raw_receipt']['planned_moves']==target-issue,'declared exact elapsed target')
    need(0<=native_p<=1 and 0<=full_p<=1,'reference probability')
    source=p['source_paid_capture'];return {'pair':pair,'block':block,'profile':profile,'issue_tick':issue,'target_capture':target,'source_paid_capture':source,'same_segment':phase(source)==phase(target),'gap':p['gap'],'phase':phase(target),'post_switch_both':source>=13 and target>=13 and profile in SWITCHES,'label':label,'native_reference':native_p,'full_beta11':full_p,'last_stamp_beta11':str(F(1+int(p['subjective_bit']),3)),'full_agreement':full['p'],'oldest_disjoint':oldest['p'],'oldest_prediction':oldest,'prediction':p}
def summarize(rows):
    by=defaultdict(list)
    for r in rows:by[r['pair']].append(r)
    methods=('agreement','constant','full_agreement','oldest_disjoint','native_reference','full_beta11','last_stamp_beta11')
    def err(z,k):
        p=F(z['prediction']['p']) if k=='agreement' else F(1,2) if k=='constant' else F(str(z[k]));return (p-int(z['label']))**2
    em={k:mean([mean([err(z,k) for z in rr]) for rr in by.values()]) for k in methods};rm={k:mean([err(z,k) for z in rows]) for k in methods};d={k:mean([mean([err(z,'agreement')-err(z,k) for z in rr]) for rr in by.values()]) for k in methods if k!='agreement'}
    return {'labels':len(rows),'pairs':len(by),'minimum_descriptive_coverage':len(rows)>=16 and len(by)>=4,'row_mse':{k:enc(v) for k,v in rm.items()},'equal_pair_mse':{k:enc(v) for k,v in em.items()},'agreement_minus_reference_equal_pair':{k:enc(v) for k,v in d.items()},'support_counts':dict(sorted(Counter(z['prediction']['support'] for z in rows).items())),'q_sign_counts':{'positive':sum(F(z['prediction']['q'])>F(1,2) for z in rows),'negative':sum(F(z['prediction']['q'])<F(1,2) for z in rows),'zero':sum(F(z['prediction']['q'])==F(1,2) for z in rows)}}
def reduce(rows):
    seen=set();contexts={};groups=defaultdict(list)
    for z in rows:
        k=(z['pair'],z['issue_tick']);need(k not in seen,'duplicate paid occurrence');seen.add(k);k2=(z['block'],z['profile']);need(k2[0] in BLOCKS and k2[1] in PROFILES and contexts.setdefault(z['pair'],k2)==k2,'pair context')
        need(z['oldest_prediction']['support']==z['prediction']['support'] and z['oldest_prediction']['p']==z['oldest_disjoint'],'secondary capacity mismatch')
        need(z['gap']==z['target_capture']-z['source_paid_capture'] and z['same_segment']==(phase(z['source_paid_capture'])==phase(z['target_capture'])) and z['post_switch_both']==(z['source_paid_capture']>=13 and z['target_capture']>=13 and z['profile'] in SWITCHES) and z['phase']==phase(z['target_capture']),'scope recheck');groups[k2].append(z)
    out=[]
    for b in BLOCKS:
        for p in PROFILES:
            rr=groups[b,p];primary=[z for z in rr if z['gap']==3 and z['same_segment']];cross=[z for z in rr if z['gap']==3 and not z['same_segment']];other=[z for z in rr if z['gap']!=3];need(len(rr)==len(primary)+len(cross)+len(other),'complete primary partition')
            out.append({'block':b,'profile':p,'all':summarize(rr),'primary_gap3_within_segment':summarize(primary),'gap3_cross_segment':summarize(cross),'other_gaps':summarize(other),'switch_post_both_primary':summarize([z for z in primary if z['post_switch_both']]),'primary_by_target_phase':[{'phase':j,**summarize([z for z in primary if z['phase']==j])} for j in (1,2,3)]})
    need(sum(c['all']['labels'] for c in out)==len(rows),'all denominator');return {'schema':'i3-early-newest-two-disjoint-agreement-prospective-readout/v1','scope':'DETACHED_PAID_RING_NO_NATIVE_COST_OR_POLICY_EFFECT','scientific_verdict':'NOT_ISSUED','cells':out,'overall_primary_descriptive_not_gate':summarize([z for z in rows if z['gap']==3 and z['same_segment'] and z['post_switch_both']]),'all_within_segment_gap3_secondary':summarize([z for z in rows if z['gap']==3 and z['same_segment']]),'switch_cells_coverage_complete':all(c['switch_post_both_primary']['minimum_descriptive_coverage'] for c in out if c['profile'] in SWITCHES),'rows':rows}
