"""Read-only link between personal paid epochs and physical observation ticks.

Caller must first verify native, private-settlement and truth chains. This
additional audit independently traces observed stamps and the eight stored
transition slots. No policy, forecasting, native replay, or hidden clock use.
"""
from collections import Counter
def need(x,msg):
    if not x:raise ValueError(msg)
def audit_clock(out):
    trace=out['trace'];truth=out['private_origin_truth_witness']['rows']
    need(len(trace)==len(truth)==out['steps_lived'],'clock roster')
    epoch=0;stamp=None;slots=[None]*8;cursor=0
    counts=Counter();stored=[];measured=[]
    for t,(r,w) in enumerate(zip(trace,truth),1):
        bit=w['primitive']['origin_wet'];d=r['info']['dev_personal_transition']
        need(r['t']==t and w['primitive']['t']==t and type(bit) is bool,'trace truth clock')
        counts['settled_ticks']+=1
        if d['refresh']!='PAID':
            need(d['refresh']=='UNFUNDED' and 'memory' not in d and 'optional' not in d,'unfunded private epoch')
            counts['unfunded_epoch_ticks']+=1
            continue
        epoch+=1;m=d['memory'];need(m['paid_epoch']==epoch,'paid epoch chain')
        counts['paid_epochs']+=1
        if m['origin_visible']:
            retained_bit=m['current_retained_bit'];need(type(retained_bit) is bool,'paid visible origin bit')
            counts['visible_truth_mismatches']+=int(retained_bit!=bit)
            counts['visible_false_dry']+=int(bit and not retained_bit)
            counts['visible_false_wet']+=int(not bit and retained_bit)
            old=stamp;stamp=(t,epoch,retained_bit,bit)
            op=m['storage_status'];counts['visible_ticks']+=1
            if old is None:
                need(op=='NO_PRIOR_PAID_STAMP' and m['stored_transition'] is None,'initial stamp')
            elif op=='STORED':
                pg=epoch-old[1];wg=t-old[0]
                need(0<pg<=wg and m['stored_transition']==[pg,old[2],retained_bit],'stored elapsed age')
                row={'start_tick':old[0],'end_tick':t,'paid_gap':pg,'world_gap':wg,'previous_bit':old[2],'current_bit':retained_bit,'previous_truth_bit':old[3],'current_truth_bit':bit}
                slots[cursor]=row;cursor=(cursor+1)%8;stored.append(row);counts['stored_transitions']+=1
                counts['stored_clock_mismatches']+=int(pg!=wg)
                counts['stored_perceptual_mismatch']+=int(old[2]!=old[3] or retained_bit!=bit)
            else:need(op=='STORE_UNFUNDED' and m['stored_transition'] is None,'unfunded storage')
        else:
            need(m['origin_known']==(stamp is not None) and m['storage_status']=='NOT_DIRECTLY_VISIBLE' and m['stored_transition'] is None,'nonvisible stamp')
        o=d.get('optional')
        if o is None or o['status']!='MEASURED':continue
        need(not m['origin_visible'] and stamp is not None,'measured unknown/visible origin')
        q=o['raw_paid_estimate'];pg=epoch-stamp[1];wg=t-stamp[0]
        need(0<pg<=wg and q['paid_epoch_gap']==pg and q['previous_bit'] is stamp[2] and q['slots_inspected']==8,'query age')
        retained=[s for s in slots if s is not None and (s['paid_gap'],s['previous_bit'])==(pg,stamp[2])]
        need(q['support']==len(retained) and q['wet']==sum(s['current_bit'] for s in retained),'matched slot replay')
        mismatched=sum(s['world_gap']!=wg for s in retained)
        counts['measurements']+=1;counts['query_clock_mismatches']+=int(pg!=wg);counts['retained_slot_clock_mismatches']+=mismatched
        counts['measurements_with_world_gap_mismatch']+=int(mismatched>0)
        counts['supported_measurements']+=int(q['support']>=2)
        measured.append({'t':t,'paid_gap':pg,'world_gap':wg,'last_visible_tick':stamp[0],'previous_bit':stamp[2],'previous_truth_bit':stamp[3],'origin_bit':bit,
                         'support':len(retained),'retained_world_gaps':[s['world_gap'] for s in retained],'mismatched_world_gap_slots':mismatched})
    for k in ('settled_ticks','unfunded_epoch_ticks','paid_epochs','visible_ticks','visible_truth_mismatches','visible_false_dry','visible_false_wet','stored_transitions','stored_clock_mismatches','stored_perceptual_mismatch','measurements','query_clock_mismatches','retained_slot_clock_mismatches','measurements_with_world_gap_mismatch','supported_measurements'):counts.setdefault(k,0)
    need(counts['settled_ticks']==counts['unfunded_epoch_ticks']+counts['paid_epochs'],'epoch denominators')
    return {'scope':'OBSERVED_PRIVATE_EPOCH_VS_PHYSICAL_TICK_LINK_NOT_POLICY_GAIN','counts':dict(counts),'stored':stored,'measured':measured}
