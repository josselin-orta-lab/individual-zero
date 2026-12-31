"""Read-only, source-pinned audit of paid ring renewal at measurement time.

A stamp's pulse is t-1; it is new-regime only if its actual capture t is
at or after the independently fixed first post-change capture. Not elapsed
time, forecast target, or inferred unobserved stock. No policy input.
"""
import json,gzip,hashlib,sys,collections,math
from pathlib import Path
KEYS=('cycles','simulated_steps','memory_items','replays')
CONTEXT={
 'i3-native-personal-marginal-regime-switch-dev-20261231/v1':(26,{'steady-low':(3,3,3,3),'steady-high':(9,9,9,9),'low-to-high':(3,3,9,9),'high-to-low':(9,9,3,3)}),
 'i3-native-personal-marginal-early-regime-switch-dev-20261231/v1':(14,{'steady-low':(3,3,3,3),'steady-high':(9,9,9,9),'low-to-high-early':(3,9,9,9),'high-to-low-early':(9,3,3,3)})}
def need(ok,msg):
    if not ok:raise ValueError(msg)
def h(b):return hashlib.sha256(b).hexdigest()
def read(p,pin):
    b=Path(p).read_bytes();need(h(b)==pin,'external SHA differs '+str(p));return json.loads(b)
def delta(s):
    a,b=s['work_before'],s['work_after'];need(set(a)==set(b)==set(KEYS) and all(type(a[k]) is int and type(b[k]) is int and 0<=a[k]<=b[k] for k in KEYS),'invalid work delta')
    return tuple(b[k]-a[k] for k in KEYS)
def renew(rows,trace,boundary):
    memory={'pulse':0,'slots':[None]*8,'cursor':0,'latest':None};paid={};out=[];total_stores=0
    need(len(rows)==len(trace),'occurrence roster')
    for t,(r,tr) in enumerate(zip(rows,trace),1):
        a,b,c=r['before'],r['after_decision'],r['after_settlement'];s,q=r['storage'],r['query'];receipt=tr['info']['dev_personal_marginal']
        need(r['t']==tr['t']==t and a==memory and a['pulse']==t-1 and s==receipt['storage'] and q==receipt['query'],'exact chronological receipt')
        if s['status']=='STAMP_STORED':
            bit=s['visible_bit'];need(type(bit) is bool and delta(s)==(1,0,5,0) and t-1 not in paid,'actual paid visible stamp')
            slots=list(a['slots']);slots[a['cursor']]=[t-1,bit];expected={'pulse':t-1,'slots':slots,'cursor':(a['cursor']+1)%8,'latest':t-1};paid[t-1]=bit;total_stores+=1
        else:
            need(s['status'] in ('NO_VISIBLE_OBSERVATION','NO_PROCESSING_BUDGET','STAMP_UNFUNDED') and delta(s)==(0,0,0,0) and (type(s['visible_bit']) is bool if s['status']=='STAMP_UNFUNDED' else s['visible_bit'] is None),'non-storage disposition');expected=a
        need(b==expected and c==b|{'pulse':t},'ring mutation or physical pulse mismatch');memory=c
        stamps=[z for z in b['slots'] if z is not None];need(len({z[0] for z in stamps})==len(stamps) and all(type(z[0]) is int and z[0] in paid and paid[z[0]] is z[1] for z in stamps),'retained stamp provenance')
        need(b['latest']==(max(z[0] for z in stamps) if stamps else None),'latest retained stamp')
        if q['status']!='MEASURED':continue
        need(s['status']=='NO_VISIBLE_OBSERVATION' and delta(q)==(12,0,13,0) and q['used_p']==q['baseline_p'],'paid masked query')
        raw=q['raw_receipt'];n=len(stamps);wet=sum(z[1] for z in stamps);gap=t-1-b['latest'];moves=raw['planned_moves'];need(type(moves) is int and 1<=moves<=4096 and gap>0,'planned measurement')
        expected={'support':n,'wet':wet,'slots_inspected':8,'elapsed_gap':gap,'planned_moves':moves,'arrival_gap':gap+moves,'empirical_p':wet/n if n>=2 else None,'beta11_p':(wet+1)/(n+2) if n>=2 else None};need(raw==expected,'recorded paid content differs')
        new=[z for z in stamps if z[0]+1>=boundary];old=[z for z in stamps if z[0]+1<boundary];need(len(new)+len(old)==n,'renewal partition')
        out.append({'t':t,'arrival_tick':t+moves,'support':n,'wet':wet,'new_retained':len(new),'new_wet':sum(z[1] for z in new),'old_retained':len(old),'old_wet':sum(z[1] for z in old),'new_paid_ever':sum(p+1>=boundary for p in paid),'new_capture_ticks':sorted(z[0]+1 for z in new),'old_capture_ticks':sorted(z[0]+1 for z in old),'estimate_supported':n>=2,'baseline_p':q['baseline_p'],'beta11_p':raw['beta11_p']})
    return out,total_stores
