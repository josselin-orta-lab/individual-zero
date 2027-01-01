"""Matched marginal masked truth observer versus masked control.
Both pay identical component costs; only detached label observer differs.
"""
import json
from .native_cold import verify_original,exact,need,TRUTH_POLICY,CONTROL_POLICY

def verify_pair(raw_truth,expected_truth,raw_control,expected_control):
    a=verify_original(raw_truth,expected_truth);b=verify_original(raw_control,expected_control)
    ea,eb=expected_truth['review'],expected_control['review'];need(ea['policy']==TRUTH_POLICY and eb['policy']==CONTROL_POLICY and ea['arm_index']!=eb['arm_index'] and exact({k:v for k,v in ea.items() if k not in ('arm_index','policy')},{k:v for k,v in eb.items() if k not in ('arm_index','policy')}),'matched masked review differs')
    x,y=json.loads(raw_truth),json.loads(raw_control)
    need(exact(x['trace'],y['trace']) and exact(x['observer_full_competition'],y['observer_full_competition']) and exact(x['observer_decision_diagnostics'],y['observer_decision_diagnostics']),'observer changed native decision trace')
    for k in ('steps_lived','terminal','death_causes','actions','drinks','meals','first_drink_step','final_body','cognitive_accounting','observer_internal_position','outcome_model_sha256','spatial_beliefs_sha256','retained_outcome_learning_updates','shadow_discarded_outcome_updates'):need(exact(x[k],y[k]),'observer changed native endpoint '+k)
    sx,sy=x['private_perceptual_feedback_settlement']['rows'],y['private_perceptual_feedback_settlement']['rows'];need(len(sx)==len(sy),'observer changed marginal settlement roster')
    comparable=('t','capture_sha256','pre_native_state_sha256','post_native_state_sha256','info_sha256','before','after_decision','after_settlement','storage','query','route','physical_body','dead','feedback_before','feedback_after_decision','feedback_after_settlement','pre_world_pos','relative_position','post_world_pos')
    for u,v in zip(sx,sy):need(all(exact(u[k],v[k]) for k in comparable),'observer changed marginal state witness')
    need(exact(a['receipt_semantics'],b['receipt_semantics']) and exact(a['personal_feedback_diagnostic'],b['personal_feedback_diagnostic']),'observer changed private feedback receipts or readout')
    need(exact({k:v for k,v in a['water_path'].items() if k!='status'},{k:v for k,v in b['water_path'].items() if k!='status'}),'observer changed physical water path')
    need(a['external_diagnostic'] is not None and b['external_diagnostic'] is None,'detached marginal truth placement')
    return {'schema':'i3-origin-perceptual-feedback-masked-pair-cold/v1','status':'DEV_MATCHED_PERCEPTUAL_FEEDBACK_OBSERVER_PARITY_WITNESSED','steps':a['steps'],'truth_native_head':a['native_head'],'control_native_head':b['native_head'],'external_diagnostic':a['external_diagnostic'],'personal_feedback_diagnostic':a['personal_feedback_diagnostic'],'receipt_semantics':a['receipt_semantics'],'scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED','scope':'NATIVE_OBSERVER_PARITY_AND_SEPARATE_PAID_PERSONAL_EXTERNAL_DIAGNOSTICS_NO_POLICY_GAIN'}
