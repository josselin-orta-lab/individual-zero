"""Prospective descriptive temporal support and planned arrival scoring only."""
import collections,hashlib,json,math,sys
from pathlib import Path
from .schedule import BLOCKS,ROOTS,ALTERNATIVES,PATTERNS,REPLICATES
from .score_temporal import EST

def need(x,msg):
    if not x:raise ValueError(msg)
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()+b'\n'
def h(raw):return hashlib.sha256(raw).hexdigest()
def summarize(rows):
    status=collections.Counter();travel=collections.Counter();elapsed=collections.Counter();support=collections.Counter();target=collections.Counter();actual=[];current=0;changed=0
    for r in rows:
        t,d,a=r['t'],r['travel_moves'],r['arrival_tick'];y=r['scheduled_future_bit'];obs=r['actual_future_bit'];cur=r['current_truth_bit'];st=r['actual_future_status'];age=r['elapsed_gap'];n=r['support'];w=r['wet']
        need(type(t) is int and t>0 and type(d) is int and d>0 and type(a) is int and a==t+d and type(age) is int and age>0 and r['arrival_gap']==age+d and type(y) is bool and type(n) is int and type(w) is int and 0<=w<=n<=28 and n>=2,'temporal label primitive')
        need((st=='ACTUAL_FUTURE_CAPTURE_BIT_OBSERVED' and obs is y) or (st in ('ACTUAL_FUTURE_CAPTURE_UNAVAILABLE','SCHEDULE_ONLY_BEYOND_NATIVE_TERMINAL') and obs is None),'actual future label distinction')
        need(all(type(r[k]) in (int,float) and math.isfinite(r[k]) and 0<=r[k]<=1 and r['scheduled_future_squared_errors'][k]==(r[k]-int(y))**2 for k in EST),'label arithmetic');need(r['empirical_q']==w/n and r['support_shrunk_q']==(w+2*r['baseline_p'])/(n+2),'estimator arithmetic')
        status[st]+=1;travel[str(d)]+=1;elapsed[str(age)]+=1;support[str(n)]+=1;target[str(age+d)]+=1
        if obs is not None:actual.append(r)
        if cur is not None:need(type(cur) is bool,'current bit type');current+=1;changed+=int(cur!=y)
    mse=lambda ss:{k:math.fsum(r['scheduled_future_squared_errors'][k] for r in ss)/len(ss) for k in EST} if ss else None
    return {'schedule_labels':len(rows),'actual_future_labels':len(actual),'actual_future_status_counts':dict(status),'planned_physical_distance_counts':dict(travel),'elapsed_gap_counts':dict(elapsed),'arrival_gap_counts':dict(target),'support_counts':dict(support),'current_truth_available':current,'current_vs_future_bit_changed':changed,'future_mse_all_schedule_labels':mse(rows),'future_mse_actual_capture_rows':mse(actual)}
def reduce(raw,pin):
    need(h(raw)==pin,'cold SHA pin');x=json.loads(raw);need(canon(x)==raw,'canonical cold')
    need(x['schema']=='i3-origin-temporal-masked-cohort-cold/v1' and x['scientific_verdict']=='NOT_ISSUED' and x['external_independence']=='NOT_ESTABLISHED' and x['assigned']==64,'cohort scope')
    roster={f'{b}/{r}/{a}/{p}/r{i}':(b,r,a,p) for b in BLOCKS for r in ROOTS for a in ALTERNATIVES for p in PATTERNS for i in range(REPLICATES)};seen={};allrows=[];cells=collections.defaultdict(list);counts=collections.Counter()
    for pair in x['pairs']:
        name=pair['pair'];key=(pair['block'],pair['root'],pair['alternative'],pair['stock_pattern']);need(name in roster and roster[name]==key and name not in seen,'pair identity')
        if pair['status']=='DEV_MATCHED_TEMPORAL_OBSERVER_PARITY_WITNESSED' and 'custody' not in pair:
            d=pair['temporal_diagnostic'];rows=d['rows'];c=d['counts'];need(d['schema']=='i3-internal-dev-paid-temporal-arrival-diagnostic/v1' and d['scientific_verdict']=='NOT_ISSUED' and len(rows)==c['supported_schedule_labeled'],'temporal receipt')
            need([r['t'] for r in rows]==sorted({r['t'] for r in rows}) and all(1<=r['t']<=pair['steps'] and r['arrival_tick']<=48 for r in rows),'supported occurrence roster');s=summarize(rows);need(s['schedule_labels']==len(rows) and s['actual_future_labels']==c['schedule_labeled_actual_future_observed'],'label denominator');counts.update(c);allrows.extend(rows);cells[key].append((s,c,rows));seen[name]={'pair':name,'cell':list(key),'status':pair['status'],'counts':c,'description':s}
        else:seen[name]={'pair':name,'cell':list(key),'status':pair['status'],'counts':None,'description':None}
    for name,key in roster.items():seen.setdefault(name,{'pair':name,'cell':list(key),'status':'NO_COMPLETE_PAIR_REPORT','counts':None,'description':None})
    need(sum(v['description'] is not None for v in seen.values())==x['complete_pairs'],'pair completion');strata=[]
    for key in sorted(set(roster.values())):
        records=cells[key];rows=[r for _,_,rr in records for r in rr];c=collections.Counter()
        for _,n,_ in records:c.update(n)
        strata.append({'cell':list(key),'assigned_pairs':REPLICATES,'verified_pairs':len(records),'counts':dict(c),'description':summarize(rows)})
    need(len(strata)==16 and sum(c['description']['schedule_labels'] for c in strata)==len(allrows),'strata denominators')
    return {'schema':'i3-origin-temporal-masked-paired-readout/v1','cold_sha256':pin,'scope':'ONLY_MATCHED_OBSERVER_PARITY_AND_DESCRIPTIVE_PAID_TEMPORAL_LABEL_SUPPORT_NO_POLICY_GAIN','cold_status':x['status'],'complete_pairs':x['complete_pairs'],'schedule_label_coverage_complete':x['schedule_label_coverage_complete'],'technical_parity_complete':x['complete_pairs']==32 and x['sealed']==64,'counts':dict(counts),'overall_descriptive':summarize(allrows),'strata':strata,'pairs':[seen[k] for k in sorted(seen)],'scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED'}
if __name__=='__main__':
    source,pin,out=sys.argv[1:];report=reduce(Path(source).read_bytes(),pin)
    with Path(out).open('xb') as f:f.write(canon(report))
