"""Matched new arrival observer versus old truth-only masked control.

Same genome, world, seeds, interpreter and source; no policy effect or
scientific verdict. This verifies parity on actual paid/motor/body traces and
observer state witnesses, not independently reconstructed full native state.
"""
import json
from .native_cold import verify_original,exact,need,ARRIVAL_POLICY,CONTROL_POLICY
def verify_pair(raw_arrival,expected_arrival,raw_control,expected_control):
    a=verify_original(raw_arrival,expected_arrival);b=verify_original(raw_control,expected_control)
    ea,eb=expected_arrival['review'],expected_control['review']
    need(ea['policy']==ARRIVAL_POLICY and eb['policy']==CONTROL_POLICY and ea['arm_index']!=eb['arm_index']
         and exact({k:v for k,v in ea.items() if k not in ('arm_index','policy')},{k:v for k,v in eb.items() if k not in ('arm_index','policy')}),'matched masked review differs')
    x,y=json.loads(raw_arrival),json.loads(raw_control)
    need(exact(x['trace'],y['trace']) and exact(x['observer_full_competition'],y['observer_full_competition']) and exact(x['observer_decision_diagnostics'],y['observer_decision_diagnostics']),'observer changed native decision trace')
    for k in ('steps_lived','terminal','death_causes','actions','drinks','meals','first_drink_step','final_body','cognitive_accounting','observer_internal_position','outcome_model_sha256','spatial_beliefs_sha256','retained_outcome_learning_updates','shadow_discarded_outcome_updates'):
        need(exact(x[k],y[k]),'observer changed native endpoint '+k)
    sx,sy=x['private_transition_settlement']['rows'],y['private_transition_settlement']['rows']
    need(len(sx)==len(sy),'observer changed private settlement roster')
    comparable=('t','capture_sha256','pre_native_state_sha256','post_native_state_sha256','info_sha256','private_state_sha256','private_state')
    for u,v in zip(sx,sy):need(all(exact(u[k],v[k]) for k in comparable),'observer changed native state witness')
    tx,ty=x['private_origin_truth_witness']['rows'],y['private_origin_truth_witness']['rows']
    need(len(tx)==len(ty) and all(exact(u['primitive'],v['primitive']) for u,v in zip(tx,ty)),'observer changed contemporaneous truth primitive')
    # Both truth observers are identical in the actual native trajectory.
    # Row hashes differ because their admission manifests differ; never erase
    # either hash in the original or claim byte parity across allocations.
    keep=lambda z:{k:v for k,v in z.items() if k not in ('rows',)}
    need(exact(keep(a['origin_truth']),keep(b['origin_truth'])),'observer changed current truth summary')
    strip=lambda v:[{k:x for k,x in q.items() if k not in ('private_settlement_head','truth_head')} for q in v['rows']]
    need(exact(strip(a['origin_truth']),strip(b['origin_truth'])) and exact(a['water_path'],b['water_path']),'observer changed truth labels/water path')
    need(a['arrival_diagnostic'] is not None and b['arrival_diagnostic'] is None,'arrival sidecar placement')
    return {'schema':'i3-origin-arrival-masked-pair-cold/v1','status':'DEV_MATCHED_ARRIVAL_OBSERVER_PARITY_WITNESSED',
            'steps':a['steps'],'arrival_native_head':a['native_head'],'control_native_head':b['native_head'],
            'arrival_diagnostic':a['arrival_diagnostic'],'current_truth_counts':a['origin_truth']['counts'],
            'scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED',
            'scope':'NATIVE_OBSERVER_PARITY_AND_PLANNED_ARRIVAL_DIAGNOSTIC_ONLY_NOT_POLICY_PERFORMANCE'}
