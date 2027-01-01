"""Pure water-channel and origin-bit replay from exact native records.

No World, Mind, runtime life, RNG or policy. It independently computes only
the specified water stock, position and hydration path, not full physics or
external attestation. Fixed schedule class (stock only, no restocking).
"""
from collections import Counter
import math

MOVES={'N':(0,-1),'E':(1,0),'S':(0,1),'W':(-1,0)}
ACTIONS={None,'se_deplacer','collecter','manger','boire','dormir','attendre'}
TARGETS={'NOT_SCORED','TARGET_NOT_OFFERED','TARGET_OFFERED_NOT_SCORED','NOT_NONVISIBLE_KNOWN_ORIGIN','RESOURCE_SIMULATION_UNREACHED','BRANCH_MIX_WITH_OPTIONAL_DISPOSITION'}

def need(x,msg):
    if not x:raise ValueError(msg)
def num(x):return type(x) in (float,int) and math.isfinite(x)
def coord(x):return type(x) is list and len(x)==2 and all(type(v) is int for v in x)
def clamp(x):return max(0.,min(100.,x))
def exact_number(a,b):return num(a) and num(b) and a==b
def urgency(water,theta,p):
    need(all(num(x) for x in (water,theta,p)) and 0<=water<=100 and 30<=theta<=90 and 1<=p<=3,'threshold/body bounds')
    x=(theta-water)/theta
    return x**p if x>0. else 0.

