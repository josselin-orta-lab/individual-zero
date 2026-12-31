"""Prospectively fixed detached post-cold estimator on the newest four *paid* retained stamps.
No actual new computation charged, no change to subjective observation or
native policy. The fixed four-stamp half-capacity comparison is descriptive,
not qualification, admission or proof of policy effect.
"""
import json,gzip,hashlib,sys,math,collections
from pathlib import Path
CONTEXT={'i3-native-personal-marginal-recent-four-dev-20261231/v1':14}
def need(ok,msg):
    if not ok:raise ValueError(msg)
def h(b):return hashlib.sha256(b).hexdigest()
def read(p,pin):
    b=Path(p).read_bytes();need(h(b)==pin,'external SHA differs '+str(p));return json.loads(b)
def mean(v):return math.fsum(v)/len(v) if v else None
def row(u,z,r,boundary):
    t=z['t'];q=r['query'];need(r['t']==t and q['status']=='MEASURED' and q['used_p']==q['baseline_p']==z['baseline_p'],'paid masked occurrence')
    slots=r['after_decision']['slots'];need(type(slots) is list and len(slots)==8,'ring capacity');stamps=sorted(v for v in slots if v is not None);n=len(stamps)
    need(n==z['support']==q['raw_receipt']['support'] and 2<=n<=8 and len({v[0] for v in stamps})==n and all(type(v[0]) is int and 0<=v[0]<t-1 and type(v[1]) is bool for v in stamps),'paid stamp roster')
    wet=sum(v[1] for v in stamps);need(wet==z['wet']==q['raw_receipt']['wet'] and z['marginal_beta11_p']==q['raw_receipt']['beta11_p']==(wet+1)/(n+2),'full ring arithmetic')
    recent=stamps[-4:];recent_p=(sum(v[1] for v in recent)+1)/(len(recent)+2);label=z['actual_future_bit'];need(type(label) is bool and z['actual_future_status']=='ACTUAL_FUTURE_CAPTURE_BIT_OBSERVED','actual target witness')
    return {'pair':u['pair'],'block':u['block'],'regime':u['stock_pattern'],'t':t,'arrival_tick':z['arrival_tick'],'issue_post':t>=boundary,'target_post':z['arrival_tick']>=boundary,'support':n,'recent_support':len(recent),'recent_paid_capture_ticks':[v[0]+1 for v in recent],'recent_new_stamps':sum(v[0]+1>=boundary for v in recent),'full_new_stamps':sum(v[0]+1>=boundary for v in stamps),'label':label,'native_reference':z['baseline_p'],'full_beta11':z['marginal_beta11_p'],'recent4_beta11':recent_p}
def summary(rr):
    keys=('native_reference','full_beta11','recent4_beta11')
    err=lambda z,k:(z[k]-int(z['label']))**2
    pairs=collections.defaultdict(list)
    for z in rr:pairs[z['pair']].append(z)
    perpair=[{'pair':p,'n':len(rs),'recent4_minus_full':mean([err(r,'recent4_beta11')-err(r,'full_beta11') for r in rs]),'recent4_minus_reference':mean([err(r,'recent4_beta11')-err(r,'native_reference') for r in rs])} for p,rs in sorted(pairs.items())]
    return {'labels':len(rr),'pairs':len(pairs),'minimum_descriptive_coverage':len(pairs)>=4 and len(rr)>=16,'recent_support_lt_full':sum(z['recent_support']<z['support'] for z in rr),'mse':{k:mean([err(z,k) for z in rr]) for k in keys},'constant_05_mse':.25 if rr else None,'recent4_minus_full_pair_weighted':mean([p['recent4_minus_full'] for p in perpair]),'recent4_minus_reference_pair_weighted':mean([p['recent4_minus_reference'] for p in perpair]),'pair_delta_roster':perpair}
