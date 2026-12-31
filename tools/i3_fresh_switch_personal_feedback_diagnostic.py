"""Read-only availability of a personally paid observation at scheduled target.
External truth is separate; no proof of actual arrival, feedback computation, cost or policy effect.
"""
import collections,gzip,hashlib,itertools,json,sys
from pathlib import Path
def h(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
    if not x:raise ValueError(m)
def disjoint_calibration(pred):
    edges=pred['all_edge_ids'];selected=pred['edge_ids'];src=pred['source_paid_capture']
    need(type(src) is int and all(type(e) is list and len(e)==2 and all(type(t) is int for t in e) and e[0]<e[1] for e in edges) and all(e in edges for e in selected),'edge identities')
    used={t for e in selected for t in e}|{src}
    old=[e for e in edges if not set(e)&used and (not selected or e[1]<min(u[1] for u in selected))]
    return max((len(t) for i in range(len(old)+1) for t in itertools.combinations(old,i) if len({n for e in t for n in e})==2*len(t)),default=0)
def paid_feedback(storage,truth,query_capture):
    need(type(query_capture) is int and truth['t']==query_capture and truth['status']=='OBSERVED_PREDECISION_WORLD_BIT' and type(truth['origin_wet']) is bool,'exact target witness')
    s=storage['status'];need(s in ('STAMP_STORED','NO_VISIBLE_OBSERVATION','NO_PROCESSING_BUDGET'),'storage status')
    if s=='STAMP_STORED':
        need(type(storage['visible_bit']) is bool,'paid bit missing')
        return 'PAID_TARGET_STAMP_MATCH' if storage['visible_bit']==truth['origin_wet'] else 'PAID_TARGET_STAMP_MISMATCH'
    return s
def summarize(rows):
    c=collections.Counter(r['feedback'] for r in rows);k=collections.Counter(f"{r['current_support']}:{r['earlier_disjoint_capacity']}" for r in rows)
    return {'labels':len(rows),'pairs':len({r['pair'] for r in rows}),'feedback_status':dict(sorted(c.items())),'paid_target_pairs':len({r['pair'] for r in rows if r['feedback'].startswith('PAID_TARGET')}),'calibration_capacity':dict(sorted(k.items())),'two_earlier_disjoint_edges':sum(r['earlier_disjoint_capacity']>=2 for r in rows)}
def audit(root,readout,ps,cs,is_,rs):
    root=Path(root);need(root.is_absolute() and root.resolve()==root,'root')
    def rd(name,pin):
        b=(root/name).read_bytes();need(h(b)==pin,'pin '+name);return json.loads(b)
    p=rd('PLAN.json',ps);c=rd('COLD_REPORT.json',cs);inv=rd('CUSTODY_INVENTORY.json',is_);b=Path(readout).read_bytes();need(h(b)==rs,'readout pin');v=json.loads(b)
    need(v['plan_sha256']==ps and v['cold_sha256']==cs and v['inventory_sha256']==is_ and p['schema']=='i3-native-personal-marginal-fresh-switch-agreement-dev-20261231/v1' and c['status']=='DEV_MARGINAL_PARITY_AND_SCHEDULE_LABEL_COVERAGE_PASS' and v['scientific_verdict']=='NOT_ISSUED','scope')
    files={f['path']:f for f in inv['files']};receipts={x['unit']:x for x in c['receipts']};pairs={x['pair']:x for x in c['pairs']}
    src={(x['pair'],x['issue_tick']):x for x in v['rows']};need(len(src)==len(v['rows'])==327,'readout identity');out=[]
    for i,u in enumerate(p['units']):
        if u['arm']!='marginal-truth':continue
        rel=f'unit-{i:02}/ORIGINAL.json.gz';b=(root/rel).read_bytes();f=files[rel];q=receipts[u['unit']];need(h(b)==f['sha256']==q['gzip_sha256'] and len(b)==f['bytes']==q['gzip_bytes'],'gzip pin')
        raw=gzip.decompress(b);need(h(raw)==q['raw_sha256'] and len(raw)==q['raw_bytes'],'native raw pin');x=json.loads(raw);need(x['manifest_id']==q['manifest_id'],'manifest')
        pp=pairs[u['pair']];need(pp['status']=='DEV_MATCHED_MARGINAL_OBSERVER_PARITY_WITNESSED','pair parity')
        ss={r['t']:r for r in x['private_marginal_settlement']['rows']};tr={r['t']:r for r in x['trace']};tw={r['primitive']['t']:r for r in x['private_marginal_truth_witness']['rows']}
        need(set(ss)==set(tr)==set(tw)==set(range(1,pp['steps']+1)),'occurrence roster')
        for z in pp['marginal_diagnostic']['rows']:
            if z['actual_future_bit'] is None:continue
            t=z['t'];a=z['arrival_tick'];r=src.pop((u['pair'],t));need(r['target_capture']==a and r['label'] is z['actual_future_bit'] and ss[t]['query']['status']=='MEASURED' and a>t,'target/issue binding')
            target=ss[a];truth=tw[a];need(target['storage']==tr[a]['info']['dev_personal_marginal']['storage'] and truth['private_settlement_head']==target['head'] and truth['primitive']['origin_wet'] is r['label'],'target storage/truth identity')
            feedback=paid_feedback(target['storage'],truth['primitive'],a)
            if feedback.startswith('PAID_TARGET'):
                ring=target['after_decision'];need(ring['latest']==a-1 and ring['slots'][(ring['cursor']-1)%8]==[a-1,target['storage']['visible_bit']],'paid target ring witness')
            out.append({'pair':u['pair'],'block':r['block'],'profile':r['profile'],'issue':t,'target_capture':a,'gap':r['gap'],'post_both':r['post_switch_both'],'same_segment':r['same_segment'],'feedback':feedback,'current_support':r['prediction']['support'],'earlier_disjoint_capacity':disjoint_calibration(r['prediction'])})
    need(not src and len(out)==327,'complete denominator')
    primary=[r for r in out if r['gap']==3 and r['same_segment'] is True and r['post_both'] is True];need(len(primary)==136,'primary denominator')
    cells=[{'block':u,'profile':s,**summarize([r for r in primary if (r['block'],r['profile'])==(u,s)])} for u,s in sorted({(r['block'],r['profile']) for r in primary})]
    return {'schema':'i3-paid-personal-feedback-opportunity-audit/v1','scope':'POSTHOC_PAID_TARGET_CAPTURE_ONLY_NOT_ACTUAL_ARRIVAL_NOT_FEEDBACK_COST_OR_POLICY_EFFECT','scientific_verdict':'NOT_ISSUED','plan_sha256':ps,'cold_sha256':cs,'inventory_sha256':is_,'readout_sha256':rs,'all_actual':summarize(out),'primary':summarize(primary),'cells':cells,'rows':out}
if __name__=='__main__':
    root,readout,ps,cs,is_,rs,out=sys.argv[1:];v=audit(root,readout,ps,cs,is_,rs);b=json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()+b'\n'
    with Path(out).open('xb') as f:f.write(b)
    print(h(b),v['all_actual'],v['primary'])