def audit(out,*,require_truth):
    m=out['manifest'];w=m['world'];g=m['genome']['genes'];trace=out['trace']
    theta=g['theta.water'];power=g['p.water'];decay=w['laws']['water_decay']
    need(num(decay) and 0<decay<=1 and type(w['width']) is int and type(w['height']) is int and w['width']>0 and w['height']>0
         and coord(w['spawn']) and len(w['body'])==5,'water replay input')
    inside=lambda p:0<=p[0]<w['width'] and 0<=p[1]<w['height']
    pos=tuple(w['spawn']);orig=pos;need(inside(pos),'spawn outside')
    stock={};gain={}
    for xy,s in w['water']:
        need(coord(xy) and inside(xy) and tuple(xy) not in stock and set(s)=={'gain','stock','max_stock','restock_every'}
             and type(s['stock']) is int and type(s['max_stock']) is int and 0<=s['stock']<=s['max_stock']==1
             and s['restock_every']==0 and num(s['gain']) and s['gain']>0,'unsupported stock law')
        stock[tuple(xy)]=s['stock'];gain[tuple(xy)]=s['gain']
    need(orig in stock and len(stock)==2,'origin/alternative source roster')
    changes={}
    for t,kind,xy,v in w['changes']:
        need(type(t) is int and 1<=t<=m['horizon'] and kind=='water_stock' and coord(xy) and tuple(xy) in stock
             and type(v) is int and v in (0,1) and (t,tuple(xy)) not in changes,'unsupported scheduled event')
        changes[(t,tuple(xy))]=v
    need(len(changes)==m['horizon']*len(stock),'incomplete water schedule')
    observed=out.get('private_perceptual_feedback_truth_witness')
    need((observed is not None)==require_truth,'truth sidecar placement')
    n=out['steps_lived'];need(type(trace) is list and type(n) is int and 0<n==len(trace)<=m['horizon'],'trace length')
    if require_truth:need(observed['status']=='COMPLETE_OBSERVER_WITNESS' and len(observed['rows'])==n,'truth witness incomplete')
    water=w['body'][2];counts=Counter();status=Counter();rows=[]
    for t,r in enumerate(trace,1):
        need(r['t']==t and r['action'] in ACTIONS and coord(r['pos']),'native chronology/action')
        d=r['info']['dev_personal_perceptual_feedback'];fund=r['funding_phases']['decision'];learn=r['funding_phases']['learning']
        need(exact_number(fund['body_before'][2],water) and exact_number(fund['body_after_debit'][2],water)
             and exact_number(d['body'][2],water),'water changed before motor')
        wet=bool(stock[orig]);phi=urgency(water,theta,power)
        if require_truth:
            primitive=observed['rows'][t-1]['primitive']
            need(primitive['t']==t and primitive['world_tick_before']==t-1 and primitive['origin_world']==list(orig)
                 and primitive['status']=='OBSERVED_PREDECISION_WORLD_BIT' and type(primitive['origin_wet']) is bool
                 and primitive['origin_wet']==wet and primitive['reason'] is None,'water stock/observer disagreement')
        counts['settled_ticks']+=1;counts['positive_urgency_ticks']+=int(phi>0);counts['wet_origin_ticks']+=int(wet)
        o=d['query'] if d['query']['status']!='NOT_OFFERED' else None;target=d['target'];need(target in TARGETS,'unknown target category');status[target]+=1
        if o is not None:
            need(target=='BRANCH_MIX_WITH_OPTIONAL_DISPOSITION' and exact_number(d['branch_mix']['personal_urgency'],phi),'urgency from actual body and genome differs')
            counts['offered']+=1;counts['positive_urgency_offers']+=int(phi>0)
            counts['zero_urgency_offers']+=int(phi==0)
            counts[o['status']]+=1
            q=o['raw_receipt'];need((q is not None)==(o['status']=='MEASURED'),'measurement disposition differs')
            if q is not None:
                counts['supported_measurements']+=int(q['support']>=2)
                counts['insufficient_support_measurements']+=int(q['support']<2)
        else:need(target!='BRANCH_MIX_WITH_OPTIONAL_DISPOSITION','missing appraisal')
        pre=pos;a=r['action'];drink=0.
        if a=='se_deplacer':
            need(r['param'] in MOVES,'invalid move');dx,dy=MOVES[r['param']];pos=pos[0]+dx,pos[1]+dy
        elif a=='boire':
            need(r['param'] is None and pos in stock and stock[pos]>0,'drink without stock');stock[pos]-=1;drink=gain[pos]
        need(inside(pos) and list(pos)==r['pos'],'physical position differs')
        nxt=clamp(water-decay+drink)
        need(exact_number(learn['body_before'][2],nxt) and exact_number(learn['body_after_debit'][2],nxt) and exact_number(r['body'][2],nxt),'hydration conservation differs')
        need(('zero_water' in r['dead'])==(nxt==0.),'water terminal cause differs')
        rows.append({'t':t,'pre_water':water,'post_water':nxt,'pre_pos':list(pre),'post_pos':list(pos),
                     'origin_wet_before':wet,'urgency':phi,'optional_status':None if o is None else o['status'],'target':target,'water_gain':drink})
        water=nxt
        # Native schedule applies AFTER motor/passive physiology, before next capture.
        for xy in stock:stock[xy]=changes[(t,xy)]
    need(out['final_body'][2]==round(water,6),'final hydration differs')
    for k in ('offered','positive_urgency_ticks','wet_origin_ticks','positive_urgency_offers','zero_urgency_offers','MEASURED','DECLINED_WHILE_AFFORDABLE','EVALUATION_UNFUNDED','MEASUREMENT_UNAFFORDABLE','supported_measurements','insufficient_support_measurements'):counts.setdefault(k,0)
    need(counts['offered']==sum(counts[k] for k in ('MEASURED','DECLINED_WHILE_AFFORDABLE','EVALUATION_UNFUNDED','MEASUREMENT_UNAFFORDABLE'))==counts['positive_urgency_offers']+counts['zero_urgency_offers'],'offer conservation')
    need(counts['MEASURED']==counts['supported_measurements']+counts['insufficient_support_measurements'],'measurement conservation')
    return {'schema':'i3-dev-water-channel-replay/v1','status':'WATER_CHANNEL_AND_ORIGIN_BIT_REPLAY_MATCHED' if require_truth else 'WATER_CHANNEL_REPLAY_MATCHED_NO_TRUTH_SIDECAR','water_decay':decay,'theta_water':theta,'p_water':power,'counts':dict(counts),'target_dispositions':dict(status),'rows':rows,
            'scope':'RECORD_BOUND_WATER_ONLY_REPLAY_NOT_FULL_WORLD_OR_EXTERNAL_AUTHORITY','scientific_verdict':'NOT_ISSUED'}
