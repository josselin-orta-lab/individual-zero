"""Design-only detached readout for fixed same-bit Beta(1,1) positive control.
No world/engine import, no native life, no actual additional payment or policy.
Primary subset: actual measured future labels exactly 3 capture ticks from the
latest *paid subjective* stamp, within the same assigned 16-capture block.
No future/world bit enters subjective predictor. Oracle is external only.
"""
import collections,math
from .schedule_structures import BLOCKS,REGIMES,ROOTS,ALTERNATIVES,REPLICATES,HORIZON
def need(ok,msg):
    if not ok:raise ValueError(msg)
def mean(v):return math.fsum(v)/len(v) if v else None
def row(u,z,r,source_truth):
    t=z['t'];q=r['query'];need(r['t']==t and q['status']=='MEASURED' and q['used_p']==q['baseline_p']==z['baseline_p'],'paid masked occurrence')
    s=r['after_decision'];slots=s['slots'];pulse=s['pulse'];latest=s['latest'];cursor=s['cursor']
    need(type(slots) is list and len(slots)==8 and type(pulse) is int and pulse==t-1 and type(cursor) is int and 0<=cursor<8,'personal ring clock')
    valid=[v for v in slots if v is not None];need(all(type(v) is list and len(v)==2 and type(v[0]) is int and 0<=v[0]<pulse and type(v[1]) is bool for v in valid),'paid stamp shape')
    stamps=sorted(valid);n=len(stamps);need(2<=n<=8 and len({v[0] for v in stamps})==n and n==z['support']==q['raw_receipt']['support'],'support identity')
    backwards=[slots[(cursor-1-i)%8] for i in range(8)];need(backwards==list(reversed(stamps))+[None]*(8-n) and latest==stamps[-1][0],'cursor chronology')
    bit=stamps[-1][1];wet=sum(v[1] for v in stamps);need(wet==z['wet']==q['raw_receipt']['wet'] and z['marginal_beta11_p']==q['raw_receipt']['beta11_p']==(wet+1)/(n+2),'full ring arithmetic')
    capture=latest+1;arr=z['arrival_tick'];gap=arr-capture
    need(type(arr) is int and 1<=capture<t<arr<=HORIZON and gap==z['arrival_gap']==q['raw_receipt']['arrival_gap'] and t-capture==z['elapsed_gap']==q['raw_receipt']['elapsed_gap'] and arr-t==z['travel_moves']==q['raw_receipt']['planned_moves'],'exact capture-to-target offset')
    label=z['actual_future_bit'];need(type(label) is bool and z['actual_future_status']=='ACTUAL_FUTURE_CAPTURE_BIT_OBSERVED','actual covered target only')
    need(source_truth is None or type(source_truth) is bool,'detached source witness')
    recent=stamps[-4:];recent_p=(sum(v[1] for v in recent)+1)/(len(recent)+2)
    return {'pair':u['pair'],'block':u['block'],'root':u['root'],'alternative':u['alternative'],'regime':u['stock_pattern'],'replicate':u['replicate'],
            'issue_tick':t,'source_paid_capture':capture,'target_capture':arr,'gap':gap,'same_16_capture_block':(capture-1)//16==(arr-1)//16,'subjective_bit':bit,'source_truth_external':source_truth,'label':label,
            'last_stamp_beta11':(int(bit)+1)/3,'source_truth_beta11_external':None if source_truth is None else (int(source_truth)+1)/3,
            'native_reference':z['baseline_p'],'full_beta11':z['marginal_beta11_p'],'recent4_beta11':recent_p}
def summary(rows):
    f=('last_stamp_beta11','native_reference','full_beta11','recent4_beta11')
    err=lambda z,k:(z[k]-int(z['label']))**2
    pairs=collections.defaultdict(list)
    for z in rows:pairs[z['pair']].append(z)
    perpair=[]
    for p,rr in sorted(pairs.items()):
        perpair.append({'pair':p,'n':len(rr),'last_minus_constant':mean([err(z,'last_stamp_beta11')-.25 for z in rr]),'last_minus_native':mean([err(z,'last_stamp_beta11')-err(z,'native_reference') for z in rr]),'last_minus_full':mean([err(z,'last_stamp_beta11')-err(z,'full_beta11') for z in rr])})
    eligible=[z for z in rows if z['source_truth_external'] is not None]
    return {'labels':len(rows),'pairs':len(pairs),'minimum_descriptive_coverage':len(rows)>=16 and len(pairs)>=4,
            'row_mse':{k:mean([err(z,k) for z in rows]) for k in f},'constant_05_mse':.25 if rows else None,
            'last_minus_constant_equal_pair':mean([v['last_minus_constant'] for v in perpair]),'last_minus_native_equal_pair':mean([v['last_minus_native'] for v in perpair]),'last_minus_full_equal_pair':mean([v['last_minus_full'] for v in perpair]),
            'subjective_agreement':mean([int(z['subjective_bit']==z['label']) for z in rows]),
            'source_truth_available':len(eligible),'source_subjective_mismatch':sum(z['subjective_bit']!=z['source_truth_external'] for z in eligible),
            'oracle_last_stamp_mse_external_same_subset':mean([err(z,'source_truth_beta11_external') for z in eligible]),
            'subjective_last_stamp_mse_same_oracle_subset':mean([err(z,'last_stamp_beta11') for z in eligible]),'pair_delta_roster':perpair}
