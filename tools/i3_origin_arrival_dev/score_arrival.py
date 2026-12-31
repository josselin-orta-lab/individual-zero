"""Cold diagnostic: existing current-information estimates at planned arrival.

The future label is from a preregistered exogenous stock timeline, not a
counterfactual completed trip. Actual future capture is separate. This does
not estimate a new horizon-conditioned policy or feed future data to Mind.
Caller must already verify native manifest, settlement, work and source pins.
"""
from i3.runtime.personal_transition_arrival_observer import cold_verify as verify_arrival
from i3.runtime.personal_transition_truth_observer import cold_verify as verify_truth,digest,need
from tools.i3_origin_truth_dev.score_truth import supported_estimate
EST=('baseline_p','empirical_q','support_shrunk_q')
def scheduled(world,horizon):
    need(type(horizon) is int and 1<=horizon<=64,'fixed horizon')
    origin=world['spawn'];sources=[v for p,v in world['water'] if p==origin]
    need(len(sources)==1,'origin source')
    source=sources[0]
    need(set(source)=={'stock','max_stock','restock_every','gain'} and type(source['stock']) is int and source['stock'] in (0,1) and source['max_stock']==1 and source['restock_every']==0,'unsupported origin stock class')
    events={}
    for event in world['changes']:
        need(type(event) is list and len(event)==4,'stock event shape')
        tick,kind,pos,bit=event
        need(type(tick) is int and 1<=tick<=horizon and kind=='water_stock' and type(bit) is int and bit in (0,1),'unsupported exogenous event')
        if pos==origin:
            need(tick not in events,'duplicate origin stock event')
            events[tick]=bit
    need(set(events)==set(range(1,horizon+1)),'incomplete scheduled origin stock')
    # Change at physical tick k applies after motor, before capture k+1.
    return [bool(source['stock'])]+[bool(events[k]) for k in range(1,horizon+1)]
