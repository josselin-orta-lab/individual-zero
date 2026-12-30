"""Engine-free paid nonvisible history-score witness, fixed unavailable origin and control."""
from collections import Counter
from .funding_contract import check as verify_funding
from .phase_contract import need,same,vector
RESOURCE=('boire','collecter','manger')
def integer(x):return type(x) is int and x>=0
def pos(x):
    need(type(x) is list and len(x)==2 and all(type(v) is int for v in x),'invalid coordinate witness');return x
def stock(tick,phase):return tick==0 and phase=='wet-then-dry'
TARGET='goto-boire:0,0'

def classify(rows,terminal,phase):
    """Fixed direct index and first departure-prefix; no target or admission selection."""
    need(rows and rows[0]['tick']==1 and rows[0]['pre']==[0,0],'missing birth-site index')
    need(phase in ('never-wet','wet-then-dry'),'invalid arm')
    index=rows[0];depart=None;motor_return=None;first_exposure=None;first_funded_score_exposure=None;first_score=None;score_count=0;admitted_count=0;all_scores=0
    for i,r in enumerate(rows,1):
        need(r['tick']==i and (i==1 or r['pre']==rows[i-2]['post']),'prefix chronology differs')
        has=r['target_score']
        need(type(has) is bool and integer(r['score_count']) and type(r['target_admitted']) is bool and (not has or (r['paid'] and r['score_count']>0 and r['decision_work']['simulated_steps']>0)) and (not r['target_admitted'] or has),'unfunded/missing score witness')
        all_scores+=int(has)
        if depart is None and r['post']!=[0,0]:depart=i
        elif depart is not None and motor_return is None and r['pre']!=[0,0] and r['post']==[0,0]:motor_return=i
        # First return is inclusive as a motor event; later excursions never count.
        if i>1 and depart is not None and i>depart and (motor_return is None or i<=motor_return) and sum(abs(v) for v in r['pre'])>=2 and r['paid']:
            if first_exposure is None:first_exposure=i
            if r['score_count']>0 and r['decision_work']['simulated_steps']>0 and first_funded_score_exposure is None:first_funded_score_exposure=i
            if has:
                score_count+=1;admitted_count+=int(r['target_admitted'])
                if first_score is None:first_score={'tick':i,'pre_personal':r['pre'],'decision_work':r['decision_work'],'target_admitted':r['target_admitted'],'origin_declared_dry':True}
    if phase=='never-wet' and all_scores:label='CONTROL_TARGET_SCORE_ADVERSE'
    elif not index['paid']:label='INDEX_UNFUNDED'
    elif depart is None:label='NO_DEPARTURE'
    elif first_exposure is None:label='NO_NONVISIBLE_PAID_EXPOSURE'
    elif phase=='never-wet' and first_funded_score_exposure is None:label='CONTROL_NO_FUNDED_SCORE_EXPOSURE'
    elif phase=='never-wet':label='CONTROL_EXPOSED_NO_TARGET_SCORE'
    elif first_score is None:label='NONVISIBLE_PAID_NO_TARGET_SCORE'
    else:label='HISTORY_SUPPORTED_PAID_TARGET_SCORE'
    return {'label':label,'authority':'RAW_CUSTODIED_PAID_HISTORY_OPTION_DEV_ONLY','index_tick':1,'index_paid':index['paid'],'index_water':index['water'] if index['paid'] else None,'departure_tick':depart,'return_motor_tick':motor_return,'first_nonvisible_paid_tick':first_exposure,'first_nonvisible_funded_score_tick':first_funded_score_exposure,'first_nonvisible_target_score':first_score,'prefix_nonvisible_target_scores':score_count,'prefix_nonvisible_target_admissions':admitted_count,'all_target_scores':all_scores,'terminal':terminal,'memory_age':'NOT_ESTABLISHED','causal_effect':'NOT_ESTABLISHED'}

