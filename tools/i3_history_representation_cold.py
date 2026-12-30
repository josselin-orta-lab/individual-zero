"""Engine-free detached history-score profile/trace linkage, not native attestation.

This does not independently reconstruct hidden Mind state or replace the full
native funding, motor and custody verifier. It checks consistency of the raw
profile facts with actual paid native trace and resource/competition witnesses.
"""
from math import isfinite
from collections import Counter
TARGET='goto-boire:0,0';FLOOR=.05
WORK={'cycles','simulated_steps','memory_items','replays'}
STATE={'personal_position','map_known','map_water','hist_count','hist_water_belief','target_visible'}
SCORE={'base_return','total_score','curiosity_bonus_applied','risk_penalty_applied','uncertainty'}
FUNDING={'NO_PROCESSING_BUDGET','NO_FUNDED_SCORE','NO_FUNDED_MOTOR','FUNDED'}
SCOPE='DETACHED_PROFILE_READBACK_NOT_NATIVE_EVIDENCE_HEAD'

def need(ok,msg):
    if not ok:raise ValueError(msg)

def finite(v):return type(v) in (float,int) and isfinite(v)
def integer(v):return type(v) is int and v>=0

def coord(v):
    need(type(v) is list and len(v)==2 and all(type(x) is int for x in v),'invalid profile coordinate');return v

def bill(v):
    need(type(v) is dict and set(v)==WORK and all(integer(x) for x in v.values()),'invalid profile bill');return v

def state(v):
    need(type(v) is dict and set(v)==STATE and type(v['map_known']) is bool and type(v['target_visible']) is bool and integer(v['hist_count']),'invalid profile state')
    coord(v['personal_position']);known=v['map_known'];b=v['hist_water_belief'];n=v['hist_count'];water=v['map_water'];visible=v['target_visible']
    need((known and type(water) is bool and n>0 and finite(b) and 0<=b<=1) or (not known and water is None and n==0 and b is None and not visible),'map/history identity differs');return v

def pvalue(s):
    if s['target_visible']:return 1. if s['map_water'] else 0.
    b=s['hist_water_belief'];return b if b is not None and b>FLOOR else 0.

def compare_refresh(a,b,rate):
    need(a['personal_position']==b['personal_position'],'refresh position differs')
    if b['target_visible']:
        need(b['hist_count']==a['hist_count']+1,'refresh count differs');v=1. if b['map_water'] else 0.
        expected=v if not a['hist_count'] else a['hist_water_belief']+rate*(v-a['hist_water_belief']);need(b['hist_water_belief']==expected,'refresh EMA differs')
    else:need(all(a[k]==b[k] for k in ('hist_count','hist_water_belief','map_known','map_water')),'nonvisible history changed')

def check_branches(r,offer,total,score):
    rows=r['branches'];need(type(rows) is list and len(rows)<=2 and (offer is not None or not rows),'invalid branch roster')
    prior=None
    for i,b in enumerate(rows):
        keys=offer['travel']+(['boire'] if i==0 else []);before=bill(b['work_before']);after=bill(b['work_after']);delta=bill(b['work_delta']);need(type(b['complete']) is bool and b['branch']==('success' if i==0 else 'failure') and b['plan']==keys and b['probability']==offer['probability'] and (i==0 or rows[0]['complete']) and (prior is None or before==prior),'branch chronology/offer differs')
        need(all(after[k]-before[k]==delta[k] and after[k]<=total[k] for k in WORK),'branch work ledger differs');prior=after
        if b['complete']:
            need(finite(b['return_value']) and finite(b['uncertainty']) and integer(b['returned_steps']) and 0<b['returned_steps']<=delta['simulated_steps'],'completed branch return differs')
        else:need(not any(k in b for k in ('return_value','returned_steps','uncertainty')),'partial branch contains result')
    if score is None:need(len(rows)<2 or not all(b['complete'] for b in rows),'both complete branches missing target score');return
    need(type(score) is dict and set(score)==SCORE|{'actual_mixed_return'} and all(finite(v) for v in score.values()) and len(rows)==2 and all(b['complete'] for b in rows),'score without both funded branches')
    p=offer['probability'];mix=p*rows[0]['return_value']+(1.-p)*rows[1]['return_value'];need(score['actual_mixed_return']==score['base_return']==mix and score['base_return']+score['curiosity_bonus_applied']+score['risk_penalty_applied']==score['total_score'] and score['uncertainty']==rows[0]['uncertainty'],'weighted score mismatch')

