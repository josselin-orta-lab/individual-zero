"""Detached periodic-origin coverage; exact input traces are checked separately."""
from collections import Counter
from .phase_contract import need
from .history_contract import stock

def coverage(unit,rows,native):
    counts={'dry_nonvisible_ticks':0,'dry_nonvisible_processing':0,'dry_nonvisible_funded_score_opportunities':0,'dry_nonvisible_target_scores':0,'dry_nonvisible_nonfractional_or_equal':0,'last_wet_fractional_unequal':0,'last_dry_fractional_unequal':0,'target_admissions_last_wet':0,'target_admissions_last_dry':0}
    candidates=[];trace=native['trace'];need(len(rows)==len(trace),'profile/native ticks differ')
    for i,(r,n) in enumerate(zip(rows,trace),1):
        need(r['tick']==i==n['t'],'profile tick sequence differs');pre=r['before_refresh']['personal_position'];declared_dry=not stock(i-1,unit['period'],unit['phase']);nonvisible=sum(abs(v) for v in pre)>=2
        if not (declared_dry and nonvisible):continue
        counts['dry_nonvisible_ticks']+=1
        if r['refresh'] is None:continue
        counts['dry_nonvisible_processing']+=1
        need(r['after_decision']['target_visible'] is False,'nonvisible geometry mismatch')
        if n['info']['observer']['scored_options']>0 and r['decision_work']['simulated_steps']>0:counts['dry_nonvisible_funded_score_opportunities']+=1
        if r['score'] is None:continue
        counts['dry_nonvisible_target_scores']+=1
        p=r['offer']['probability'];s,f=r['branches'];need(s['complete'] is True and f['complete'] is True,'unsealed paid score');last=r['after_decision']['map_water'];need(type(last) is bool,'known retained bit absent')
        if not (0<p<1 and s['return_value']!=f['return_value']):counts['dry_nonvisible_nonfractional_or_equal']+=1;continue
        key='wet' if last else 'dry';counts[f'last_{key}_fractional_unequal']+=1;counts[f'target_admissions_last_{key}']+=int(r['target_admitted'])
        candidates.append({'tick':i,'last_bit':key,'probability':p,'last_paid_observation_age':r['previous_observation_age_ticks'],'target_admitted':r['target_admitted'],'declared_stock_dry':True,'native_perceived_visible':False})
    return {'counts':counts,'rows':candidates,'scope':'DETACHED_PROFILE_PERIODIC_STOCK_COVERAGE_ONLY'}

def group_coverage(pairs,complete):
    """A root must cover both bits separately in both preassigned blocks."""
    cells=[]
    for block in ('primary','technical-repeat'):
        for root in ('rect9x3','rect6x4'):
            rr=[p for p in pairs if p['pair'].startswith(block+'/'+root+'/')];c=Counter()
            for p in rr:c.update(p['periodic_counts'])
            cells.append({'block':block,'root':root,'pairs':len(rr),'counts':dict(sorted(c.items())),'both_last_bits':len(rr)==2 and c['last_wet_fractional_unequal']>0 and c['last_dry_fractional_unequal']>0})
    covered=[root for root in ('rect9x3','rect6x4') if complete and all(c['both_last_bits'] for c in cells if c['root']==root)]
    return {'status':'DEV_PERIODIC_LAST_BIT_COVERAGE_PASS' if covered else 'DEV_PERIODIC_LAST_BIT_INSUFFICIENT_COVERAGE','covered_roots':covered,'cells':cells,'scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED'}
