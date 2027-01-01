"""Score only actual paid marginal estimates at their planned physical target.
No future label sent to Mind, no actual visit claim, no policy comparison.
"""
import math
from i3.runtime.personal_transition_truth_observer import cold_verify,digest,need
from tools.i3_origin_arrival_v2_dev.score_arrival import scheduled
EST=('baseline_p','marginal_raw_p','marginal_beta11_p')

def score_life(*,witness,external,settled_rows,trace,world,native_terminal_head,terminal,steps_lived):
    context={k:external[k] for k in ('manifest_id','admission_receipt_sha256','world_sha256','origin_world')};audit=cold_verify(witness,context,settled_rows,native_terminal_head,terminal,steps_lived);need(len(trace)==steps_lived and digest(world)==external['world_sha256'],'world/trace pin');seq=scheduled(world,external['horizon'])
    for t,w in enumerate(witness['rows'],1):
        prim=w['primitive']
        if prim['status']=='OBSERVED_PREDECISION_WORLD_BIT':need(prim['origin_wet'] is seq[t-1],'exact actual stock timeline differs')
    counts={k:0 for k in ('settled_ticks','no_optional_offer','optional_not_measured','measured_insufficient_support','supported_geometry_ineligible','supported_out_of_horizon','supported_schedule_labeled','schedule_labeled_actual_future_observed','schedule_labeled_actual_future_unavailable','schedule_labeled_beyond_native_terminal','schedule_labeled_current_truth_available','schedule_labeled_current_truth_unavailable')};rows=[]
    for t,(r,s) in enumerate(zip(trace,settled_rows),1):
        need(r['t']==s['t']==t and digest(r['info'])==s['info_sha256'],'occurrence binding');q=r['info']['dev_personal_perceptual_feedback']['query'];counts['settled_ticks']+=1
        if q['status']=='NOT_OFFERED':counts['no_optional_offer']+=1;continue
        if q['status']!='MEASURED':counts['optional_not_measured']+=1;continue
        v=q['raw_receipt'];n,wet=v['support'],v['wet'];need(type(n) is int and type(wet) is int and 0<=wet<=n<=28 and v['slots_inspected']==8 and 1<=n<=8,'paid slot counts')
        if n<2:need(v['empirical_p'] is None and v['beta11_p'] is None,'insufficient support fabricated');counts['measured_insufficient_support']+=1;continue
        p=q['baseline_p'];emp=v['empirical_p'];beta=v['beta11_p'];need(emp==wet/n and beta==(wet+1)/(n+2) and q['used_p']==p,'marginal estimate semantics');move=v['planned_moves'];arrival=t+move;dist=sum(abs(x) for x in s['relative_position'])
        if dist<2 or move!=dist:counts['supported_geometry_ineligible']+=1;continue
        target=arrival-1
        if target>external['horizon']:counts['supported_out_of_horizon']+=1;continue
        actual=None;future_head=None;label=seq[target-1];counts['supported_schedule_labeled']+=1
        if target>steps_lived:status='SCHEDULE_ONLY_BEYOND_NATIVE_TERMINAL';counts['schedule_labeled_beyond_native_terminal']+=1
        else:
            f=witness['rows'][target-1];future_head=f['head'];primitive=f['primitive'];need(primitive['t']==target,'future truth occurrence')
            if primitive['status']=='OBSERVED_PREDECISION_WORLD_BIT':actual=primitive['origin_wet'];need(actual is label,'future bit differs');status='ACTUAL_FUTURE_CAPTURE_BIT_OBSERVED';counts['schedule_labeled_actual_future_observed']+=1
            else:status='ACTUAL_FUTURE_CAPTURE_UNAVAILABLE';counts['schedule_labeled_actual_future_unavailable']+=1
        now=witness['rows'][t-1];current=now['primitive']['origin_wet'];counts['schedule_labeled_current_truth_available' if current is not None else 'schedule_labeled_current_truth_unavailable']+=1
        estimates={'baseline_p':p,'marginal_raw_p':emp,'marginal_beta11_p':beta}
        rows.append({'t':t,'private_settlement_head':s['head'],'arrival_target':arrival,'perceptual_target':target,'travel_moves':move,'elapsed_gap':v['elapsed_gap'],'perceptual_gap':v['arrival_gap']-1,'support':n,'wet':wet,'current_truth_bit':current,'current_truth_head':now['head'],'scheduled_future_bit':label,'actual_future_bit':actual,'actual_future_truth_head':future_head,'actual_future_status':status,**estimates,'scheduled_future_squared_errors':{k:(estimates[k]-int(label))**2 for k in EST}})
    need(sum(counts[k] for k in ('no_optional_offer','optional_not_measured','measured_insufficient_support','supported_geometry_ineligible','supported_out_of_horizon','supported_schedule_labeled'))==counts['settled_ticks'],'coverage denominator')
    sums={k:math.fsum(r['scheduled_future_squared_errors'][k] for r in rows) for k in EST}
    actual=[r for r in rows if r['actual_future_bit'] is not None]
    return {'actual_external_mse':{k:math.fsum((r[k]-int(r['actual_future_bit']))**2 for r in actual)/len(actual) for k in EST} if actual else None,'schema':'i3-internal-dev-perceptual-feedback-external-target-diagnostic/v1','scope':'DETACHED_ELIGIBLE_PAID_QUERY_NOMINAL_PERCEPTUAL_TARGET_NOT_NECESSARILY_REGISTERED_NO_ACTUAL_VISIT_OR_POLICY_GAIN','truth_audit':audit,'counts':counts,'scheduled_future_mse':{k:v/len(rows) for k,v in sums.items()} if rows else None,'rows':rows,'scientific_verdict':'NOT_ISSUED'}
