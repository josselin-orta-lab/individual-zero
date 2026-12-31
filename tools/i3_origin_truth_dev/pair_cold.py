"""Matched masked observer versus masked control, no performance claim."""
import json
from .native_cold import verify_original,exact,need,TRUTH_POLICY,CONTROL_POLICY

def verify_pair(raw_truth,expected_truth,raw_control,expected_control):
    a=verify_original(raw_truth,expected_truth);b=verify_original(raw_control,expected_control)
    ea,eb=expected_truth['review'],expected_control['review']
    need(ea['policy']==TRUTH_POLICY and eb['policy']==CONTROL_POLICY and ea['arm_index']!=eb['arm_index']
         and exact({k:v for k,v in ea.items() if k not in ('arm_index','policy')},{k:v for k,v in eb.items() if k not in ('arm_index','policy')}),'matched masked review differs')
    x,y=json.loads(raw_truth),json.loads(raw_control)
    need(exact(x['trace'],y['trace']) and exact(x['observer_full_competition'],y['observer_full_competition'])
         and exact(x['observer_decision_diagnostics'],y['observer_decision_diagnostics']),'observer changed native decision trace')
    for k in ('steps_lived','terminal','death_causes','actions','drinks','meals','first_drink_step','final_body','cognitive_accounting',
              'observer_internal_position','outcome_model_sha256','spatial_beliefs_sha256','retained_outcome_learning_updates','shadow_discarded_outcome_updates'):
        need(exact(x[k],y[k]),'observer changed native endpoint '+k)
    sx,sy=x['private_transition_settlement']['rows'],y['private_transition_settlement']['rows']
    need(len(sx)==len(sy),'observer changed private settlement roster')
    comparable=('t','capture_sha256','pre_native_state_sha256','post_native_state_sha256','info_sha256','private_state_sha256','private_state')
    for u,v in zip(sx,sy):
        need(all(exact(u[k],v[k]) for k in comparable),'observer changed native state witness')
    need(a['origin_truth'] is not None and b['origin_truth'] is None,'truth sidecar placement')
    return {'schema':'i3-origin-truth-masked-pair-cold/v1','status':'DEV_MATCHED_MASKED_OBSERVER_PARITY_WITNESSED',
            'steps':a['steps'],'truth_native_head':a['native_head'],'control_native_head':b['native_head'],
            'truth_report':a['origin_truth'],'scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED',
            'scope':'NATIVE_OBSERVER_PARITY_AND_DESCRIPTIVE_TRUTH_ONLY_NOT_PERFORMANCE_OR_CALIBRATED_POPULATION'}
