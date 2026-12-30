"""Engine-free same-life chronological reducer; no outcome replay."""
from .funding_contract import check as verify_funding
from .phase_contract import need

def observations(unit,trace,laws):
    floor=2*laws['vigilance_per_cycle']+16*laws['vigilance_per_simulated_step'];cycle_floor=2*laws['vigilance_per_cycle']
    positive=[];mixed=[];qualified=[];later=[];earlier=[];adjacent=[];control=unit['condition'].split('/')[1]=='reserve-control'
    for r in trace:
        t=r['t'];d=r['funding_phases']['decision'];l=r['funding_phases']['learning'];native=r['info']['funding']=='FUNDED' and r['action'] is not None and not r['dead'] and any(d['work'].values())
        paid=any(l['work'].values())
        if native and not paid:
            row={'tick':t,'action':r['action'],'body_before_decision':d['body_before'],'body_after_decision':d['body_after_debit'],'body_before_learning':l['body_before'],'paid_decision_work':d['work'],'prior_paid_learning_ticks':positive[:], 'below_learning_vigilance_floor':l['body_before'][4]<floor,'below_cycle_only_vigilance_floor':l['body_before'][4]<cycle_floor,'immediately_after_paid_learning':bool(positive and positive[-1]==t-1)}
            mixed.append(row)
            if t>1:later.append(t)
            if t>1 and positive:earlier.append(t)
            if t>1 and row['immediately_after_paid_learning']:
                adjacent.append(t)
                if row['below_learning_vigilance_floor'] and not control:qualified.append(row)
        if native and paid:positive.append(t)
    return {'native_positive_learning_ticks':positive,'mixed_rows':mixed,'later_mixed_ticks':later,'later_after_any_paid_learning_ticks':earlier,'later_after_adjacent_paid_learning_ticks':adjacent,'qualified_transitions':qualified,'control_exposed':control and len(positive)>=2 and any(t>1 for t in positive),'learning_base_vigilance_floor':floor,'cycle_only_vigilance_floor':cycle_floor,'voluntary_refusal':'NOT_ESTABLISHED'}
def check(plan,unit,out):
    base=verify_funding(plan,unit,out);r=observations(unit,out['trace'],out['manifest']['world']['laws']);need([x['tick'] for x in r['mixed_rows']]==base['mixed_ticks'],'mixed identity differs');base.update(status='LEARNING_TRANSITION_DEV_WITNESSED_ONLY',transition=r);return base

def summarize(block,reports,assigned):
    rows=[r['transition'] for r in reports if r['block']==block];sealed=len(rows);q=sum(len(r['qualified_transitions']) for r in rows);ql=sum(bool(r['qualified_transitions']) for r in rows);control=sum(r['control_exposed'] for r in rows)
    return {'block':block,'assigned':assigned,'sealed':sealed,'qualified_transitions':q,'qualified_lives':ql,'controls_exposed':control,'mixed_t1':sum(any(x['tick']==1 for x in r['mixed_rows']) for r in rows),'later_mixed':sum(len(r['later_mixed_ticks']) for r in rows),'later_after_any_paid_learning':sum(len(r['later_after_any_paid_learning_ticks']) for r in rows),'later_after_adjacent_paid_learning':sum(len(r['later_after_adjacent_paid_learning_ticks']) for r in rows),'coverage_satisfied':sealed==assigned and q>0 and control>0}
