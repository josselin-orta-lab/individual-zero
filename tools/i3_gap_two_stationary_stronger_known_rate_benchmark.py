"""Fixed ancillary privileged rate reference for prospective stronger stationary-direction #34.
Not part of the preregistered performance/coverage filter, does not alter it.
Run only after native originals have been sealed, restored and cold-verified.
The ecological rate is given to the analyst, never to the individual.
"""
import collections,gzip,hashlib,json,pathlib,sys
from fractions import Fraction as F
from tools.i3_gap_two_known_regime_benchmark import need,h,load,phase,seq,mean,fmt
def privileged(profile,s,t,source):
    need(type(s) is int and type(t) is int and 13<=s<t<=48 and t-s==2 and phase(s)==phase(t) and type(source) is bool,'primary and paid stamp')
    need(profile in ('steady-strong-low','steady-strong-high'),'fixed stationary profile')
    q=F(13,16) if profile=='steady-strong-high' else F(3,16)
    return q if source else 1-q
def summarize(rows,label,supported):
    need(label in ('external_bit','personal_bit') and type(supported) is bool,'exact label/input')
    eligible=[r for r in rows if r[label] is not None and (not supported or r['conditional'] is not None)]
    by=collections.defaultdict(list)
    for r in eligible:by[r['pair']].append(r)
    keys=('privileged','native','constant')+('conditional',) if supported else ('privileged','native','constant')
    def err(r,k):return (F(r[k] if k!='constant' else '1/2')-int(r[label]))**2
    return {'rows':len(eligible),'pairs':len(by),'target_agreement':sum(r['source_paid_bit']==r[label] for r in eligible),'schedule_external_disagreements':sum(r['external_bit'] is not None and r['external_bit']!=r['scheduled_target_bit'] for r in eligible),
            'equal_pair_mse':{k:fmt(mean(mean(err(x,k) for x in v) for v in by.values())) for k in keys},
            'paid_source_strata':[{'source_wet':s,'rows':len(q),'target_wet':sum(r[label] for r in q),'agrees':sum(r['source_paid_bit']==r[label] for r in q)} for s in (False,True) for q in ([r for r in eligible if r['source_paid_bit'] is s],)]}
