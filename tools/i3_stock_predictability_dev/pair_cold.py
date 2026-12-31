"""Fixed current-bit estimator comparison, exact cold native/world paths."""
import json,math
from tools.i3_origin_truth_dev.native_cold import verify_original as verify_native,exact,need,TRUTH_POLICY
from tools.i3_hydration_load_dev.water_path import audit
from .clock_audit import audit_clock
from .schedule import ARMS,HORIZON,agreement,WATER_DECAY

KEYS=('settled_ticks','positive_urgency_ticks','wet_origin_ticks','offered','positive_urgency_offers','zero_urgency_offers',
      'MEASURED','DECLINED_WHILE_AFFORDABLE','EVALUATION_UNFUNDED','MEASUREMENT_UNAFFORDABLE','supported_measurements','insufficient_support_measurements')
EST=('baseline_p','empirical_q','support_shrunk_q')
def other_world(world):
    return {**world,'changes':[c for c in world['changes'] if c[2]!=world['spawn']]}
def origin_bits(world):
    origin=world['spawn'];stock=[v['stock'] for p,v in world['water'] if p==origin]
    own=[c for c in world['changes'] if c[2]==origin]
    need(len(stock)==1 and type(stock[0]) is int and stock[0] in (0,1) and len(own)==HORIZON and [c[0] for c in own]==list(range(1,HORIZON+1)) and all(len(c)==4 and c[1]=='water_stock' and type(c[3]) is int and c[3] in (0,1) for c in own),'origin timeline')
    need(all(sum(c[3] for c in own[i:i+12])==6 for i in range(0,HORIZON,12)),'scheduled marginal')
    return [stock[0]]+[c[3] for c in own]
def check_contexts(a,b):
    ea,eb=a['review'],b['review']
    need(ea['policy']==eb['policy']==TRUTH_POLICY and ea['arm_index']!=eb['arm_index'] and ea['world_sha256']!=eb['world_sha256']
         and exact({k:v for k,v in ea.items() if k not in ('arm_index','world_sha256')},{k:v for k,v in eb.items() if k not in ('arm_index','world_sha256')}),'matched review differs')
    need(exact(a['genome'],b['genome']) and exact(a['python'],b['python']) and a['engine_files']==b['engine_files']
         and exact(other_world(a['world']),other_world(b['world'])) and a['world']['laws']['water_decay']==b['world']['laws']['water_decay']==WATER_DECAY,'world differs beyond origin stock')
    oa,ob=origin_bits(a['world']),origin_bits(b['world'])
    need(oa[0]==ob[0] and oa!=ob and all(oa[i]==ob[i] for i in range(12,HORIZON+1,12))
         and all(sum(oa[i:i+12])==sum(ob[i:i+12]) for i in range(0,HORIZON,12)),'matched initial/block boundary/predecision marginals and distinct paths')
    # Fixed schedule identity/order is checked independently by the plan.
    return oa,ob
def verify_original(raw,expected):
    out=verify_native(raw,expected);doc=json.loads(raw);w=audit(doc,require_truth=True);clock=audit_clock(doc)
    t=out['origin_truth'];counts=t['counts'];cw=clock['counts'];nw=w['counts']
    need(t is not None and counts['supported_missing_truth']==0 and counts['supported_labeled']==nw['supported_measurements']==cw['supported_measurements']
         and counts['settled_ticks']==nw['settled_ticks']==cw['settled_ticks'] and counts['measured_insufficient_support']==nw['insufficient_support_measurements']
         and cw['measurements']==nw['MEASURED'],'water/clock/label denominators')
    bits=origin_bits(expected['world'])[:out['steps']]
    need([int(r['origin_wet_before']) for r in w['rows']]==bits,'scheduled predecision truth prefix differs')
    return out|{'water_path':w,'personal_clock':clock}
def mean_diff(v,key):
    t=v['origin_truth'];n=t['counts']['supported_labeled']
    m=t['mean_squared_error_on_same_labeled_rows']
    need((n==0)==(m is None),'empty label denominator')
    return None if m is None else m[key]-m['baseline_p']
def arm(v,scheduled):
    w=v['water_path'];c=w['counts'];t=v['origin_truth'];n=t['counts']['supported_labeled']
    need(all(type(c[k]) is int and c[k]>=0 for k in KEYS),'invalid count')
    means=t['mean_squared_error_on_same_labeled_rows'];sums=t['squared_error_sums']
    need((n==0)==(means is None) and (means is None or all(math.isclose(means[k],sums[k]/n,abs_tol=1e-12,rel_tol=0) for k in EST)),'label arithmetic')
    return {'steps':v['steps'],'terminal':v['terminal'],'counts':{k:c[k] for k in KEYS},'target_dispositions':w['target_dispositions'],
            'supported_truth_labels':n,'squared_error_sums':sums,'mean_squared_errors':means,
            'raw_minus_baseline':mean_diff(v,'empirical_q'),'shrink_minus_baseline':mean_diff(v,'support_shrunk_q'),
            'assigned_scheduled_wet_count':sum(scheduled[1:]),'assigned_predecision_wet_ticks':sum(scheduled[:HORIZON]),
            'assigned_predecision_lag1_agreement':agreement(scheduled[:HORIZON]),'observed_predecision_lag1_agreement':agreement(scheduled[:v['steps']]),
            'clock_counts':v['personal_clock']['counts']}
def verify_pair(raw_a,expected_a,raw_b,expected_b):
    sa,sb=check_contexts(expected_a,expected_b)
    a,b=verify_original(raw_a,expected_a),verify_original(raw_b,expected_b)
    x,y=json.loads(raw_a),json.loads(raw_b);wa,wb=a['water_path']['rows'],b['water_path']['rows'];shared=min(len(wa),len(wb))
    need(shared>0 and wa[0]['pre_water']==wb[0]['pre_water'] and wa[0]['pre_pos']==wb[0]['pre_pos'] and wa[0]['origin_wet_before']==wb[0]['origin_wet_before'],'matched initial truth/body')
    first={}
    for i,(l,r) in enumerate(zip(wa,wb),1):
        need(l['t']==r['t']==i,'common prefix')
        lx,ry=x['trace'][i-1],y['trace'][i-1]
        for k,changed in (('truth',l['origin_wet_before']!=r['origin_wet_before']),('water',l['pre_water']!=r['pre_water']),('command',(lx['action'],lx['param'])!=(ry['action'],ry['param'])),('position',l['post_pos']!=r['post_pos']),('appraisal_status',l['optional_status']!=r['optional_status'])):
            if changed and k not in first:first[k]=i
    return {'schema':'i3-stock-predictability-pair-cold/v1','status':'DEV_MATCHED_STOCK_INPUTS_AND_WATER_PATHS_WITNESSED',
            ARMS[0]:arm(a,sa),ARMS[1]:arm(b,sb),'common_observed_ticks':shared,'first_shared_tick_difference':first,
            'unshared_ticks':{ARMS[0]:a['steps']-shared,ARMS[1]:b['steps']-shared},'native_heads':{ARMS[0]:a['native_head'],ARMS[1]:b['native_head']},
            'scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED',
            'scope':'FIXED_MATCHED_SCHEDULE_DESCRIPTIVE_CURRENT_BIT_ESTIMATION_NOT_POLICY_GAIN_OR_CAUSAL_MEDIATION'}
