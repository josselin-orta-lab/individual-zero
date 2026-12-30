"""Engine-free direct-capture witness and preassigned first-return classifier."""
from collections import Counter
from .funding_contract import check as verify_funding
from .phase_contract import need,same,vector
RESOURCE=('boire','collecter','manger')
def integer(x):return type(x) is int and x>=0
def pos(x):
    need(type(x) is list and len(x)==2 and all(type(v) is int for v in x),'invalid coordinate witness');return x
def stock(tick,period,phase):return bool(int(phase=='initial-wet')^(tick//period%2))

def classify(rows,terminal):
    """Fixed index t1, first actual departure then first physical return only."""
    need(rows and rows[0]['tick']==1 and rows[0]['pre']==[0,0],'missing birth-site index')
    index=rows[0];depart=None;motor_return=None
    for r in rows:
        if depart is None and r['post']!=[0,0]:depart=r['tick']
        elif depart is not None and motor_return is None and r['pre']!=[0,0] and r['post']==[0,0]:motor_return=r['tick'];break
    actual={'index_tick':1,'index_paid':index['paid'],'index_water':index['water'] if index['paid'] else None,'departure_tick':depart,'return_motor_tick':motor_return,'return_capture_tick':None,'return_paid':None,'return_water':None,'terminal':terminal}
    if not index['paid']:label='INDEX_UNFUNDED'
    elif depart is None:label='NO_DEPARTURE'
    elif motor_return is None:label='NO_RETURN'
    elif motor_return==rows[-1]['tick']:label='RETURN_NO_CAPTURE'
    else:
        r=rows[motor_return];need(r['tick']==motor_return+1 and r['pre']==[0,0],'return capture position/chronology differs');actual.update(return_capture_tick=r['tick'],return_paid=r['paid'])
        if not r['paid']:label='RETURN_UNFUNDED'
        else:
            actual['return_water']=r['water'];label='OBSERVED_UNCHANGED' if index['water']==r['water'] else ('WET_TO_DRY' if index['water'] else 'DRY_TO_WET')
    return actual|{'label':label,'authority':'RAW_CUSTODIED_DIRECT_CAPTURE_DEV_ONLY'}

def witness(unit,out):
    observer=out['observer_resource_acquisition'];trace=out['trace'];comp=out['observer_full_competition']['steps'];events=observer['steps'];laws=out['manifest']['world']['laws']
    need(observer['schema']=='i3-p5d-resource-acquisition-observer/v1' and observer['status']=='EXTERNAL_READ_ONLY_NOT_SCIENTIFIC_VALIDATION' and type(events) is list and len(events)==len(trace)==len(comp),'resource observer roster differs')
    origin=pos(unit['origin_world']);prev=origin;rows=[];mapped=0;counts=Counter();commands=Counter()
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
        if prior==[0,0]:need(s['capture_here_water']==stock(t-1,unit['period'],unit['phase']),'declared birth-site stock/capture differs')
        action=r['action'];contact=action in RESOURCE
        need(type(s['physical_resource_attempt']) is bool and type(s['physical_resource_contact']) is bool and s['physical_resource_attempt']==s['physical_resource_contact']==contact,'transactional resource contact differs')
        inv=s['inventory_token_change'];expected_inv=1 if action=='collecter' else -1 if action=='manger' else None;need(inv==expected_inv and s['collected_inventory']==(action=='collecter') and s['consumed_inventory']==(action=='manger'),'inventory command difference')
        water=l['body_before'][2]-max(0.,d['body_before'][2]-laws['water_decay']) if action=='boire' else None;food=l['body_before'][1]-max(0.,d['body_before'][1]-laws['food_decay']) if action=='manger' else None
        for k,x in (('water',water),('food',food)):
            val=s[f'{k}_uptake_above_decay'];need((val is None if x is None else same(val,x)) and s[f'positive_{k}_uptake']==(x is not None and x>1e-9),'resource gain differs')
        need(s['eating_integrity_delta'] is None if action!='manger' else same(s['eating_integrity_delta'],l['body_before'][3]-d['body_before'][3]),'integrity observation differs')
        if contact:commands[action]+=1
        for k in ('resource_options_offered','resource_options_scored','physical_resource_contact','collected_inventory','consumed_inventory','positive_water_uptake','positive_food_uptake','new_personally_mapped_cells'):counts[k]+=s[k]
        rows.append({'tick':t,'pre':prior,'post':after,'paid':paid,'water':s['capture_here_water'],'decision_work':d['work']});prev=r['pos']
    summary={'lived_steps':len(rows),'resource_options_offered':counts['resource_options_offered'],'resource_options_scored':counts['resource_options_scored'],'physical_resource_commands':dict(sorted(commands.items())),'physical_resource_contacts':counts['physical_resource_contact'],'collected_inventory':counts['collected_inventory'],'consumed_inventory':counts['consumed_inventory'],'positive_water_uptakes':counts['positive_water_uptake'],'positive_food_uptakes':counts['positive_food_uptake'],'new_personally_mapped_cells':counts['new_personally_mapped_cells']}
    need(observer['summary']==summary,'resource summary differs');return classify(rows,out['terminal'])|{'resource_summary':summary,'origin_schedule_verified':True}
def check(plan,unit,out):
    base=verify_funding(plan,unit,out);base.update(status='BIRTH_SITE_DIRECT_RETURN_DEV_WITNESSED_ONLY',direct_return=witness(unit,out),root=unit['root'],condition=unit['condition']);return base

def summarize(reports,assigned):
    blocks=[];cells=[]
    for block in ('primary','technical-repeat'):
        rows=[r for r in reports if r['block']==block];labels=Counter(r['direct_return']['label'] for r in rows);blocks.append({'block':block,'assigned':assigned,'sealed':len(rows),'labels':dict(sorted(labels.items()))})
        for root in ('compact','elongated'):
            labels=Counter(r['direct_return']['label'] for r in rows if r['root']==root);cells.append({'block':block,'root':root,'assigned':assigned//2,'sealed':sum(labels.values()),'labels':dict(sorted(labels.items())),'both_directions':labels['WET_TO_DRY']>0 and labels['DRY_TO_WET']>0})
    covered=[root for root in ('compact','elongated') if all(c['both_directions'] and c['sealed']==c['assigned'] for c in cells if c['root']==root)]
    return blocks,cells,covered