def verify_rate_events(profile,world):
    need(profile in ('steady-strong-low','steady-strong-high') and len(world)==48 and all(type(b) is int and b in (0,1) for b in world),'profile series')
    expect=(3,3,3) if profile=='steady-strong-low' else (7,13,13)
    need(all(sum(a==b for a,b in zip(w,w[2:]))==q and sum(w)==len(w)//2 for w,q in zip((world[:12],world[12:30],world[30:48]),expect)),'fixed stationary structural rates')
def audit(root,probe,plan_sha,cold_sha,inv_sha,probe_sha):
    root,probe=map(pathlib.Path,(root,probe));need(root.is_absolute() and root.resolve()==root,'restore root')
    plan,cold,inv,read=(load(root/'PLAN.json',plan_sha),load(root/'COLD_REPORT.json',cold_sha),load(root/'CUSTODY_INVENTORY.json',inv_sha),load(probe,probe_sha))
    need(plan['design_sha256']=='65040526619c55718d54c8f7ed1352a39e4732fe31dc1612132c2b56d2d1c61b' and plan['schema']=='i3-native-personal-perceptual-gap-two-stationary-stronger-signal-dev-20270101/v1' and cold['schema']=='i3-origin-perceptual-gap-two-stationary-stronger-signal-cohort-cold/v1' and cold['complete_pairs']==64 and cold['sealed']==128 and cold['scientific_verdict']==read['scientific_verdict']=='NOT_ISSUED','complete DEV')
    need(read['plan_sha256']==plan_sha and read['cold_sha256']==cold_sha and read['inventory_sha256']==inv_sha,'probe source pins')
    rr={(z['pair'],z['issue_tick']):z for z in read['rows'] if z['primary']};need(len(rr)==sum(z['primary'] for z in read['rows']),'unique primary roster')
    files={f['path']:f for f in inv['files']};rec={v['unit']:v for v in cold['receipts']};pairs={v['pair']:v for v in cold['pairs']}
    rows=[];names=set()
    for i,u in enumerate(plan['units']):
        if u['arm']!='perceptual-feedback-truth':continue
        rel=f'unit-{i:02}/ORIGINAL.json.gz';p=root/rel;f=files[rel];q=rec[u['unit']];name=u['pair'];pair=pairs[name];need(name not in names and p.is_file() and not p.is_symlink() and p.resolve()==p,'original path or duplicate');names.add(name)
        b=p.read_bytes();need(len(b)==f['bytes']==q['gzip_bytes'] and h(b)==f['sha256']==q['gzip_sha256'],'gzip identity')
        raw=gzip.decompress(b);need(len(raw)==q['raw_bytes'] and h(raw)==q['raw_sha256'],'raw identity');x=json.loads(raw)
        need(x['manifest_id']==q['manifest_id'] and x['manifest']['world']==u['world'] and pair['status']=='DEV_MATCHED_PERCEPTUAL_FEEDBACK_OBSERVER_PARITY_WITNESSED','original and paired identity')
        world=seq(u['world']);prof=u['stock_pattern'];verify_rate_events(prof,world)
        ss=x['private_perceptual_feedback_settlement']['rows'];by={z['issue_tick']:z for z in pair['personal_feedback_diagnostic']['rows']}
        ext={z['t']:z for z in pair['external_diagnostic']['rows']};need(len(ext)==len(pair['external_diagnostic']['rows']),'unique external labels')
        for issue,z in by.items():
            a=rr.get((name,issue))
            if a is None:
                need(not(z['defined_forecast'] and z['gap']==2 and 13<=z['source_paid_capture']<z['target_capture']<=48 and phase(z['source_paid_capture'])==phase(z['target_capture'])),'missing primary probe row')
                continue
            s,t=z['source_paid_capture'],z['target_capture']
            need((a['conditional'] is not None)==(a['support']==2) and len(a['selected_edges'])==a['support'] and z['gap']==2 and a['block']==u['block'] and a['profile']==prof,'predeclared probe roster identity')
            stamps=ss[issue-1]['after_decision'];ring={v[0]:v[1] for v in stamps['slots'] if v is not None}
            need(stamps['latest']==s-1 and s-1 in ring and type(ring[s-1]) is bool,'actual latest paid source')
            pp=privileged(prof,s,t,ring[s-1]) # fixed before labels
            e=ext.get(issue);need(e is not None and e['perceptual_target']==t and e['actual_future_bit'] is a['external_bit'] and (a['external_bit'] is None or type(a['external_bit']) is bool) and (a['personal_bit'] is not None)==(z['disposition']=='SETTLED_PERSONAL_PAID_CAPTURE'),'label identity')
            if a['personal_bit'] is not None:need(a['personal_bit'] is z['paid_bit'],'paid identity')
            rows.append({'pair':name,'block':u['block'],'profile':prof,'issue_tick':issue,'source_paid_bit':ring[s-1],'scheduled_target_bit':bool(world[t-1]),'privileged':str(pp),**{k:a[k] for k in ('conditional','native','external_bit','personal_bit')}})
    need(len(names)==64 and len(rows)==len(rr),'exact primary denominators')
    def both(z):return {label:{'all_primary_labels':summarize(z,label,False),'conditional_supported_labels':summarize(z,label,True)} for label in ('external_bit','personal_bit')}
    cells=[{'block':b,'profile':p,**both([r for r in rows if (r['block'],r['profile'])==(b,p)])} for b in ('primary','technical-repeat') for p in ('steady-strong-low','steady-strong-high')]
    return {'schema':'i3-dev-gap-two-stationary-stronger-privileged-known-rate-diagnostic/v1','scope':'ANCILLARY_PRIVILEGED_PREREGISTERED_ECOLOGICAL_RATE_NOT_AVAILABLE_TO_INDIVIDUAL_NO_LEARNING_NO_COST_NO_POLICY_OR_CAUSAL_CLAIM','scientific_verdict':'NOT_ISSUED','plan_sha256':plan_sha,'cold_sha256':cold_sha,'inventory_sha256':inv_sha,'probe_sha256':probe_sha,'all':both(rows),'cells':cells,'rows':rows}
if __name__=='__main__':
    root,probe,plan,cs,ins,ps,out=sys.argv[1:];v=audit(root,probe,plan,cs,ins,ps);b=json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'
    with pathlib.Path(out).open('xb') as f:f.write(b)
    print(h(b))