def summary(rows):
    n=len(rows);l=[z for z in rows if z['actual_future_bit'] is not None]
    return {'measured':n,'supported':sum(z['estimate_supported'] for z in rows),'actual_future_labels':len(l),'no_new_retained':sum(z['new_retained']==0 for z in rows),'all_new_retained':sum(z['new_retained']==z['support'] for z in rows),'mean_new_fraction':math.fsum(z['new_retained']/z['support'] for z in rows)/n if n else None,'new_retained_histogram':dict(sorted(collections.Counter(str(z['new_retained']) for z in rows).items())),'beta11_mse':math.fsum((z['beta11_p']-z['actual_future_bit'])**2 for z in l)/len(l) if l else None,'reference_mse':math.fsum((z['baseline_p']-z['actual_future_bit'])**2 for z in l)/len(l) if l else None,'pairs':len({z['pair'] for z in rows})}
def audit(root,ps,cs,is_):
    root=Path(root);need(root.is_absolute() and root.resolve()==root,'unsafe restore path')
    p=read(root/'PLAN.json',ps);c=read(root/'COLD_REPORT.json',cs);inventory=read(root/'CUSTODY_INVENTORY.json',is_);need(p['schema'] in CONTEXT and p['source_lock']['source_commit']=='7728bbcf24921aadc43cc779b2653cc9458c28f0','fixed context')
    boundary,patterns=CONTEXT[p['schema']];need(c['scientific_verdict']=='NOT_ISSUED' and c['external_independence']=='NOT_ESTABLISHED','cold scope');files={f['path']:f for f in inventory['files']};rec={x['unit']:x for x in c['receipts']};pairs={x['pair']:x for x in c['pairs'] if x['status']=='DEV_MATCHED_MARGINAL_OBSERVER_PARITY_WITNESSED' and 'custody' not in x};cells=collections.defaultdict(list);out=[];stores=0
    for i,u in enumerate(p['units']):
        if u['arm']!='marginal-truth' or u['pair'] not in pairs:continue
        reg=u['stock_pattern'];world=u['world'];origin=world['spawn'];events={t:v for t,kind,xy,v in world['changes'] if xy==origin and kind=='water_stock'};need(set(events)==set(range(1,49)) and tuple(sum(events[k] for k in range(t,t+12)) for t in (1,13,25,37))==patterns[reg],'assigned schedule partition')
        rel=f'unit-{i:02}/ORIGINAL.json.gz';b=(root/rel).read_bytes();f=files[rel];q=rec[u['unit']];need(h(b)==f['sha256']==q['gzip_sha256'] and len(b)==f['bytes']==q['gzip_bytes'],'gzip pin');raw=gzip.decompress(b);need(h(raw)==q['raw_sha256'] and len(raw)==q['raw_bytes'],'native raw pin');x=json.loads(raw)
        need(x['manifest_id']==q['manifest_id'] and x['manifest']['world']==world and x['manifest']['experimental_policy']['name']=='dev_personal_marginal_truth_masked_v1','native identity')
        pair=pairs[u['pair']];rows=x['private_marginal_settlement']['rows'];tr=x['trace'];need(len(rows)==len(tr)==q['steps']==pair['steps'],'terminal roster')
        measured,count=renew(rows,tr,boundary);stores+=count;need(count==pair['receipt_semantics']['stored'] and len(measured)==pair['receipt_semantics']['measured'],'receipt counts')
        labels={z['t']:z for z in pair['marginal_diagnostic']['rows']};need(len(labels)==len(pair['marginal_diagnostic']['rows']),'duplicate label');seen=set()
        for z in measured:
            m=labels.get(z['t']);cell=(u['block'],reg)
            if m is not None:
                need(z['estimate_supported'] and z['arrival_tick']==m['arrival_tick'] and z['support']==m['support'] and z['wet']==m['wet'] and z['beta11_p']==m['marginal_beta11_p'] and z['baseline_p']==m['baseline_p'],'measured label binding');seen.add(z['t'])
            else:need(not z['estimate_supported'] or z['arrival_tick']>p['horizon'],'missing supported in-horizon label')
            zz=z|{'pair':u['pair'],'block':cell[0],'regime':reg,'actual_future_bit':None if m is None else m['actual_future_bit'],'target_post':z['arrival_tick']>=boundary,'issue_post':z['t']>=boundary};out.append(zz);cells[cell].append(zz)
        need(seen==set(labels),'exact label coverage')
    groups=[]
    for block in ('primary','technical-repeat'):
        for reg in patterns:
            rr=cells[block,reg];groups.append({'block':block,'regime':reg,'all':summary(rr),'target_post':summary([z for z in rr if z['target_post']]),'issue_and_target_post':summary([z for z in rr if z['issue_post'] and z['target_post']])})
    sw=[z for z in out if not z['regime'].startswith('steady') and z['issue_post'] and z['target_post']]
    return {'schema':'i3-internal-dev-paid-marginal-renewal-post-cold/v1','scope':'ACTUAL_RETAINED_PAID_STAMPS_NOT_POLICY_GAIN_OR_ACTUAL_VISIT','plan_sha256':ps,'cold_sha256':cs,'inventory_sha256':is_,'first_post_capture':boundary,'complete_pairs':len(pairs),'paid_stores':stores,'overall':summary(out),'switch_issue_and_target_post':summary(sw),'groups':groups,'rows':out,'scientific_verdict':'NOT_ISSUED'}
if __name__=='__main__':
    root,ps,cs,is_,out=sys.argv[1:];v=audit(root,ps,cs,is_);b=json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'
    with Path(out).open('xb') as f:f.write(b)
    print(h(b),v['switch_issue_and_target_post'])