def group(rows):
    contexts={};seen=set();gg=collections.defaultdict(list)
    for z in rows:
        k=(z['block'],z['root'],z['alternative'],z['regime'],z['replicate'])
        need(k[0] in BLOCKS and k[1] in ROOTS and k[2] in ALTERNATIVES and k[3] in REGIMES and type(k[4]) is int and 0<=k[4]<REPLICATES,'assigned context')
        need(z['pair']==f'{k[0]}/{k[1]}/{k[2]}/{k[3]}/r{k[4]}' and contexts.setdefault(z['pair'],k)==k,'pair identity')
        ident=(z['pair'],z['issue_tick']);need(ident not in seen,'duplicate occurrence');seen.add(ident)
        need(z['gap']==z['target_capture']-z['source_paid_capture'] and z['same_16_capture_block']==((z['source_paid_capture']-1)//16==(z['target_capture']-1)//16),'primary scope')
        gg[z['block'],z['regime']].append(z)
    out=[]
    for b in BLOCKS:
        for reg in REGIMES:
            allrows=gg[b,reg];pred=[z for z in allrows if z['gap']==3 and z['same_16_capture_block']];cross=[z for z in allrows if z['gap']==3 and not z['same_16_capture_block']];other=[z for z in allrows if z['gap']!=3]
            need(len(allrows)==len(pred)+len(cross)+len(other),'complete primary/secondary partition')
            out.append({'block':b,'regime':reg,'all':summary(allrows),'primary_gap3_within_segment':summary(pred),'gap3_cross_segment':summary(cross),'other_gaps':summary(other)})
    contrasts=[]
    for b in BLOCKS:
        lo,hi=(next(x['primary_gap3_within_segment'] for x in out if x['block']==b and x['regime']==reg) for reg in REGIMES)
        covered=lo['minimum_descriptive_coverage'] and hi['minimum_descriptive_coverage']
        contrasts.append({'block':b,'both_regimes_descriptive_coverage':covered,'high_minus_low_equal_pair_delta_to_constant':hi['last_minus_constant_equal_pair']-lo['last_minus_constant_equal_pair'] if lo['labels'] and hi['labels'] else None,'comparison_scope':'DISTINCT_ACTUAL_PAID_LABEL_SETS_NOT_PAIRED_COUNTERFACTUAL'})
    need(sum(x['all']['labels'] for x in out)==len(rows),'group denominator')
    return {'block_regime':out,'block_contrasts':contrasts,'overall':summary(rows),'scientific_verdict':'NOT_ISSUED'}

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
            rr=row(u,z,r,observed);need(rr['subjective_bit'] is stamp['visible_bit'],'retained source bit differs')
            out.append(rr)
        counts.update(pp['marginal_diagnostic']['counts'])
    need(len(out)==counts['schedule_labeled_actual_future_observed'],'actual label denominator')
    return {'schema':'i3-internal-dev-lag-three-last-paid-stamp-prospective/v1','scope':'DETACHED_LAST_PAID_STAMP_NO_POLICY_OR_COST_EFFECT','plan_sha256':ps,'cold_sha256':cs,'inventory_sha256':is_,**group(out),'native_complete_pairs':len(pairs),'native_counts':dict(counts),'rows':out}
if __name__=='__main__':
    import sys,json,hashlib
    from pathlib import Path
    root,ps,cs,is_,out=sys.argv[1:];v=audit(root,ps,cs,is_);b=json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'
    with Path(out).open('xb') as f:f.write(b)
    print(hashlib.sha256(b).hexdigest(),v['block_contrasts'])
