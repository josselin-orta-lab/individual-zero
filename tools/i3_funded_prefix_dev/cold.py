"""Engine-free native paid-prefix observation; no synthetic outcome is admitted."""
from .funding_contract import check as verify_funding,CATEGORIES
from .phase_contract import need,same

def first_tick(unit,r):
    info=r['info'];o=info['observer'];d=r['funding_phases']['decision'];w=d['work'];body=d['body_after_debit'];names=[x['option'] for x in o['score_witness']];c=o.get('competition_witness')
    label=info['funding'];eco,level=unit['condition'].split('/');n=unit['expected_first_tick_scores']
    allowed={'dormir','attendre'} if eco=='rest-only' else {'dormir','attendre','boire','collecter:tok0','collecter+manger:tok0'}
    observed_sleep='dormir' in names;attempts=[] if c is None else c['control_attempts'];all_rejected=label=='NO_FUNDED_MOTOR';admitted_sleep=label=='FUNDED' and r['action']=='dormir';partial=admitted_sleep and any(not x['admitted'] for x in attempts)
    budget_ok=(r['t']==1 and same(d['body_before'][0],.25) and same(d['body_before'][4],.169 if n==1 else .187) and len(names)==n and o['scored_options']==n and o['offered_options']==len(allowed) and set(names)<=allowed and w['cycles']==3 and w['simulated_steps']==9*n and w['replays']==0 and body[0]<.35 and 0<=body[4]<.002 and c is not None and c['paid_competition_cycles']==0)
    admission_ok=(observed_sleep and admitted_sleep and c is not None and c['final_admitted_option']=='dormir' and all(x['option']=='dormir' for x in attempts if x['admitted'])) or (not observed_sleep and all_rejected and bool(attempts) and not any(x['admitted'] for x in attempts))
    return {'expected_score_count':n,'offered_options':o['offered_options'],'scored_order':names,'sleep_in_funded_prefix':observed_sleep,'funding':label,'native_action':r['action'],'control_attempts':attempts,'all_controls_rejected':all_rejected,'sleep_admitted':admitted_sleep,'partial_rejection_then_sleep':partial,'paid_work':w,'body_before':d['body_before'],'body_after_debit':body,'prefix_budget_matches':bool(budget_ok),'admission_relation_matches':bool(admission_ok),'first_tick_qualified':bool(budget_ok and admission_ok)}
def check(plan,unit,out):
    base=verify_funding(plan,unit,out)
    first=first_tick(unit,out['trace'][0]);base.update(status='FUNDED_PREFIX_DEV_WITNESSED_ONLY',first_tick=first,voluntary_refusal='NOT_ESTABLISHED')
    return base

def summarize(block,reports,assigned):
    rows=[r['first_tick'] for r in reports if r['block']==block];n=len(rows);q=sum(r['first_tick_qualified'] for r in rows);no=sum(r['all_controls_rejected'] for r in rows);sleep=sum(r['sleep_admitted'] for r in rows);partial=sum(r['partial_rejection_then_sleep'] for r in rows)
    return {'block':block,'assigned':assigned,'sealed':n,'first_tick_qualified':q,'all_controls_rejected':no,'sleep_admitted':sleep,'partial_rejection_then_sleep':partial,'prefix_budget_mismatches':sum(not r['prefix_budget_matches'] for r in rows),'admission_relation_mismatches':sum(not r['admission_relation_matches'] for r in rows),'coverage_satisfied':n==assigned and q==assigned and no>0 and sleep>0}