def witness(unit,out):
    observer=out['observer_resource_acquisition'];trace=out['trace'];comp=out['observer_full_competition']['steps'];events=observer['steps'];laws=out['manifest']['world']['laws']
    need(observer['schema']=='i3-p5d-resource-acquisition-observer/v1' and observer['status']=='EXTERNAL_READ_ONLY_NOT_SCIENTIFIC_VALIDATION' and type(events) is list and len(events)==len(trace)==len(comp),'resource observer roster differs')
    origin=pos(unit['origin_world']);prev=origin;rows=[];mapped=0;counts=Counter();commands=Counter()
    world=unit['world'];arm=unit['phase'];need(unit['origin_personal']==[0,0] and unit['dry_after_tick']==1 and world['spawn']==origin and arm in ('never-wet','wet-then-dry') and world['changes']==[[1,'water_stock',origin,0]],'fixed dry schedule differs')
    targets=[water for p,water in world['water'] if p==origin];need(len(targets)==1 and targets[0]['stock']==int(stock(0,arm)) and targets[0]['max_stock']==1 and targets[0]['restock_every']==0,'origin stock/replenishment differs')
    for t,(r,s,c) in enumerate(zip(trace,events,comp),1):
        d=r['funding_phases']['decision'];l=r['funding_phases']['learning'];diag=r['info']['observer'];prior=[prev[i]-origin[i] for i in range(2)];after=[v-o for v,o in zip(pos(r['pos']),origin)]
        need(s['step']==t and pos(s['personal_position'])==prior and pos(s['world_position_observer_only'])==r['pos'] and vector(s['body_before_decision'],d['body_before']) and vector(s['body_after_physics'],l['body_before']) and vector(s['body_after_paid_learning'],r['body']),'resource position/body/chronology differs')
        delta={'N':(0,-1),'E':(1,0),'S':(0,1),'W':(-1,0)}
        if r['action']=='se_deplacer':
            need(r['param'] in delta and r['pos']==[prev[i]+delta[r['param']][i] for i in range(2)],'native motor position differs')
        else:need(r['pos']==prev,'position changed without admitted move')
        need(0<=r['pos'][0]<unit['world']['width'] and 0<=r['pos'][1]<unit['world']['height'],'position outside assigned world')
        need(s['action']==r['action'] and s['param']==r['param'] and s['chosen_option']==r['option'] and s['decision_funding']==r['info']['funding'] and s['decision_outcome']==diag['decision_outcome'] and s['death_causes']==r['dead'] and s.get('personally_computed_urgency')==r['info'].get('urgency'),'resource action/funding identity differs')
        need(s['phase_payment']=={k:{'work':r['funding_phases'][k]['work'],'accounting':r['funding_phases'][k]['accounting']} for k in ('decision','learning')} and s['paid_decision_work']==d['work'] and s['paid_learning_work']==l['work'],'resource payment witness differs')
        for k,phase in (('decision',d),('learning',l)):
            for ch in ('energy','vigilance'):need(same(s[f'paid_{k}_{ch}'],phase['accounting'][ch]['paid']),'resource payment amount differs')
        need(type(s['capture_here_water']) is bool and type(s['capture_here_food_tokens']) is list and all(type(x) is str for x in s['capture_here_food_tokens']) and s['capture_inventory']==c['inventory_before_decision'] and same(s['capture_food'],d['body_before'][1]) and same(s['capture_water'],d['body_before'][2]),'capture witness differs')
        need(all(integer(s[x]) and s[x]<=4 for x in ('capture_neighbor_water_cells','capture_neighbor_food_cells')),'neighbor counts invalid')
        need(s['resource_options_offered']==diag['offered_families']['resource'] and s['resource_options_scored']==diag['scored_families']['resource'],'resource score counts differ')
        resources=[{'option':x['option'],'base_return':x['base_return'],'curiosity_computed':x['curiosity_bonus_computed'],'curiosity_applied':x['curiosity_bonus_applied'],'risk_computed':x['risk_penalty_computed'],'risk_applied':x['risk_penalty_applied'],'total_score':x['total_score'],'uncertainty':x['uncertainty']} for x in diag['score_witness'] if x['option'] not in ('dormir','attendre') and not x['option'].startswith(('explorer:','move:'))]
        need(s['paid_resource_scores']==resources and len(resources)==s['resource_options_scored'],'paid resource witness differs')
        paid=r['info']['funding']!='NO_PROCESSING_BUDGET' and d['work']['cycles']>=3
        new=s['new_personally_mapped_cells'];need(integer(new) and integer(s['total_personally_mapped_cells']) and s['total_personally_mapped_cells']==mapped+new and (paid or new==0),'paid mapping count differs');mapped+=new;need(not paid or mapped>0,'paid perception without personal mapping')
        if prior==[0,0]:need(s['capture_here_water']==stock(t-1,arm),'declared birth-site stock/capture differs')
        action=r['action'];contact=action in RESOURCE
        need(type(s['physical_resource_attempt']) is bool and type(s['physical_resource_contact']) is bool and s['physical_resource_attempt']==s['physical_resource_contact']==contact,'transactional resource contact differs')
        inv=s['inventory_token_change'];expected_inv=1 if action=='collecter' else -1 if action=='manger' else None;need(inv==expected_inv and s['collected_inventory']==(action=='collecter') and s['consumed_inventory']==(action=='manger'),'inventory command difference')
        water=l['body_before'][2]-max(0.,d['body_before'][2]-laws['water_decay']) if action=='boire' else None;food=l['body_before'][1]-max(0.,d['body_before'][1]-laws['food_decay']) if action=='manger' else None
        for k,x in (('water',water),('food',food)):
            val=s[f'{k}_uptake_above_decay'];need((val is None if x is None else same(val,x)) and s[f'positive_{k}_uptake']==(x is not None and x>1e-9),'resource gain differs')
        need(s['eating_integrity_delta'] is None if action!='manger' else same(s['eating_integrity_delta'],l['body_before'][3]-d['body_before'][3]),'integrity observation differs')
        if contact:commands[action]+=1
        for k in ('resource_options_offered','resource_options_scored','physical_resource_contact','collected_inventory','consumed_inventory','positive_water_uptake','positive_food_uptake','new_personally_mapped_cells'):counts[k]+=s[k]
        target_scores=[x for x in resources if x['option']==TARGET];need(len(target_scores)<=1,'duplicate target score');target_admitted=r['option']==TARGET;need(not target_admitted or (r['action']=='se_deplacer' and bool(target_scores)),'target admission mismatch')
        rows.append({'tick':t,'pre':prior,'post':after,'paid':paid,'water':s['capture_here_water'],'decision_work':d['work'],'target_score':bool(target_scores),'score_count':diag['scored_options'],'target_admitted':target_admitted});prev=r['pos']
    summary={'lived_steps':len(rows),'resource_options_offered':counts['resource_options_offered'],'resource_options_scored':counts['resource_options_scored'],'physical_resource_commands':dict(sorted(commands.items())),'physical_resource_contacts':counts['physical_resource_contact'],'collected_inventory':counts['collected_inventory'],'consumed_inventory':counts['consumed_inventory'],'positive_water_uptakes':counts['positive_water_uptake'],'positive_food_uptakes':counts['positive_food_uptake'],'new_personally_mapped_cells':counts['new_personally_mapped_cells']}
    need(observer['summary']==summary,'resource summary differs');return classify(rows,out['terminal'],arm)|{'resource_summary':summary,'origin_schedule_verified':True}