def score_life(*,arrival_witness,truth_witness,external,settled_rows,trace,world,native_terminal_head,terminal,steps_lived):
    audit=verify_arrival(arrival_witness,external,settled_rows,native_terminal_head,terminal,steps_lived)
    tw=verify_truth(truth_witness,{k:external[k] for k in ('manifest_id','admission_receipt_sha256','world_sha256','origin_world')},settled_rows,native_terminal_head,terminal,steps_lived)
    need(world['spawn']==external['origin_world'] and digest(world)==external['world_sha256'] and len(trace)==steps_lived,'world/trace pin')
    seq=scheduled(world,external['horizon'])
    # Every actual available current/arrival predecision bit must agree with
    # this restricted schedule. Unavailable observations remain unavailable.
    for t,w in enumerate(truth_witness['rows'],1):
        primitive=w['primitive']
        if primitive['status']=='OBSERVED_PREDECISION_WORLD_BIT':
            need(primitive['origin_wet'] is seq[t-1],'actual predecision bit vs exact schedule')
    counts={k:0 for k in ('settled_ticks','no_optional_offer','optional_not_measured','measured_insufficient_support','supported_missing_offset','supported_out_of_horizon','supported_schedule_labeled','schedule_labeled_actual_future_observed','schedule_labeled_actual_future_unavailable','schedule_labeled_beyond_native_terminal','schedule_labeled_current_truth_available','schedule_labeled_current_truth_unavailable')}
    sums={k:0. for k in EST};current_common={k:0. for k in EST};future_common={k:0. for k in EST};rows=[]
    for t,(r,s,ar) in enumerate(zip(trace,settled_rows,arrival_witness['rows']),1):
        need(r['t']==t and s['t']==t and digest(r['info'])==s['info_sha256'],'native trace/settlement mismatch')
        info=r['info']['dev_personal_transition'];need(info['mode']=='masked','arrival scoring excludes visible policy')
        o=info.get('optional');primitive=ar['primitive'];counts['settled_ticks']+=1
        if o is None:
            need(primitive['status'] in ('NO_OPTIONAL_OFFER','UNAVAILABLE'),'unoffered offset')
            counts['no_optional_offer']+=1;continue
        need(info['target']=='BRANCH_MIX_WITH_OPTIONAL_DISPOSITION' and primitive['status'] in ('FUNDED_TARGET_PLAN_OFFSET','UNAVAILABLE'),'arrival/optional mismatch')
        if primitive['status']=='FUNDED_TARGET_PLAN_OFFSET':
            need(primitive['disposition']==o['status'] and len([v for v in r['info']['observer']['score_witness'] if v['option']=='goto-boire:0,0'])==1,'paid target score missing')
        if o['status']!='MEASURED':
            need(o['raw_paid_estimate'] is None and o['source_entered'] is False,'unmeasured content claims label')
            counts['optional_not_measured']+=1;continue
        need(o['source_entered'] is True and info['refresh']=='PAID','unpaid content label')
        q=supported_estimate(o,info['memory'])
        if q is None:counts['measured_insufficient_support']+=1;continue
        if primitive['status']!='FUNDED_TARGET_PLAN_OFFSET':
            counts['supported_missing_offset']+=1;continue
        arrival=primitive['arrival_tick'];need(arrival==t+primitive['travel_moves'],'physical offset')
        if arrival>external['horizon']:
            counts['supported_out_of_horizon']+=1;continue
        label=seq[arrival-1];counts['supported_schedule_labeled']+=1
        errs={k:(q[k]-int(label))**2 for k in EST}
        for k,v in errs.items():sums[k]+=v
        future_bit=None;future_head=None
        if arrival>steps_lived:
            status='SCHEDULE_ONLY_BEYOND_NATIVE_TERMINAL';counts['schedule_labeled_beyond_native_terminal']+=1
        else:
            future=truth_witness['rows'][arrival-1];f=future['primitive'];future_head=future['head']
            need(f['t']==arrival,'actual future occurrence')
            if f['status']=='OBSERVED_PREDECISION_WORLD_BIT':
                future_bit=f['origin_wet'];need(future_bit is label,'future truth mismatch');status='ACTUAL_FUTURE_CAPTURE_BIT_OBSERVED';counts['schedule_labeled_actual_future_observed']+=1
            else:
                status='ACTUAL_FUTURE_CAPTURE_UNAVAILABLE';counts['schedule_labeled_actual_future_unavailable']+=1
        current=truth_witness['rows'][t-1];current_bit=current['primitive']['origin_wet']
        if current_bit is None:
            counts['schedule_labeled_current_truth_unavailable']+=1
        else:
            counts['schedule_labeled_current_truth_available']+=1
            for k in EST:current_common[k]+=(q[k]-int(current_bit))**2;future_common[k]+=errs[k]
        rows.append({'t':t,'private_settlement_head':s['head'],'arrival_witness_head':ar['head'],'arrival_tick':arrival,'travel_moves':primitive['travel_moves'],
                     'current_truth_bit':current_bit,'current_truth_head':current['head'],'scheduled_future_bit':label,'actual_future_bit':future_bit,
                     'actual_future_truth_head':future_head,'actual_future_status':status,**q,'scheduled_future_squared_errors':errs})
    need(sum(counts[k] for k in ('no_optional_offer','optional_not_measured','measured_insufficient_support','supported_missing_offset','supported_out_of_horizon','supported_schedule_labeled'))==counts['settled_ticks'],'arrival denominator')
    n=counts['supported_schedule_labeled'];m=counts['schedule_labeled_current_truth_available']
    need(n==len(rows)==counts['schedule_labeled_actual_future_observed']+counts['schedule_labeled_actual_future_unavailable']+counts['schedule_labeled_beyond_native_terminal']==m+counts['schedule_labeled_current_truth_unavailable'],'future label denominator')
    means=lambda v,n:{k:x/n for k,x in v.items()} if n else None
    return {'schema':'i3-internal-dev-existing-estimate-arrival-diagnostic/v1','scope':'EXOGENOUS_PLANNED_ARRIVAL_STOCK_NOT_ACTUAL_VISIT_OR_POLICY_GAIN',
            'arrival_audit':audit,'truth_audit':tw,'counts':counts,'scheduled_future_error_sums':sums,'scheduled_future_mse':means(sums,n),
            'same_rows_current_mse':means(current_common,m),'same_rows_future_mse':means(future_common,m),'rows':rows,
            'scientific_verdict':'NOT_ISSUED'}