def validate(rows,original):
    manifest=original['manifest'];rate=manifest['genome']['genes']['belief_rate'];need(finite(rate) and 0<=rate<=1,'foreign belief rate');spawn=coord(manifest['world']['spawn']);prev=spawn;trace=original['trace'];res=original['observer_resource_acquisition']['steps'];n=original['steps_lived'];need(type(rows) is list and len(rows)==len(trace)==len(res)==n and n>0,'complete profile/trace roster required')
    seen=None;prior=None;counts=Counter()
    for t,(r,native,resource) in enumerate(zip(rows,trace,res),1):
        a=state(r['before_refresh']);after=state(r['after_decision']);pre=[prev[i]-spawn[i] for i in range(2)];need(r['tick']==native['t']==resource['step']==t and r['scope']==SCOPE and a['personal_position']==after['personal_position']==resource['personal_position']==pre,'profile/native occurrence/position differs')
        if prior is None:need(pre==[0,0] and not a['map_known'] and not a['target_visible'],'nonempty birth history')
        else:need(all(a[k]==prior[k] for k in STATE-{'personal_position'}),'representation drift between decisions')
        need(r['last_paid_observation_before']==seen and r['previous_observation_age_ticks']==(None if seen is None else t-seen),'previous observation age differs')
        funding=native['info']['funding'];total=bill(native['funding_phases']['decision']['work']);need(r['funding']==funding==resource['decision_funding'] and funding in FUNDING and bill(r['decision_work'])==total==resource['paid_decision_work'] and r['action']==native['action']==resource['action'] and r['param']==native['param']==resource['param'] and r['chosen_option']==native['option']==resource['chosen_option'],'native decision or funding link differs')
        processed=funding!='NO_PROCESSING_BUDGET';offer=r['offer'];reads=r['presence_reads'];score=r['score'];need(type(reads) is list,'presence read roster differs')
        if processed:
            b=state(r['refresh']);need(after==b and total['cycles']>=3 and b['target_visible']==(sum(abs(x) for x in pre)<=1),'processed visibility or state differs');compare_refresh(a,b,rate)
            if b['target_visible']:
                if pre==[0,0]:need(b['map_water']==resource['capture_here_water'],'direct capture/retention differs')
                seen=t;counts['visible_refreshes']+=1
                if a['map_known'] and a['map_water']!=b['map_water']:counts['retained_water_flips']+=1
            for read in reads:need(set(read)=={'caller','value','source'} and read['caller'] in ('options','sources') and finite(read['value']) and read['value']==pvalue(b) and read['source']==('VISIBLE_DIRECT_BIT' if b['target_visible'] else 'NONVISIBLE_HISTORY_BELIEF'),'actual presence witness differs')
            options=[x for x in reads if x['caller']=='options'];need(len(options)<=1,'duplicate target options read')
            if offer is not None:need(set(offer)=={'probability','travel'} and len(options)==1 and finite(offer['probability']) and 0<offer['probability']<=1 and options[0]['value']==offer['probability'] and type(offer['travel']) is list and offer['travel'] and all(x=='se_deplacer' for x in offer['travel']),'actual offer/presence mismatch')
            if score is not None and not b['target_visible']:
                need(offer is not None,'nonvisible score without actual offer');counts['nonvisible_paid_score_rows']+=1;counts['nonvisible_fractional_belief_score_rows']+=int(0<offer['probability']<1)
        else:need(r['refresh'] is None and after==a and not any(total.values()) and not reads and offer is None and score is None and not r['branches'],'unfunded processing has profile evidence')
        need(r['last_paid_observation_after']==seen,'observation epoch changed incorrectly');check_branches(r,offer,total,score)
        scores=[x for x in native['info']['observer']['score_witness'] if x['option']==TARGET];resources=[x for x in resource['paid_resource_scores'] if x['option']==TARGET];need(len(scores)==len(resources)==int(score is not None),'target score absent or duplicated in actual witnesses')
        if score is not None:
            native_score=scores[0];rr=resources[0];need(all(score[k]==native_score[k] for k in SCORE) and rr['base_return']==score['base_return'] and rr['total_score']==score['total_score'] and rr['uncertainty']==score['uncertainty'] and rr['curiosity_applied']==score['curiosity_bonus_applied'] and rr['risk_applied']==score['risk_penalty_applied'],'profile/native score differs');counts['target_scores']+=1
            counts['unequal_branch_return_scores']+=int(r['branches'][0]['return_value']!=r['branches'][1]['return_value'])
        admitted=native['option']==TARGET;need(type(r['target_admitted']) is bool and r['target_admitted']==admitted and (not admitted or (score is not None and native['action']=='se_deplacer' and funding=='FUNDED')),'target admission differs');counts['target_admissions']+=int(admitted)
        prior=after;prev=coord(native['pos'])
    return {'status':'DETACHED_HISTORY_PROFILE_TRACE_LINK_ONLY','steps':n,'counts':dict(sorted(counts.items())),'scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED','scope':'Raw-custodied profile witness, exact consistency and weighted arithmetic; not isolated recall cost, causal effect, or external native-state attestation.'}
