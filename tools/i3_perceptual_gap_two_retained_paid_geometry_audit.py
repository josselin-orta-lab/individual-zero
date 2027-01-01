"""Prospective ancillary of #31 raw geometry and paid observations.
Compare actual paid availability at nominal perceptual vs original funded
arrival deadline on same recorded trajectory, NOT an arrival-debt
counterfactual, charge estimate, score relabel, or causal effect.
"""
import collections,gzip,hashlib,json,pathlib,sys
def need(x,msg):
    if not x:raise ValueError(msg)
def h(x):return hashlib.sha256(x).hexdigest()
def load(p,sha):
    need(p.is_file() and not p.is_symlink() and p.resolve()==p,'unsafe evidence path');b=p.read_bytes();need(h(b)==sha,'evidence digest');return json.loads(b)
def dist(a,b):return abs(a[0]-b[0])+abs(a[1]-b[1])
def phase(t):return 1 if t<=12 else 2 if t<=30 else 3
def primary(z):
    s,t=z['source_paid_capture'],z['target_capture']
    return z['defined_forecast'] and z['gap']==2 and s>=13 and t>=13 and t<=48 and phase(s)==phase(t)
def at(trace,water,origin,k):
    if k>len(trace):return {'distance':None,'storage':'BEYOND_NATIVE_TERMINAL'}
    d=dist(water[k-1]['pre_pos'],origin);status=trace[k-1]['info']['dev_personal_perceptual_feedback']['storage']['status']
    if status in ('STAMP_STORED','STAMP_UNFUNDED'):need(d<=1,'paid/visible bit outside cardinal neighborhood')
    if status=='NO_VISIBLE_OBSERVATION':need(d>1,'invisible yet in geometric capture radius')
    return {'distance':d,'storage':status}
def compare(z,trace,water,origin,pair):
    i,t,a=z['issue_tick'],z['target_capture'],z['arrival_target'];s=z['source_paid_capture'];n=len(trace)
    need(z['defined_forecast'] and 1<=s<i<t==a-1 and t-s==z['gap'] and i<=n,'nominal target chronology')
    di=dist(water[i-1]['pre_pos'],origin);need(di==a-i and di>=2,'funded shortest route geometry')
    old=at(trace,water,origin,a);new=at(trace,water,origin,t)
    need(new['storage']==z['target_storage_status'],'exact target storage receipt')
    if z['disposition']=='SETTLED_PERSONAL_PAID_CAPTURE':need(new['storage']=='STAMP_STORED','settled without paid target')
    choice=trace[i-1]['option'];closer=dist(water[i-1]['post_pos'],origin)<di
    return {'pair':pair,'issue_tick':i,'source_paid_capture':s,'perceptual_target':t,'arrival_target':a,'issue_distance':di,'selected_origin_option':choice=='goto-boire:0,0','first_action_closer':closer,'nominal_target':new,'arrival_observation_only':old,'registered':z['registration_status']=='PERCEPTUAL_DEBT_STORED_MASKED','settled':z['disposition']=='SETTLED_PERSONAL_PAID_CAPTURE'}
def summarize(rows):
    x=collections.Counter((z['nominal_target']['storage'],z['arrival_observation_only']['storage']) for z in rows)
    nom={ (z['pair'],z['perceptual_target']) for z in rows if z['nominal_target']['storage']=='STAMP_STORED'}
    old={ (z['pair'],z['arrival_target']) for z in rows if z['arrival_observation_only']['storage']=='STAMP_STORED'}
    out={'forecasts':len(rows),'pairs':len({z['pair'] for z in rows}),'selected_origin':sum(z['selected_origin_option'] for z in rows),'first_action_closer':sum(z['first_action_closer'] for z in rows),'registered':sum(z['registered'] for z in rows),'settled':sum(z['settled'] for z in rows),'nominal_paid':sum(z['nominal_target']['storage']=='STAMP_STORED' for z in rows),'nominal_distinct_paid':len(nom),'arrival_paid_availability':sum(z['arrival_observation_only']['storage']=='STAMP_STORED' for z in rows),'arrival_distinct_paid_availability':len(old),'nominal_only_paid':sum(z['nominal_target']['storage']=='STAMP_STORED' and z['arrival_observation_only']['storage']!='STAMP_STORED' for z in rows),'arrival_only_paid':sum(z['arrival_observation_only']['storage']=='STAMP_STORED' and z['nominal_target']['storage']!='STAMP_STORED' for z in rows),'nominal_physical_origin':sum(z['nominal_target']['distance']==0 for z in rows),'arrival_physical_origin':sum(z['arrival_observation_only']['distance']==0 for z in rows),'target_status_cross_tab':[{'nominal':k[0],'arrival_availability':k[1],'count':v} for k,v in sorted(x.items())]}
    need(len(rows)==sum(x.values()) and out['settled']<=out['nominal_paid'] and out['settled']<=out['registered'],'geometry denominators');return out
