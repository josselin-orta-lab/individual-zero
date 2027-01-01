"""Engineering readout draft: complete external labels versus paid personal returns.
No pooling criterion, no adaptive or native cost claim. Source: paired cold reports.
"""
from collections import Counter,defaultdict
from fractions import Fraction as F
def need(x,m):
    if not x:raise ValueError(m)
def phase(t):return 1 if t<=12 else 2 if t<=30 else 3
def mean(xs):
    xs=list(xs);return sum(xs,F(0))/len(xs) if xs else None
def fmt(x):return None if x is None else {'exact':str(x),'decimal':float(x)}
def primary(z):
    s,t=z['source_paid_capture'],z['target_capture']
    return z['defined_forecast'] and z['gap']==2 and s>=13 and t>=13 and t<=48 and phase(s)==phase(t)
def join(pair):
    ext=pair['external_diagnostic'];pr=pair['personal_feedback_diagnostic'];need(pair['status']=='DEV_MATCHED_PERCEPTUAL_FEEDBACK_OBSERVER_PARITY_WITNESSED' and ext is not None,'matched truth pair')
    x={r['t']:r for r in ext['rows']};need(len(x)==len(ext['rows']),'duplicate external issue')
    rows=[]
    for z in pr['rows']:
        t=z['issue_tick'];e=x.pop(t,None);need((e is not None)==(z['defined_forecast'] and z['target_capture']<=48),'external roster')
        a=None
        if e is not None:
            need(e['perceptual_target']==z['target_capture'] and e['perceptual_gap']==z['gap'] and e['arrival_target']==z['arrival_target'] and e['support']==z['support'] and t-e['elapsed_gap']==z['source_paid_capture'],'same occurrence')
            if e['actual_future_bit'] is not None:
                need(type(e['actual_future_bit']) is bool,'typed actual label');y=int(e['actual_future_bit']);n,w=e['support'],e['wet']
                a={'baseline':(F(str(e['baseline_p']))-y)**2,'native_marginal':(F(w+1,n+2)-y)**2,'constant':F(1,4)}
        loss=None;sensor_disagreement=None
        if z['disposition']=='SETTLED_PERSONAL_PAID_CAPTURE':
            need(z['target_storage_status']=='STAMP_STORED' and z['squared_error'] is not None,'paid personal identity')
            loss=F(z['squared_error'])
            if a is not None:
                need(type(z['paid_bit']) is bool and loss==(F(e['wet']+1,e['support']+2)-int(z['paid_bit']))**2,'paid personal subjective score mismatch')
                sensor_disagreement=z['paid_bit'] is not e['actual_future_bit']
        else:need(z['squared_error'] is None,'unsettled feedback scored')
        rows.append(dict(z,pair=pair['pair'],block=pair['block'],profile=pair['profile'],external_loss=a,personal_loss=loss,sensor_disagreement=sensor_disagreement))
    need(not x,'unexpected external rows')
    return rows
def reduce_rows(rows):
    by=defaultdict(list)
    for z in rows:by[z['pair']].append(z)
    ext=[z for z in rows if z['external_loss'] is not None];paid=[z for z in rows if z['personal_loss'] is not None]
    e=defaultdict(list);p=defaultdict(list)
    for z in ext:e[z['pair']].append(z)
    for z in paid:p[z['pair']].append(z)
    keys=('baseline','native_marginal','constant')
    return {'measured_queries':len(rows),'defined_forecasts':sum(z['defined_forecast'] for z in rows),'external_actual_labels':len(ext),'external_pairs':len(e),'external_equal_pair_mse':{k:fmt(mean(mean(z['external_loss'][k] for z in v) for v in e.values())) for k in keys},
            'paid_returns':len(paid),'paid_with_external_label':sum(z['sensor_disagreement'] is not None for z in paid),'personal_external_bit_disagreements':sum(z['sensor_disagreement'] is True for z in paid),'paid_return_pairs':len(p),'distinct_paid_captures':len({(z['pair'],z['target_capture']) for z in paid}),'conditional_personal_equal_pair_mse':fmt(mean(mean(z['personal_loss'] for z in v) for v in p.values())),
            'paid_target_opportunities':sum(z['defined_forecast'] and z['target_storage_status']=='STAMP_STORED' for z in rows),'dispositions':dict(sorted(Counter(z['disposition'] for z in rows).items())),'target_storage':dict(sorted(Counter(z['target_storage_status'] for z in rows).items()))}
def reduce(pairs,expected_per_cell=32):
    need(type(expected_per_cell) is int and expected_per_cell>0,'pair gate')
    cells=[];all_rows=[];need(len({p['pair'] for p in pairs})==len(pairs)==10*expected_per_cell,'pair roster')
    for b in ('primary','technical-repeat'):
        for d in ('stable-low-prevalence','balanced-prevalence','stable-high-prevalence','switch-low-high-prevalence','switch-high-low-prevalence'):
            pp=[p for p in pairs if (p['block'],p['profile'])==(b,d)];need(len(pp)==expected_per_cell,'cell pair roster')
            rows=[z for p in pp for z in join(p)];all_rows.extend(rows);r=reduce_rows([z for z in rows if primary(z)])
            cells.append({'block':b,'profile':d,'assigned_pairs':len(pp),'all_measured':reduce_rows(rows),'primary_post_both_same_segment_gap2':r,'engineering_feedback_coverage':r['paid_returns']>=8 and r['paid_return_pairs']>=4})
    return {'schema':'i3-personal-perceptual-feedback-local-paid-skill-distinct-post-stop-engineering-readout/v1','scope':'EXTERNAL_ELIGIBLE_ACTUAL_AND_CONDITIONAL_PAID_PERSONAL_SEPARATE_SENSOR_DISAGREEMENT_NO_ADAPTIVE_OR_CAUSAL_CLAIM','scientific_verdict':'NOT_ISSUED','cells':cells,'total_measured_rows':len(all_rows),'coverage_only_all_ten':all(z['engineering_feedback_coverage'] for z in cells)}
