"""Post-hoc descriptive alignment of #32 prior paid edges and target regime.
Uses only preserved exact prior results; does not generate a predictor, change
source, rerun lives, or establish causal effect of sampling/phase.
"""
import collections,gzip,hashlib,json,pathlib,sys
from fractions import Fraction as F
def need(x,msg):
    if not x:raise ValueError(msg)
def h(x):return hashlib.sha256(x).hexdigest()
def load(p,sha):
    b=p.read_bytes();need(p.is_file() and not p.is_symlink() and p.resolve()==p and h(b)==sha,'exact evidence bytes/path');return json.loads(b)
def phase(t):return 1 if t<=12 else 2 if t<=30 else 3
def seq(w):
    origin=w['spawn'];a=[v for p,v in w['water'] if p==origin];need(len(a)==1,'origin source')
    e={};need(type(a[0]['stock']) is int and a[0]['stock'] in (0,1),'stock bit')
    for t,k,p,b in w['changes']:
        need(k=='water_stock' and type(b) is int and b in (0,1),'change shape')
        if p==origin:need(t not in e,'duplicate');e[t]=b
    need(set(e)==set(range(1,49)),'stock time')
    return [a[0]['stock']]+[e[t] for t in range(1,48)]
def mean(a):
    a=list(a);return sum(a,F(0))/len(a) if a else None
def fmt(x):return None if x is None else {'exact':str(x),'decimal':float(x)}
def summary(z,label):
    eligible=[r for r in z if r[label] is not None];by=collections.defaultdict(list)
    for r in eligible:by[r['pair']].append(r)
    def err(r,k):return (F(r[k] if k!='constant' else '1/2')-int(r[label]))**2
    return {'rows':len(eligible),'pairs':len(by),'target_schedule_agree':sum(r['target_schedule_agree'] for r in eligible),'source_sensor_disagree':sum(r['source_sensor_disagree'] for r in eligible),'training_same_phase_rows':sum(r['train_scope']=='BOTH_EDGES_TARGET_PHASE' for r in eligible),'selected_train_agree':sum(r['training_agree'] for r in eligible),'selected_train_edges':2*len(eligible),'training_sensor_edge_disagree':sum(r['training_sensor_edge_disagree'] for r in eligible),'equal_pair_mse':{k:fmt(mean(mean(err(x,k) for x in v) for v in by.values())) for k in ('conditional','native','constant')}}
def audit(root,probe):
    root,probe=map(pathlib.Path,(root,probe));need(root.is_absolute() and root.resolve()==root,'restore root')
    plan=load(root/'PLAN.json','cf683486b5b5bca7e4503b9f183850ec257d07b1c07a176a57a5d2467afc9808')
    cold=load(root/'COLD_REPORT.json','aa88b5bdb02a1bf6a6e00b0ed1dcddd7ee6bd113aa482005129f6c3842ee0402')
    inv=load(root/'CUSTODY_INVENTORY.json','127039994b6b5f3b805a98e8593bb8231a02b16f041bb63e43b669d1c02b7f46')
    read=load(probe,'280726b0b25a0669561f685cf416372bcf425043a2931f7e3099f7b57b43d428')
    need(cold['complete_pairs']==64 and cold['sealed']==128 and cold['scientific_verdict']==read['scientific_verdict']=='NOT_ISSUED','complete DEV')
    rr={(z['pair'],z['issue_tick']):z for z in read['rows'] if z['primary']};need(len(rr)==113,'fixed primary roster')
    files={f['path']:f for f in inv['files']};rec={v['unit']:v for v in cold['receipts']};pairs={v['pair']:v for v in cold['pairs']}
    rows=[];names=set()
    for i,u in enumerate(plan['units']):
        if u['arm']!='perceptual-feedback-truth':continue
        rel=f'unit-{i:02}/ORIGINAL.json.gz';p=root/rel;f=files[rel];q=rec[u['unit']];name=u['pair'];pair=pairs[name];need(name not in names and p.is_file() and not p.is_symlink() and p.resolve()==p,'original path or duplicate');names.add(name)
        b=p.read_bytes();need(len(b)==f['bytes']==q['gzip_bytes'] and h(b)==f['sha256']==q['gzip_sha256'],'gzip identity')
        raw=gzip.decompress(b);need(len(raw)==q['raw_bytes'] and h(raw)==q['raw_sha256'],'raw identity');x=json.loads(raw)
        need(x['manifest_id']==q['manifest_id'] and x['manifest']['world']==u['world'] and pair['status']=='DEV_MATCHED_PERCEPTUAL_FEEDBACK_OBSERVER_PARITY_WITNESSED','original and paired identity')
        world=seq(u['world']);ss=x['private_perceptual_feedback_settlement']['rows'];by={z['issue_tick']:z for z in pair['personal_feedback_diagnostic']['rows']}
        for issue,z in by.items():
            a=rr.get((name,issue))
            if a is None:continue
            s,t=z['source_paid_capture'],z['target_capture'];need(z['gap']==2 and t-s==2 and s>=13 and phase(s)==phase(t) and t<=48,'primary identity')
            need(a['conditional'] is not None and a['support']==2 and len(a['selected_edges'])==2 and a['external_bit']==bool(world[t-1]),'probe primary identity')
            ring={v[0]:v[1] for v in ss[issue-1]['after_decision']['slots'] if v is not None};need(s-1 in ring,'source paid stamp')
            edges=a['selected_edges'];cla=[];dis=0
            for j,k,agreement in edges:
                need(j in ring and k in ring and k-j==2 and s-1 not in (j,k) and agreement==(ring[j]==ring[k]),'training edge exact')
                cla.append(phase(j+1)==phase(k+1)==phase(t));dis+=int(agreement!=(world[j]==world[k]))
            scope='BOTH_EDGES_TARGET_PHASE' if all(cla) else 'AT_LEAST_ONE_EDGE_OUTSIDE_TARGET_PHASE'
            rows.append({'pair':name,'block':u['block'],'profile':u['stock_pattern'],'issue_tick':issue,'train_scope':scope,'training_agree':sum(e[2] for e in edges),'training_sensor_edge_disagree':dis,'source_sensor_disagree':ring[s-1]!=bool(world[s-1]),'target_schedule_agree':world[s-1]==world[t-1],**{k:a[k] for k in ('conditional','native','external_bit','personal_bit')}})
    need(len(names)==64 and len(rows)==len(rr)==113 and sum(r['personal_bit'] is not None for r in rows)==82,'exact primary denominators')
    def both(z):return {label:summary(z,label) for label in ('external_bit','personal_bit')}
    def split(z):return {s:both([r for r in z if r['train_scope']==s]) for s in ('BOTH_EDGES_TARGET_PHASE','AT_LEAST_ONE_EDGE_OUTSIDE_TARGET_PHASE')}
    cells=[]
    for b in ('primary','technical-repeat'):
        for p in ('low-to-high','high-to-low'):
            z=[r for r in rows if (r['block'],r['profile'])==(b,p)];cells.append({'block':b,'profile':p,'all':both(z),'training_alignment':split(z)})
    return {'schema':'i3-dev-gap-two-training-target-alignment-posthoc/v1','scope':'POSTHOC_SAME_RECORDED_TRAJECTORIES_AND_PAID_EDGES_NOT_CAUSAL_OR_NEW_PREDICTOR','scientific_verdict':'NOT_ISSUED','all':both(rows),'training_alignment':split(rows),'cells':cells,'rows':rows}
if __name__=='__main__':
    root,probe,out=sys.argv[1:];v=audit(root,probe);b=json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'
    with pathlib.Path(out).open('xb') as f:f.write(b)
    print(h(b))