def group_readout(out,boundary):
    need(boundary==14,'fixed change capture')
    patterns=('steady-low','steady-high','low-to-high-early','high-to-low-early');blocks=('primary','technical-repeat')
    groups=collections.defaultdict(list);seen=set();contexts={}
    for z in out:
        t,arr=z['t'],z['arrival_tick'];p=z['pair'];ident=(p,t);need(ident not in seen and type(t) is int and type(arr) is int and 1<=t<arr<=48 and z['block'] in blocks and z['regime'] in patterns,'duplicate or foreign target occurrence');seen.add(ident)
        need(contexts.setdefault(p,(z['block'],z['regime']))==(z['block'],z['regime']) and (z['issue_post'],z['target_post'])==(t>=boundary,arr>=boundary),'pair/phase context differs')
        groups[z['block'],z['regime']].append(z)
    switch=[z for z in out if z['issue_post'] and z['target_post'] and not z['regime'].startswith('steady')]
    phases=('pre-switch-window','early-post-window','mid-post-window','late-post-window')
    def target_phase(z):return phases[0] if z['arrival_tick']<boundary else phases[1] if z['arrival_tick']<=25 else phases[2] if z['arrival_tick']<=37 else phases[3]
    block_regime=[];stage=[]
    for block in ('primary','technical-repeat'):
        for reg in ('steady-low','steady-high','low-to-high-early','high-to-low-early'):
            v=groups[block,reg];post=[z for z in v if z['issue_post'] and z['target_post']];block_regime.append({'block':block,'regime':reg,'all':summary(v),'issue_and_target_post':summary(post)})
            for ph in phases:
                rr=[z for z in v if target_phase(z)==ph];cross=[z for z in rr if not z['issue_post'] and z['target_post']];same=[z for z in rr if not (not z['issue_post'] and z['target_post'])];need(len(rr)==len(cross)+len(same),'phase denominator')
                stage.append({'block':block,'regime':reg,'target_phase':ph,'all':summary(rr),'cross_boundary':summary(cross),'same_side':summary(same)})
    need(len(stage)==32 and sum(x['all']['labels'] for x in stage)==len(out),'phase roster')
    return {'overall':summary(out),'switch_issue_and_target_post':summary(switch),'block_regime':block_regime,'block_regime_phases':stage}
def audit(root,ps,cs,is_):
    root=Path(root);need(root.is_absolute() and root.resolve()==root,'unsafe restore path')
    p=read(root/'PLAN.json',ps);c=read(root/'COLD_REPORT.json',cs);inv=read(root/'CUSTODY_INVENTORY.json',is_);need(p['schema'] in CONTEXT and p['source_lock']['source_commit']=='7728bbcf24921aadc43cc779b2653cc9458c28f0' and c['scientific_verdict']=='NOT_ISSUED' and c['external_independence']=='NOT_ESTABLISHED','scope')
    boundary=CONTEXT[p['schema']];files={f['path']:f for f in inv['files']};rec={x['unit']:x for x in c['receipts']};pairs={x['pair']:x for x in c['pairs'] if x['status']=='DEV_MATCHED_MARGINAL_OBSERVER_PARITY_WITNESSED' and 'custody' not in x};out=[]
    for i,u in enumerate(p['units']):
        if u['arm']!='marginal-truth' or u['pair'] not in pairs:continue
        rel=f'unit-{i:02}/ORIGINAL.json.gz';b=(root/rel).read_bytes();f=files[rel];q=rec[u['unit']];need(h(b)==f['sha256']==q['gzip_sha256'] and len(b)==f['bytes']==q['gzip_bytes'],'gzip pin');raw=gzip.decompress(b);need(h(raw)==q['raw_sha256'] and len(raw)==q['raw_bytes'],'native raw pin');x=json.loads(raw)
        need(x['manifest_id']==q['manifest_id'] and x['manifest']['world']==u['world'] and x['manifest']['experimental_policy']['name']=='dev_personal_marginal_truth_masked_v1','native identity')
        pp=pairs[u['pair']];ss=x['private_marginal_settlement']['rows'];tr=x['trace'];need(len(ss)==len(tr)==q['steps']==pp['steps'],'settlement roster')
        times={r['t']:r for r in ss};need(len(times)==len(ss),'duplicate settlement occurrence')
        for z in pp['marginal_diagnostic']['rows']:
            if z['actual_future_bit'] is None:continue
            t=z['t'];r=times[t];need(r['query']==tr[t-1]['info']['dev_personal_marginal']['query'],'trace query differs')
            rr=row(u,z,r,boundary);out.append(rr)
    need(len(out)==sum(p['marginal_diagnostic']['counts']['schedule_labeled_actual_future_observed'] for p in pairs.values()),'actual label denominator')
    grouped=group_readout(out,boundary)
    count=collections.Counter()
    for pair in pairs.values():count.update(pair['marginal_diagnostic']['counts'])
    need(count['schedule_labeled_actual_future_observed']==len(out),'actual label count')
    return {'schema':'i3-internal-dev-recent-four-marginal-post-cold-prospective/v1','scope':'DETACHED_FIXED_HALF_CAPACITY_ESTIMATOR_NOT_ACTUAL_CALCULATION_OR_POLICY_GAIN','scientific_verdict':'NOT_ISSUED','plan_sha256':ps,'cold_sha256':cs,'inventory_sha256':is_,'first_post_capture':boundary,**grouped,'native_complete_pairs':len(pairs),'native_counts':dict(count),'rows':out}
if __name__=='__main__':
    root,ps,cs,is_,out=sys.argv[1:];v=audit(root,ps,cs,is_);b=json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'
    with Path(out).open('xb') as f:f.write(b)
    print(h(b),{k:v[k] for k in ('overall','switch_issue_and_target_post')})