def check(plan,unit,out):
    base=verify_funding(plan,unit,out);base.update(status='HISTORY_SCORE_DEV_WITNESSED_ONLY',history_score=witness(unit,out),root=unit['root'],condition=unit['condition']);return base

def summarize(reports,assigned):
    blocks=[];cells=[];adverse=0
    for block in ('primary','technical-repeat'):
        rows=[r for r in reports if r['block']==block];labels=Counter(r['history_score']['label'] for r in rows);adverse+=labels['CONTROL_TARGET_SCORE_ADVERSE'];blocks.append({'block':block,'assigned':assigned,'sealed':len(rows),'labels':dict(sorted(labels.items()))})
        for root in ('rect6','rect7'):
            rr=[r for r in rows if r['root']==root];labels=Counter(r['history_score']['label'] for r in rr);cells.append({'block':block,'root':root,'assigned':assigned//2,'sealed':len(rr),'labels':dict(sorted(labels.items())),'wet_score_and_control_exposure':labels['HISTORY_SUPPORTED_PAID_TARGET_SCORE']>0 and labels['CONTROL_EXPOSED_NO_TARGET_SCORE']>0 and labels['CONTROL_TARGET_SCORE_ADVERSE']==0})
    covered=[root for root in ('rect6','rect7') if adverse==0 and all(c['wet_score_and_control_exposure'] and c['sealed']==c['assigned'] for c in cells if c['root']==root)]
    return blocks,cells,covered
