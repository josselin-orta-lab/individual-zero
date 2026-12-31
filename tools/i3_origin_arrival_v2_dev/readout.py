"""Frozen descriptive readout of verified observer-pair arrival diagnostics.

No new estimator, future policy input, statistical independence or efficacy.
Compare the same existing paid estimates against current and scheduled
planned-arrival bits on identical rows. Actual future capture is separate.
"""
import collections,hashlib,json,math,sys
from pathlib import Path
from .schedule import BLOCKS,ROOTS,ALTERNATIVES,PATTERNS,REPLICATES
from .score_arrival import EST
def need(x,msg):
    if not x:raise ValueError(msg)
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()+b'\n'
def h(raw):return hashlib.sha256(raw).hexdigest()
def summarize(rows):
    n=len(rows);common=[r for r in rows if r['current_truth_bit'] is not None];m=len(common)
    for r in rows:
        t,d,a=r['t'],r['travel_moves'],r['arrival_tick'];y=r['scheduled_future_bit'];cur=r['current_truth_bit'];obs=r['actual_future_bit'];status=r['actual_future_status']
        need(type(t) is int and t>0 and type(d) is int and d>0 and type(a) is int and a==t+d and type(y) is bool and (cur is None or type(cur) is bool),'timing/label primitive')
        need((status=='ACTUAL_FUTURE_CAPTURE_BIT_OBSERVED' and obs is y) or (status in ('ACTUAL_FUTURE_CAPTURE_UNAVAILABLE','SCHEDULE_ONLY_BEYOND_NATIVE_TERMINAL') and obs is None),'actual future label distinction')
        need(all(type(r[k]) in (int,float) and math.isfinite(r[k]) and 0<=r[k]<=1 and r['scheduled_future_squared_errors'][k]==(r[k]-int(y))**2 for k in EST),'label arithmetic')
    sums=lambda seq,fn:{k:math.fsum(fn(r,k) for r in seq) for k in EST}
    f=sums(rows,lambda r,k:r['scheduled_future_squared_errors'][k]);fc=sums(common,lambda r,k:r['scheduled_future_squared_errors'][k]);cc=sums(common,lambda r,k:(r[k]-int(r['current_truth_bit']))**2)
    mean=lambda s,n:{k:v/n for k,v in s.items()} if n else None
    status=collections.Counter(r['actual_future_status'] for r in rows)
    distance=collections.Counter('1' if r['travel_moves']==1 else '2' if r['travel_moves']==2 else '3' if r['travel_moves']==3 else '4+' for r in rows)
    current_mean=mean(cc,m);future_mean=mean(fc,m)
    return {'schedule_labels':n,'current_same_row_labels':m,'current_vs_future_bit_changed':sum(r['current_truth_bit']!=r['scheduled_future_bit'] for r in common),
            'current_vs_future_bit_equal':sum(r['current_truth_bit']==r['scheduled_future_bit'] for r in common),'actual_future_status_counts':dict(status),'planned_physical_distance_counts':dict(distance),
            'future_mse_all_schedule_labels':mean(f,n),'current_mse_same_rows':current_mean,'future_mse_same_rows':future_mean,
            'raw_minus_baseline_current_same_rows':None if not m else current_mean['empirical_q']-current_mean['baseline_p'],
            'raw_minus_baseline_future_same_rows':None if not m else future_mean['empirical_q']-future_mean['baseline_p']}
def reduce(raw,pin):
    need(h(raw)==pin,'cold SHA pin');x=json.loads(raw);need(canon(x)==raw,'canonical cold')
    need(x['schema']=='i3-origin-arrival-parity-v2-cohort-cold/v1' and x['scientific_verdict']=='NOT_ISSUED' and x['external_independence']=='NOT_ESTABLISHED' and x['assigned']==64,'cohort scope')
    roster={f'{b}/{r}/{a}/{p}/r{i}':(b,r,a,p) for b in BLOCKS for r in ROOTS for a in ALTERNATIVES for p in PATTERNS for i in range(REPLICATES)}
    seen={};allrows=[];cells=collections.defaultdict(list);counts=collections.Counter()
    for pair in x['pairs']:
        name=pair['pair'];key=(pair['block'],pair['root'],pair['alternative'],pair['stock_pattern'])
        need(name in roster and roster[name]==key and name not in seen,'pair identity')
        if pair['status']=='DEV_MATCHED_ARRIVAL_OBSERVER_PARITY_WITNESSED' and 'custody' not in pair:
            d=pair['arrival_diagnostic'];rows=d['rows'];c=d['counts']
            need(d['schema']=='i3-internal-dev-existing-estimate-arrival-diagnostic/v1' and d['scientific_verdict']=='NOT_ISSUED' and len(rows)==c['supported_schedule_labeled'],'arrival receipt')
            need([r['t'] for r in rows]==sorted({r['t'] for r in rows}) and all(1<=r['t']<=pair['steps'] and r['arrival_tick']<=48 for r in rows),'supported occurrence roster')
            s=summarize(rows);need(s['schedule_labels']==len(rows) and s['current_same_row_labels']==c['schedule_labeled_current_truth_available'],'label denominator')
            counts.update(c);allrows.extend(rows);cells[key].append((s,c,rows))
            seen[name]={'pair':name,'cell':list(key),'status':pair['status'],'counts':c,'description':s}
        else:seen[name]={'pair':name,'cell':list(key),'status':pair['status'],'counts':None,'description':None}
    for name,key in roster.items():
        seen.setdefault(name,{'pair':name,'cell':list(key),'status':'NO_COMPLETE_PAIR_REPORT','counts':None,'description':None})
    need(sum(v['description'] is not None for v in seen.values())==x['complete_pairs'],'pair completion')
    strata=[]
    for key in sorted(set(roster.values())):
        records=cells[key];rows=[r for _,_,rr in records for r in rr];c=collections.Counter()
        for _,n,_ in records:c.update(n)
        strata.append({'cell':list(key),'assigned_pairs':REPLICATES,'verified_pairs':len(records),'counts':dict(c),'description':summarize(rows)})
    need(len(strata)==16 and sum(c['description']['schedule_labels'] for c in strata)==len(allrows),'strata denominators')
    return {'schema':'i3-origin-arrival-paired-readout/v1','cold_sha256':pin,'scope':'ONLY_MATCHED_OBSERVER_PARITY_AND_DESCRIPTIVE_TEMPORAL_ALIGNMENT_NO_POLICY_GAIN',
            'cold_status':x['status'],'complete_pairs':x['complete_pairs'],'schedule_label_coverage_complete':x['schedule_label_coverage_complete'],'technical_parity_complete':x['complete_pairs']==32 and x['sealed']==64,
            'counts':dict(counts),'overall_descriptive':summarize(allrows),'strata':strata,'pairs':[seen[k] for k in sorted(seen)],'scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED'}
if __name__=='__main__':
    source,pin,out=sys.argv[1:];report=reduce(Path(source).read_bytes(),pin)
    with Path(out).open('xb') as f:f.write(canon(report))
