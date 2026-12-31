"""Source-bound detached paid agreement readout, no native work."""
import collections
from .agreement_readout import row,reduce,need
def audit(root,ps,cs,is_):
    import gzip,hashlib,json
    from pathlib import Path
    from .schedule import DOMAIN
    root=Path(root);need(root.is_absolute() and root.resolve()==root,'unsafe restore path')
    def h(b):return hashlib.sha256(b).hexdigest()
    def read(name,pin):
        b=(root/name).read_bytes();need(h(b)==pin,'external SHA differs '+name);return json.loads(b)
    p=read('PLAN.json',ps);c=read('COLD_REPORT.json',cs);inv=read('CUSTODY_INVENTORY.json',is_)
    need(p['schema']==DOMAIN and p['source_lock']['source_commit']=='7728bbcf24921aadc43cc779b2653cc9458c28f0' and c['scientific_verdict']=='NOT_ISSUED' and c['external_independence']=='NOT_ESTABLISHED','scope')
    files={f['path']:f for f in inv['files']};rec={x['unit']:x for x in c['receipts']};pairs={x['pair']:x for x in c['pairs'] if x['status']=='DEV_MATCHED_MARGINAL_OBSERVER_PARITY_WITNESSED' and 'custody' not in x}
    out=[];counts=collections.Counter()
    for i,u in enumerate(p['units']):
        if u['arm']!='marginal-truth' or u['pair'] not in pairs:continue
        rel=f'unit-{i:02}/ORIGINAL.json.gz';b=(root/rel).read_bytes();f=files[rel];q=rec[u['unit']];need(h(b)==f['sha256']==q['gzip_sha256'] and len(b)==f['bytes']==q['gzip_bytes'],'gzip pin')
        raw=gzip.decompress(b);need(h(raw)==q['raw_sha256'] and len(raw)==q['raw_bytes'],'native raw pin');x=json.loads(raw)
        need(x['manifest_id']==q['manifest_id'] and x['manifest']['world']==u['world'] and x['manifest']['experimental_policy']['name']=='dev_personal_marginal_truth_masked_v1','native identity')
        pp=pairs[u['pair']];ss=x['private_marginal_settlement']['rows'];tr=x['trace'];tw=x['private_marginal_truth_witness']['rows'];need(len(ss)==len(tr)==len(tw)==q['steps']==pp['steps'],'settlement/truth roster')
        times={r['t']:r for r in ss};truth={r['primitive']['t']:r for r in tw};need(len(times)==len(truth)==len(ss) and set(times)==set(truth)==set(range(1,len(ss)+1)),'occurrence roster')
        for z in pp['marginal_diagnostic']['rows']:
            if z['actual_future_bit'] is None:continue
            t=z['t'];r=times[t];need(r['query']==tr[t-1]['info']['dev_personal_marginal']['query'],'trace query differs')
            tick=r['after_decision']['latest']+1;stamp=times[tick]['storage'];primitive=truth[tick]['primitive'];target=truth[z['arrival_tick']]['primitive']
            need(stamp['status']=='STAMP_STORED' and type(stamp['visible_bit']) is bool and type(primitive['t']) is int and primitive['t']==tick,'source paid stamp occurrence')
            need(target['status']=='OBSERVED_PREDECISION_WORLD_BIT' and target['origin_wet'] is z['actual_future_bit'],'target truth witness')
            observed=primitive['origin_wet'] if primitive['status']=='OBSERVED_PREDECISION_WORLD_BIT' else None
            need(observed is None or type(observed) is bool,'typed source truth witness')
            snapshot=r['after_decision'];valid=[v for v in snapshot['slots'] if v is not None];n=len(valid);wet=sum(v[1] for v in valid);receipt=r['query']['raw_receipt']
            need(n==z['support']==receipt['support'] and wet==z['wet']==receipt['wet'] and z['marginal_beta11_p']==receipt['beta11_p']==(wet+1)/(n+2),'full-ring paid receipt arithmetic')
            need(t-tick==z['elapsed_gap']==receipt['elapsed_gap'] and z['arrival_tick']-t==z['travel_moves']==receipt['planned_moves'] and z['arrival_tick']-tick==z['arrival_gap']==receipt['arrival_gap'],'exact paid source/target offset')
            rr=row(r['after_decision'],t,z['arrival_tick'],r['query'],z['actual_future_bit'],u['pair'],u['block'],u['stock_pattern'],z['baseline_p'],z['marginal_beta11_p']);need(rr['prediction']['subjective_bit'] is stamp['visible_bit'] and rr['source_paid_capture']==tick,'retained source bit differs');rr['source_truth_external']=observed
            out.append(rr)
        counts.update(pp['marginal_diagnostic']['counts'])
    need(len(out)==counts['schedule_labeled_actual_future_observed'],'actual label denominator')
    return {**reduce(out),'plan_sha256':ps,'cold_sha256':cs,'inventory_sha256':is_,'native_complete_pairs':len(pairs),'native_counts':dict(counts)}
if __name__=='__main__':
    import sys,json,hashlib
    from pathlib import Path
    root,ps,cs,is_,out=sys.argv[1:];v=audit(root,ps,cs,is_);b=json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'
    with Path(out).open('xb') as f:f.write(b)
    print(hashlib.sha256(b).hexdigest(),v['native_complete_pairs'],v['overall_primary_descriptive_not_gate']['labels'])