def audit(root,ps,cs,is_):
    root=pathlib.Path(root);need(root.is_absolute() and root.resolve()==root,'restore root')
    plan,cold,inv=load(root/'PLAN.json',ps),load(root/'COLD_REPORT.json',cs),load(root/'CUSTODY_INVENTORY.json',is_)
    need(plan['schema']=='i3-native-personal-perceptual-gap-two-retained-paid-dev-20270101/v1' and plan['source_lock']['source_commit']=='fec802a3a0149212ea5b9caa49e6a22f6b3c3586' and plan['source_lock']['source_sha256']=='f6a9a0a5e8b1918b7dc5730e39d426abf04245d8176e0ae5fb904722a2fdeced','source')
    need(cold['complete_pairs']==160 and cold['sealed']==320 and cold['scientific_verdict']=='NOT_ISSUED','complete DEV')
    files={f['path']:f for f in inv['files']};rec={v['unit']:v for v in cold['receipts']};pairs={v['pair']:v for v in cold['pairs']}
    rows=[];names=set()
    for i,u in enumerate(plan['units']):
        if u['arm']!='perceptual-feedback-truth':continue
        rel=f'unit-{i:02}/ORIGINAL.json.gz';p=root/rel;f=files[rel];q=rec[u['unit']];name=u['pair'];pair=pairs[name];need(name not in names and p.is_file() and not p.is_symlink() and p.resolve()==p,'original path or duplicate');names.add(name)
        b=p.read_bytes();need(len(b)==f['bytes']==q['gzip_bytes'] and h(b)==f['sha256']==q['gzip_sha256'],'gzip identity')
        raw=gzip.decompress(b);need(len(raw)==q['raw_bytes'] and h(raw)==q['raw_sha256'],'raw identity');x=json.loads(raw)
        need(x['manifest_id']==q['manifest_id'] and x['manifest']['world']==u['world'] and x['manifest']['experimental_policy']['name']==u['policy'] and pair['status']=='DEV_MATCHED_PERCEPTUAL_FEEDBACK_OBSERVER_PARITY_WITNESSED','original and paired identity')
        tr=x['trace'];water=q['water_path']['rows'];origin=x['manifest']['world']['spawn'];need(q['water_path']['status']=='WATER_CHANNEL_AND_ORIGIN_BIT_REPLAY_MATCHED' and len(tr)==len(water)==q['steps']==pair['steps'],'physical trace roster')
        for k,(a,b) in enumerate(zip(tr,water,strict=True),1):need(a['t']==b['t']==k and a['pos']==b['post_pos'] and b['pre_pos']==(origin if k==1 else tr[k-2]['pos']),'pre/post physical position')
        rr=[compare(z,tr,water,origin,name)|{'block':u['block'],'profile':u['stock_pattern'],'is_primary':primary(z)} for z in pair['personal_feedback_diagnostic']['rows'] if z['defined_forecast']]
        a=summarize(rr);need(a['forecasts']==pair['personal_feedback_diagnostic']['defined_paid_forecasts'] and a['nominal_paid']==pair['personal_feedback_diagnostic']['paid_target_opportunities'] and a['settled']==pair['receipt_semantics']['feedback_settled'],'personal denominator')
        rows+=rr
    need(len(names)==160 and len({(z['pair'],z['issue_tick']) for z in rows})==len(rows),'forecast roster')
    cells=[]
    for b in ('primary','technical-repeat'):
        for p in ('stable-low','balanced-lag2-neutral','stable-high','switch-low-high','switch-high-low'):
            rr=[z for z in rows if z['block']==b and z['profile']==p];pr=summarize([z for z in rr if z['is_primary']]);reference=next(x for x in cold['cohort_readout']['cells'] if (x['block'],x['profile'])==(b,p))['primary_post_both_same_segment_gap2']
            need(pr['forecasts']==reference['measured_queries'] and pr['nominal_paid']==reference['paid_target_opportunities'] and pr['settled']==reference['paid_returns'],'primary readout reconciliation')
            cells.append({'block':b,'profile':p,'all':summarize(rr),'primary':pr})
    return {'schema':'i3-dev-perceptual-feedback-geometry-ancillary/v1','scope':'ACTUAL_RECORDED_GEOMETRY_AND_PAID_AVAILABILITY_AT_BOTH_TIMES_NOT_ARRIVAL_DEBT_COUNTERFACTUAL_OR_CAUSAL_GAIN','scientific_verdict':'NOT_ISSUED','plan_sha256':ps,'cold_sha256':cs,'inventory_sha256':is_,'all':summarize(rows),'primary':summarize([z for z in rows if z['is_primary']]),'cells':cells,'rows':rows}
if __name__=='__main__':
    root,ps,cs,is_,out=sys.argv[1:];v=audit(root,ps,cs,is_);b=json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'
    with pathlib.Path(out).open('xb') as f:f.write(b)
    print(h(b),v['all'],v['primary'])
