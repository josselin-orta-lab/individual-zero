"""Post-exposure description of fixed, already recorded estimators on #16."""
import collections, hashlib, json, math, sys
from pathlib import Path
KEYS=('baseline_p','empirical_q','support_shrunk_q')
COLD='03ee34fde7d6e0c3d80f109cad262c4ac2435bcfc8d188e8c7deec7b6ec668aa'
PLAN='054e3f907d1933eb6d67e8ca3b64b06c9cbc3782452f1aa5dcbb3e85afe2e552'
INVENTORY='61673f51c4b4dc2bfd7531493d79b12207d5de289921b4800468da4f8f393d22'
def need(x,message):
    if not x: raise ValueError(message)
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()+b'\n'
def read(p,pin):
    b=p.read_bytes()
    need(hashlib.sha256(b).hexdigest()==pin,'SHA differs: '+str(p))
    x=json.loads(b);need(canonical(x)==b,'not canonical')
    return x
def sign(x):return 'lower' if x<0 else 'higher' if x>0 else 'equal'
def summarize(rows):
    n=len(rows)
    errors={k:math.fsum(r['squared_errors'][k] for r in rows) for k in KEYS}
    return {'labels':n,'wet':sum(r['external_same_tick_origin_bit'] for r in rows),'errors':errors,
            'mean':{k:v/n for k,v in errors.items()} if n else None,
            'vs_baseline_row_sign_counts':{k:dict(collections.Counter(sign(r['squared_errors'][k]-r['squared_errors']['baseline_p']) for r in rows)) for k in KEYS[1:]},
            'empirical_boundary_count':sum(r['empirical_q'] in (0.,1.) for r in rows),
            'empirical_boundary_wrong':sum(r['empirical_q'] in (0.,1.) and r['empirical_q']!=r['external_same_tick_origin_bit'] for r in rows)}
def review(root):
    root=Path(root);cold=read(root/'COLD_REPORT.json',COLD);plan=read(root/'PLAN.json',PLAN);inv=read(root/'CUSTODY_INVENTORY.json',INVENTORY)
    need(cold['status']=='DEV_LOAD_WATER_PATH_AND_APPRAISAL_COVERAGE_PASS' and cold['scientific_verdict']=='NOT_ISSUED' and cold['assigned']==cold['sealed']==64 and cold['complete_pairs']==32,'scope')
    pins={r['path']:r['sha256'] for r in inv['files']};need(len(pins)==len(inv['files']) and pins['COLD_REPORT.json']==COLD and pins['PLAN.json']==PLAN,'inventory pins')
    cells=collections.defaultdict(list);support=collections.defaultdict(list);by_pair={};arm_rows=collections.defaultdict(list);units=[]
    for i,(u,c) in enumerate(zip(plan['units'],cold['receipts'])):
        need(c['unit']==u['unit'] and all(c[k]==u[k] for k in ('block','root','ecology')) and c['arm_index']==u['index'],'roster')
        path=f'unit-{i:02}/RECEIPT.json';receipt=read(root/path,pins[path])
        need(receipt=={k:v for k,v in c.items() if k not in ('unit','block','root','ecology')},'receipt mismatch')
        t=receipt['origin_truth'];counts=t['counts'];rows=t['rows'];w=receipt['water_path']['counts']
        need(t['schema']=='i3-internal-dev-paid-truth-descriptive/v1' and t['reference_weight']==2 and t['scientific_verdict']=='NOT_ISSUED' and len(rows)==counts['supported_labeled']==w['supported_measurements'] and counts['supported_missing_truth']==0,'truth denominator')
        need(counts['settled_ticks']==receipt['steps'] and counts['settled_ticks']==sum(v for k,v in counts.items() if k!='settled_ticks') and counts['measured_insufficient_support']==w['insufficient_support_measurements'],'opportunity denominator')
        need([r['t'] for r in rows]==sorted({r['t'] for r in rows}) and all(1<=r['t']<=receipt['steps'] for r in rows),'label tick')
        for r in rows:
            n,x,p,y=r['support'],r['wet'],r['baseline_p'],r['external_same_tick_origin_bit']
            need(type(n) is int and type(x) is int and 2<=n<=8 and 0<=x<=n and type(y) is bool and type(p) in (float,int) and 0<=p<=1,'label type')
            need(r['empirical_q']==x/n and r['support_shrunk_q']==(x+2*p)/(n+2) and all(r['squared_errors'][k]==(r[k]-int(y))**2 for k in KEYS),'fixed arithmetic')
            support[(u['arm'],n)].append(r)
        s=summarize(rows)
        need(all(math.isclose(s['errors'][k],t['squared_error_sums'][k],rel_tol=0,abs_tol=1e-12) for k in KEYS),'receipt aggregate')
        arm=u['arm'];cell=(u['block'],u['root'],u['ecology'],arm)
        cells[cell].extend(rows);arm_rows[arm].extend(rows)
        by_pair.setdefault(u['pair'],{})[arm]=s
        units.append({'unit':u['unit'],'receipt_sha256':pins[path],'counts':counts,'description':s})
    need(len(units)==64 and len(cells)==16 and len(by_pair)==32 and all(set(x)=={'normal-load','double-load'} for x in by_pair.values()),'roster length')
    need(sum(len(r) for r in arm_rows.values())==sum(x['counts']['supported_labeled'] for x in units),'total labels')
    return {'schema':'i3-hydration-load-v2-posthoc-estimator-description/v1','scope':'POST_EXPOSURE_FIXED_ARITHMETIC_ON_OBSERVED_PAID_LABELS_ONLY_NOT_POLICY_GAIN_OR_CAUSAL_MEDIATION','scientific_verdict':'NOT_ISSUED','source':{'cold_sha256':COLD,'plan_sha256':PLAN,'inventory_sha256':INVENTORY},'arms':{a:summarize(r) for a,r in sorted(arm_rows.items())},'cells':[{'cell':list(k),'description':summarize(r)} for k,r in sorted(cells.items())],'support':[{'arm':a,'n':n,'description':summarize(r)} for (a,n),r in sorted(support.items())],'pairs':by_pair,'units':units}
if __name__=='__main__':
    report=review(sys.argv[1])
    with Path(sys.argv[2]).open('xb') as f:f.write(canonical(report))
    for k,s in [('arm:'+a,b) for a,b in report['arms'].items()]+[('/'.join(x['cell']),x['description']) for x in report['cells']]:
        print(k,s['labels'],s['wet'],{k:round(v,5) for k,v in s['mean'].items()} if s['mean'] else None,s['empirical_boundary_count'],s['empirical_boundary_wrong'])
