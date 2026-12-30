"""First mixed history state before label; first motor return and immediate paid capture.

Descriptive fixed-pair errors only. No fitting, retrospective selector change,
second inference, action intervention, causal or general accuracy claim.
"""
from collections import Counter
from .phase_contract import need
from tools.i3_history_representation_cold import pvalue

def coverage(unit,rows,native):
    trace=native['trace'];res=native['observer_resource_acquisition']['steps'];origin=unit['origin_world'];terminal=native['terminal'];need(len(rows)==len(trace)==len(res) and terminal in ('dead','censored'),'profile/native coverage roster differs')
    for i,(r,n,o) in enumerate(zip(rows,trace,res),1):need(r['tick']==i==n['t']==o['step'] and r['before_refresh']['personal_position']==o['personal_position'],'profile/native chronological identity differs')
    i=next((k for k,r in enumerate(rows) if r['refresh'] is not None and r['after_decision']['map_known'] and not r['after_decision']['target_visible'] and 0<r['after_decision']['hist_water_belief']<1),None)
    empty={'candidate':None,'return_motor_tick':None,'capture_tick':None,'label':None,'descriptive_errors':None,'terminal':terminal,'scope':'FIXED_FIRST_MIXED_HISTORY_AND_FIRST_RETURN_PAID_CAPTURE_DESCRIPTIVE_ONLY'}
    if i is None:return empty|{'status':'NO_ELIGIBLE_OPPORTUNITY_'+terminal.upper()}
    r=rows[i];s=r['after_decision'];t=r['tick'];last=r['last_paid_observation_before'];age=r['previous_observation_age_ticks'];bit=s['map_water'];p=pvalue(s)
    need(type(last) is int and 1<=last<t and age==t-last and type(bit) is bool and sum(abs(v) for v in s['personal_position'])>=2 and rows[last-1]['refresh'] is not None and rows[last-1]['after_decision']['target_visible'],'candidate previous paid observation differs')
    epochs=sum(z['refresh'] is not None for z in rows[last:i+1]);need(epochs==1 and epochs<=age,'first mixed nonvisible candidate must be first paid epoch since last direct observation')
    reads=r['presence_reads'];need(all(q['value']==p for q in reads),'candidate actual probability differs')
    candidate={'tick':t,'pre_personal_position':s['personal_position'],'last_paid_observation_tick':last,'last_retained_bit':bit,'historical_belief':s['hist_water_belief'],'reference_presence_value':p,'actual_presence_read':bool(reads),'actual_presence_read_callers':[q['caller'] for q in reads],'target_paid_score':r['score'] is not None,'target_admitted':r['target_admitted'],'age_ticks':age,'age_paid_perception_epochs':epochs,'age_axes_differ':age!=epochs,'p_differs_last_bit':p!=float(bit),'history_observations':s['hist_count']}
    base=empty|{'candidate':candidate};k=next((j for j in range(i,len(trace)) if trace[j]['pos']==origin),None)
    if k is None:return base|{'status':'NO_MOTOR_RETURN_'+terminal.upper()}
    rt=k+1;need(res[k]['personal_position']!=[0,0] and trace[k]['action']=='se_deplacer','first return motor identity differs');base=base|{'return_motor_tick':rt}
    if k+1==len(rows):return base|{'status':'RETURN_AT_TERMINAL_WITHOUT_CAPTURE_'+terminal.upper()}
    j=k+1;q=rows[j];o=res[j];need(q['tick']==rt+1 and o['personal_position']==[0,0],'immediate return capture identity differs');base=base|{'capture_tick':q['tick']}
    if q['refresh'] is None:return base|{'status':'FIRST_RETURN_CAPTURE_UNFUNDED'}
    v=q['after_decision'];need(v['target_visible'] and v['personal_position']==[0,0] and type(o['capture_here_water']) is bool and v['map_water']==o['capture_here_water'],'actual direct paid label differs')
    y=float(v['map_water']);bp=(p-y)**2;bb=(float(bit)-y)**2;ap=abs(p-y);ab=abs(float(bit)-y)
    return base|{'status':'PAID_DIRECT_WET' if v['map_water'] else 'PAID_DIRECT_DRY','label':v['map_water'],'descriptive_errors':{'reference_brier':bp,'retained_bit_brier':bb,'bit_minus_reference_brier':bb-bp,'reference_absolute_error':ap,'retained_bit_absolute_error':ab,'bit_minus_reference_absolute_error':ab-ap}}

def group_coverage(pairs,complete):
    cells=[]
    for block in ('primary','technical-repeat'):
        for root in ('compact3x2','compact4x2'):
            rr=[p for p in pairs if p['pair'].startswith(block+'/'+root+'/')];c=Counter();ages=set();label_ages=set();contrasts=0;axis_gaps=0;actual_reads=0;candidate_values=set();labels=[];contrasted_labels=[];errors=[]
            for p in rr:
                x=p['return_support'];c[x['status']]+=1;v=x['candidate']
                if v is not None:ages.add(v['age_ticks'])
                if x['label'] is not None:
                    need(type(x['label']) is bool and v is not None,'unbound future direct label');labels.append(x['label']);label_ages.add(v['age_ticks']);candidate_values.add(v['reference_presence_value']);contrasts+=int(v['p_differs_last_bit']);axis_gaps+=int(v['age_axes_differ']);actual_reads+=int(v['actual_presence_read']);errors.append(x['descriptive_errors'])
                    if v['p_differs_last_bit']:contrasted_labels.append(x['label'])
            cells.append({'block':block,'root':root,'pairs':len(rr),'dispositions':dict(sorted(c.items())),'both_future_direct_labels':len(rr)==4 and set(labels)=={False,True},'both_labels_with_presence_bit_contrast':len(rr)==4 and set(contrasted_labels)=={False,True},'descriptive_labelled_errors':errors,'candidate_tick_age_values':sorted(ages),'labelled_tick_age_values':sorted(label_ages),'labelled_presence_values':sorted(candidate_values),'labelled_presence_differs_last_bit':contrasts,'labelled_tick_epoch_age_gaps':axis_gaps,'labelled_actual_native_presence_reads':actual_reads})
    roots=[root for root in ('compact3x2','compact4x2') if complete and all(c['both_labels_with_presence_bit_contrast'] for c in cells if c['root']==root)]
    # Age support and actual reads are deliberately separate from the predeclared mixed contrast gate.
    return {'status':'DEV_NONPERIODIC_MIXED_RETURN_CONTRAST_COVERAGE_PASS' if roots else 'DEV_NONPERIODIC_MIXED_RETURN_CONTRAST_INSUFFICIENT_COVERAGE','covered_roots':roots,'cells':cells,'presence_vs_bit_support_roots':roots,'age_variation_support_roots':[root for root in roots if all(len(c['labelled_tick_age_values'])>=2 for c in cells if c['root']==root)],'tick_epoch_separation_roots':[root for root in roots if all(c['labelled_tick_epoch_age_gaps']>0 for c in cells if c['root']==root)],'scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED'}
