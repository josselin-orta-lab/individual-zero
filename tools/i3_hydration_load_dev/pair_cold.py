"""Actual paired load receipts: no native run, no counterfactual or policy effect."""
import json
from tools.i3_origin_truth_dev.native_cold import verify_original as verify_native,exact,need,TRUTH_POLICY
from .water_path import audit
from .schedule import DECAY

KEYS=('settled_ticks','positive_urgency_ticks','wet_origin_ticks','offered','positive_urgency_offers','zero_urgency_offers',
      'MEASURED','DECLINED_WHILE_AFFORDABLE','EVALUATION_UNFUNDED','MEASUREMENT_UNAFFORDABLE','supported_measurements','insufficient_support_measurements')
def unchanged_world(w):
    x=dict(w);law=dict(w['laws']);law.pop('water_decay');x['laws']=law;return x
def check_contexts(a,b):
    ea,eb=a['review'],b['review']
    need(ea['policy']==eb['policy']==TRUTH_POLICY and ea['arm_index']!=eb['arm_index'] and ea['world_sha256']!=eb['world_sha256']
         and exact({k:v for k,v in ea.items() if k not in ('arm_index','world_sha256')},{k:v for k,v in eb.items() if k not in ('arm_index','world_sha256')}),'matched review differs')
    need(exact(a['genome'],b['genome']) and exact(a['python'],b['python']) and a['engine_files']==b['engine_files']
         and exact(unchanged_world(a['world']),unchanged_world(b['world'])) and a['world']['laws']['water_decay']==DECAY['normal-load']
         and b['world']['laws']['water_decay']==DECAY['double-load'],'world difference not exclusively exogenous water loss')

def verify_original(raw,expected):
    out=verify_native(raw,expected)
    doc=json.loads(raw);w=audit(doc,require_truth=True)
    truth=out['origin_truth'];need(truth is not None and truth['counts']['supported_missing_truth']==0
          and truth['counts']['supported_labeled']==w['counts']['supported_measurements']
          and truth['counts']['settled_ticks']==w['counts']['settled_ticks']
          and truth['counts']['measured_insufficient_support']==w['counts']['insufficient_support_measurements'],'water replay/paid truth denominator differs')
    return out|{'water_path':w}

def verify_pair(raw_normal,expected_normal,raw_double,expected_double):
    check_contexts(expected_normal,expected_double)
    a=verify_original(raw_normal,expected_normal);b=verify_original(raw_double,expected_double)
    x,y=json.loads(raw_normal),json.loads(raw_double);wx,wy=a['water_path'],b['water_path']
    rows_a,rows_b=wx['rows'],wy['rows'];shared=min(len(rows_a),len(rows_b))
    need(shared>0 and rows_a[0]['pre_water']==rows_b[0]['pre_water'] and rows_a[0]['urgency']==rows_b[0]['urgency']
         and rows_a[0]['pre_pos']==rows_b[0]['pre_pos'] and rows_a[0]['origin_wet_before']==rows_b[0]['origin_wet_before'],'initial physical context differs')
    first={}
    for i,(l,r) in enumerate(zip(rows_a,rows_b),1):
        need(l['t']==r['t']==i,'common observed prefix differs')
        lx,ry=x['trace'][i-1],y['trace'][i-1]
        for k,changed in (('pre_water',l['pre_water']!=r['pre_water']),('post_water',l['post_water']!=r['post_water']),
                          ('urgency',l['urgency']!=r['urgency']),('command',(lx['action'],lx['param'])!=(ry['action'],ry['param'])),
                          ('position',l['post_pos']!=r['post_pos']),('appraisal_status',l['optional_status']!=r['optional_status'])):
            if changed and k not in first:first[k]=i
    def arm(v,w):
        c=w['counts'];t=v['origin_truth']['counts']
        need(all(type(c[k]) is int and c[k]>=0 for k in KEYS),'invalid count')
        return {'steps':v['steps'],'terminal':v['terminal'],'water_decay':w['water_decay'],'counts':{k:c[k] for k in KEYS},
                'target_dispositions':w['target_dispositions'],'supported_truth_labels':t['supported_labeled'],
                'fraction_positive_urgency_ticks':c['positive_urgency_ticks']/c['settled_ticks'],
                'fraction_positive_urgency_offers':c['positive_urgency_offers']/c['offered'] if c['offered'] else None,
                'fraction_paid_offers':c['MEASURED']/c['offered'] if c['offered'] else None}
    return {'schema':'i3-hydration-load-pair-cold/v1','status':'DEV_MATCHED_LOAD_INPUTS_AND_WATER_PATHS_WITNESSED',
            'normal_load':arm(a,wx),'double_load':arm(b,wy),'common_observed_ticks':shared,
            'unshared_ticks':{'normal_load':len(rows_a)-shared,'double_load':len(rows_b)-shared},
            'first_shared_tick_difference':first,'native_heads':{'normal_load':a['native_head'],'double_load':b['native_head']},
            'scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED',
            'scope':'PAIRED_EXOGENOUS_WATER_LOSS_DESCRIPTIVE_LOAD_CONTRAST_NOT_EQUAL_STATE_OR_POLICY_PERFORMANCE_OR_CAUSAL_MEDIATION'}
