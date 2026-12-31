"""Prospective paired descriptive readout. No engine import or native execution."""
import collections,hashlib,json,math,sys
from pathlib import Path
ARMS=('scattered-stock','clustered-stock')
EST=('baseline_p','empirical_q','support_shrunk_q')
BLOCKS=('primary','technical-repeat');ROOTS=('compact3x2','compact4x2');ECOLOGIES=('persistent-alternative','intermittent-alternative')
def need(x,msg):
    if not x:raise ValueError(msg)
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()+b'\n'
def h(raw):return hashlib.sha256(raw).hexdigest()
def mean(xs):return math.fsum(xs)/len(xs) if xs else None
def signs(xs):return {k:sum((x is None if k=='undefined' else x is not None and (x<0 if k=='lower' else x>0 if k=='higher' else x==0)) for x in xs) for k in ('lower','equal','higher','undefined')}
def one_arm(v):
    n=v['supported_truth_labels'];s=v['squared_error_sums'];m=v['mean_squared_errors']
    need(type(n) is int and n>=0 and set(s)==set(EST) and all(type(x) in (int,float) and math.isfinite(x) and 0<=x<=n for x in s.values()),'estimator denominator')
    need((n==0)==(m is None),'empty denominator')
    need(m is None or set(m)==set(EST) and all(type(m[k]) in (float,int) and math.isclose(m[k],s[k]/n,abs_tol=1e-12,rel_tol=0) for k in EST),'estimator sum/mean')
    dq=None if not n else m['empirical_q']-m['baseline_p'];ds=None if not n else m['support_shrunk_q']-m['baseline_p']
    need(dq==v['raw_minus_baseline'] and ds==v['shrink_minus_baseline'],'retained differences')
    return {'supported_labels':n,'settled_ticks':v['steps'],'terminal':v['terminal'],'paid_measurements':v['counts']['MEASURED'],
            'squared_error_sums':s,'mean_squared_errors':m,'dq':dq,'ds':ds,
            'assigned_predecision_wet_ticks':v['assigned_predecision_wet_ticks'],
            'assigned_predecision_lag1_agreement':v['assigned_predecision_lag1_agreement'],
            'observed_predecision_lag1_agreement':v['observed_predecision_lag1_agreement'],
            'clock_counts':v['clock_counts']}
def reduce(raw,expected_sha):
    need(h(raw)==expected_sha,'cold byte pin');x=json.loads(raw);need(canon(x)==raw,'noncanonical cold')
    need(x['schema']=='i3-stock-predictability-cohort-cold/v1' and x['scientific_verdict']=='NOT_ISSUED' and x['external_independence']=='NOT_ESTABLISHED' and x['assigned']==64,'cohort scope')
    pairs={};cell_rows=collections.defaultdict(list)
    for p in x['pairs']:
        key=(p['block'],p['root'],p['ecology']);name=p['pair']
        need(key[0] in BLOCKS and key[1] in ROOTS and key[2] in ECOLOGIES and name in {'/'.join(key)+f'/r{i}' for i in range(4)} and name not in pairs,'pair roster')
        if p['status']=='DEV_MATCHED_STOCK_INPUTS_AND_WATER_PATHS_WITNESSED' and 'custody' not in p:
            a,b=(one_arm(p[v]) for v in ARMS)
            need(a['assigned_predecision_wet_ticks']==b['assigned_predecision_wet_ticks'],'assigned wet count differs')
            q=None if a['dq'] is None or b['dq'] is None else b['dq']-a['dq']
            s=None if a['ds'] is None or b['ds'] is None else b['ds']-a['ds']
            row={'pair':name,'cell':list(key),'status':p['status'],'arms':{ARMS[0]:a,ARMS[1]:b},'Dq':q,'Ds':s}
        else:row={'pair':name,'cell':list(key),'status':p['status'],'arms':None,'Dq':None,'Ds':None}
        pairs[name]=row;cell_rows[key].append(row)
    cells=[]
    for block in BLOCKS:
        for root in ROOTS:
            for ecology in ECOLOGIES:
                key=(block,root,ecology)
                for i in range(4):
                    name='/'.join(key)+f'/r{i}'
                    if name not in pairs:
                        row={'pair':name,'cell':list(key),'status':'NO_COMPLETE_PAIR_REPORT','arms':None,'Dq':None,'Ds':None};pairs[name]=row;cell_rows[key].append(row)
                rows=cell_rows[key];need(len(rows)==4,'cell roster')
                comparable=[r for r in rows if r['Dq'] is not None]
                need(all((r['Dq'] is None)==(r['Ds'] is None) for r in rows),'secondary denominator')
                q=[r['Dq'] for r in comparable];s=[r['Ds'] for r in comparable]
                cell={'cell':list(key),'assigned_pairs':4,'comparable_pairs':len(comparable),
                      'mean_Dq_equal_pairs':mean(q),'mean_Ds_equal_pairs':mean(s),
                      'Dq_signs':signs([r['Dq'] for r in rows]),'Ds_signs':signs([r['Ds'] for r in rows]),
                      'mean_arm_dq_equal_comparable_pairs':{a:mean([r['arms'][a]['dq'] for r in comparable]) for a in ARMS},
                      'mean_arm_ds_equal_comparable_pairs':{a:mean([r['arms'][a]['ds'] for r in comparable]) for a in ARMS}}
                cell['raw_dev_screen']=len(comparable)>=3 and cell['mean_Dq_equal_pairs']<0 and cell['mean_arm_dq_equal_comparable_pairs'][ARMS[1]]<0
                cells.append(cell)
    complete=x['sealed']==64 and x['complete_pairs']==32 and x['status']=='DEV_STOCK_PREDICTABILITY_SUPPORTED_LABEL_COVERAGE_PASS'
    need(len(pairs)==32 and sum(p['arms'] is not None for p in pairs.values())==x['complete_pairs'],'pair completion counters')
    return {'schema':'i3-stock-predictability-paired-descriptive-readout/v1','cold_sha256':expected_sha,'scope':'POST_COLD_FIXED_PAIRED_SCREEN_NOT_INDEPENDENT_SAMPLE_CAUSAL_EFFECT_OR_ADAPTIVE_EFFICACY',
            'cold_status':x['status'],'complete_cold_coverage':complete,'raw_dev_screen':bool(complete and all(c['raw_dev_screen'] for c in cells)),
            'cells':cells,'pairs':[pairs[k] for k in sorted(pairs)],'scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED'}
if __name__=='__main__':
    source,pin,out=sys.argv[1:]
    obj=reduce(Path(source).read_bytes(),pin)
    with Path(out).open('xb') as f:f.write(canon(obj))
