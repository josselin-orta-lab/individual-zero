"""Reconcile already published actual-work receipt, not a new native audit."""
from fractions import Fraction as F
from pathlib import Path
from hashlib import sha256
import json,sys
PIN='f5172583f650d65635a4b97393637a653d61c0aacd01dea75ecbbe8843be27f6'
COMPONENTS=('lookup','due','appraisal','write')
KINDS=('cycles','simulated_steps','memory_items','replays')
E=dict(zip(KINDS,(F(1,50),F(1,500),F(1,5000),F(1,200))))
V=dict(zip(KINDS,(F(1,20),F(1,500),F(0),F(1,100))))
COUNTS=('ticks','registered','settled','missing','expired','distinct_capture')
def need(x,msg):
    if not x:raise ValueError(msg)
def sum_work(rows,k):
    return {i:sum(r[k]['work'][i] for r in rows) for i in KINDS}
def check_summary(r):
    for k in (*COMPONENTS,'total','decision'):
        q=r[k];w=q['work']
        need(set(w)==set(KINDS) and all(type(z) is int and z>=0 for z in w.values()),'work roster')
        for label,rates in (('energy',E),('vigilance',V)):
            x=sum((rates[i]*w[i] for i in KINDS),F(0))
            need(q[label+'_exact']==str(x) and q[label]==float(x),'component charge drift')
    need(all(r['total']['work'][i]==sum(r[k]['work'][i] for k in COMPONENTS)<=r['decision']['work'][i] for i in KINDS),'feedback subset of actual decision')
    need(all(type(r[k]) is int and r[k]>=0 for k in COUNTS),'count roster')
    need(r['distinct_capture']<=r['settled'],'distinct capture conservation')
    for k in ('process_status','register_status'):
        need(sum(r[k].values())==r['ticks'],'status denominator')
def reconcile(parent,children):
    for k in (*COMPONENTS,'total','decision'):
        need(parent[k]['work']==sum_work(children,k),'hierarchical work mismatch')
    for k in COUNTS:need(parent[k]==sum(x[k] for x in children),'hierarchical count mismatch')
    for k in ('process_status','register_status'):
        from collections import Counter
        c=Counter()
        for x in children:c.update(x[k])
        need(dict(c)==parent[k],'hierarchical status drift')
def summarize(r):
    total=r['total'];decision=r['decision'];a={k:r[k]['work'] for k in COMPONENTS}
    return {'ticks':r['ticks'],'registered':r['registered'],'settled':r['settled'],'missing_at_due':r['missing'],'expired':r['expired'],'distinct_paid_capture_ticks':r['distinct_capture'],
            'feedback_energy':total['energy_exact'],'feedback_vigilance':total['vigilance_exact'],'decision_energy':decision['energy_exact'],'decision_vigilance':decision['vigilance_exact'],
            'feedback_fraction_of_recorded_decision_energy':str(F(total['energy_exact'])/F(decision['energy_exact'])) if F(decision['energy_exact']) else None,
            'feedback_fraction_of_recorded_decision_vigilance':str(F(total['vigilance_exact'])/F(decision['vigilance_exact'])) if F(decision['vigilance_exact']) else None,
            'component_costs':{k:{'energy':r[k]['energy_exact'],'vigilance':r[k]['vigilance_exact'],'cycles':a[k]['cycles'],'memory_items':a[k]['memory_items']} for k in COMPONENTS}}
def read(path):
    raw=Path(path).read_bytes();need(sha256(raw).hexdigest()==PIN,'not exact frozen audit')
    r=json.loads(raw);need(r['scientific_verdict']=='NOT_ISSUED' and r['scope']=='ACTUAL_RECORDED_COMPONENT_BILL_NOT_NO_FEEDBACK_COUNTERFACTUAL_NOT_CAUSAL_OR_ADAPTIVE','scope')
    a,b=r['one_arm_per_pair'],r['both_arms'];check_summary(a);check_summary(b);reconcile(b,[a,a])
    cells=r['cells'];need(len(cells)==10 and len({(c['block'],c['profile']) for c in cells})==10,'cell roster')
    for c in cells:
        q=c['one_arm_per_pair'];p=c['phases'];need([x['phase'] for x in p]==[1,2,3],'phase roster');check_summary(q)
        for t in p:check_summary(t)
        reconcile(q,p)
    reconcile(a,[c['one_arm_per_pair'] for c in cells])
    s=summarize(a);s['terminal_pending_count_derived_from_verified_debt_conservation']=a['registered']-a['settled']-a['missing']-a['expired']
    need(s['terminal_pending_count_derived_from_verified_debt_conservation']==4,'exact verified terminal conservation')
    return {'source_sha256':PIN,'scope':'POSTHOC_ARITHMETIC_OF_FIXED_ACTUAL_WORK_RECEIPT_NO_COUNTERFACTUAL_OR_NEW_COST','scientific_verdict':'NOT_ISSUED','activation':'NOT_AUTHORIZED','new_candidate_cost_estimated':False,'original_scope':r['scope'],'one_arm_per_pair':s,
            'cells':[{'block':c['block'],'profile':c['profile'],'summary':summarize(c['one_arm_per_pair']),'phase_summaries':[{'phase':t['phase'],**summarize(t)} for t in c['phases']]} for c in cells]}
if __name__=='__main__':
    r=read(sys.argv[1])
    with Path(sys.argv[2]).open('x') as out:json.dump(r,out,sort_keys=True,separators=(',',':'));out.write('\n')
