"""Prospective detached comparison using precise paid chronological prefix.
Never imported by native Life or policy; consumes only sealed cold originals.
A retained prediction is computed before reading target labels. No new fee,
performance/policy integration, or scientific verdict is claimed.
"""
import collections,gzip,json,pathlib,sys
from fractions import Fraction as F
from .lag2_probe import need,h,load,primary,estimate as recent_estimate
from .retention_prefix import Prefix,consume,query
from .retention_compare import compare
from .contract import SOURCE_LOCK,DOMAIN,UNIT_COUNT,PAIR_COUNT

def issue_predictions(prefix,occurrence,snapshot,raw_receipt):
    # The estimator interface cannot accept labels, score, world or phase.
    need(type(occurrence) is dict and set(occurrence)=={'issue_tick','source_paid_capture','gap'},'minimal paid query occurrence only')
    recent=recent_estimate(occurrence,snapshot,raw_receipt)
    status='TARGET_NOT_GAP2';retained=ed=ag=None
    if occurrence['gap']==2:
        v=query(prefix,occurrence['source_paid_capture']-1,occurrence['issue_tick']-1,2)
        retained=v.wet_probability;ed=v.disjoint_edges;ag=v.agreeing_edges;status=v.status
        need(ed>=recent['available_disjoint'] and (recent['conditional'] is None or retained is not None),'retention support vs bounded paid ring')
    return recent,retained,ed,ag,status

def audit(root,ps,cs,is_):
    root=pathlib.Path(root);need(root.is_absolute() and root.resolve()==root,'restore root')
    plan,cold,inv=load(root/'PLAN.json',ps),load(root/'COLD_REPORT.json',cs),load(root/'CUSTODY_INVENTORY.json',is_)
    need(plan['schema']==DOMAIN and plan['source_lock']==SOURCE_LOCK and cold['complete_pairs']==PAIR_COUNT and cold['sealed']==UNIT_COUNT and cold['scientific_verdict']=='NOT_ISSUED','complete DEV')
    files={f['path']:f for f in inv['files']};rec={v['unit']:v for v in cold['receipts']};pairs={v['pair']:v for v in cold['pairs']}
    need(len(pairs)==PAIR_COUNT and len(rec)==UNIT_COUNT and len(files)==len(inv['files']),'unique cold roster')
    issued=[];primary_rows=[];details=[];names=set()
    for i,u in enumerate(plan['units']):
        if u['arm']!='perceptual-feedback-truth':continue
        rel=f'unit-{i:02}/ORIGINAL.json.gz';p=root/rel;f=files[rel];q=rec[u['unit']];name=u['pair'];pair=pairs[name]
        need(name not in names and p.is_file() and not p.is_symlink() and p.resolve()==p,'original path or duplicate');names.add(name)
        b=p.read_bytes();need(len(b)==f['bytes']==q['gzip_bytes'] and h(b)==f['sha256']==q['gzip_sha256'],'gzip identity')
        raw=gzip.decompress(b);need(len(raw)==q['raw_bytes'] and h(raw)==q['raw_sha256'],'raw identity');x=json.loads(raw)
        need(x['manifest_id']==q['manifest_id'] and x['manifest']['world']==u['world'] and x['manifest']['experimental_policy']['name']==u['policy'] and pair['status']=='DEV_MATCHED_PERCEPTUAL_FEEDBACK_OBSERVER_PARITY_WITNESSED','original and paired identity')
        ss=x['private_perceptual_feedback_settlement']['rows'];tr=x['trace'];ext={z['t']:z for z in pair['external_diagnostic']['rows']};need(len(ext)==len(pair['external_diagnostic']['rows']),'unique external issue')
        defined=[z for z in pair['personal_feedback_diagnostic']['rows'] if z['defined_forecast']];by={z['issue_tick']:z for z in defined};need(len(by)==len(defined) and len(ss)==len(tr),'unique issue and settlement roster')
        s=Prefix();used=set()
        for pulse,r in enumerate(ss):
            t=pulse+1;need(r['t']==t,'settlement chronology');s=consume(s,pulse,r['storage'],r['after_decision'])
            z=by.get(t)
            if z is None:continue
            used.add(t);qr=tr[pulse]['info']['dev_personal_perceptual_feedback']['query'];need(r['query']==qr and qr['status']=='MEASURED','query occurrence')
            # Both estimates consume only the paid prefix and actual query.
            occurrence={k:z[k] for k in ('issue_tick','source_paid_capture','gap')}
            recent,retained,ed,ag,status=issue_predictions(s,occurrence,r['after_decision'],qr['raw_receipt'])
            # Labels are accessed only after both predictions/refusals fixed.
            e=ext.get(t);actual=None
            if e is not None:
                need(e['perceptual_target']==z['target_capture'] and e['support']==z['support'] and F(e['wet']+1,e['support']+2)==F(recent['native']),'external query identity');actual=e['actual_future_bit'];need(actual is None or type(actual) is bool,'typed actual label')
            personal=z['paid_bit'] if z['disposition']=='SETTLED_PERSONAL_PAID_CAPTURE' else None
            if personal is not None:need(type(personal) is bool and (F(recent['native'])-int(personal))**2==F(z['squared_error']),'subjective score identity')
            out={'pair':name,'block':u['block'],'profile':u['stock_pattern'],'issue_tick':t,'external_bit':actual,'personal_bit':personal,'retained':retained,'recent':None if recent['conditional'] is None else F(recent['conditional']),'native':F(recent['native'])};issued.append(out)
            if primary(z):primary_rows.append(out)
            details.append({k:(str(v) if type(v) is F else v) for k,v in out.items()}|{'primary':primary(z),'retained_status':status,'retained_disjoint':ed,'retained_agree':ag,'recent_disjoint':recent['available_disjoint'],'recent_status':recent['refusal']})
        need(used==set(by),'missing defined forecast in prefix')
    need(len(names)==PAIR_COUNT and len(issued)==sum(c['all_measured']['defined_forecasts'] for c in cold['cohort_readout']['cells']),'defined forecast denominator')
    return {'schema':'i3-dev-detached-retained-paid-lag2-comparison/v1','scope':'ACTUAL_PAID_CHRONOLOGICAL_PREFIX_ONLY_FIXED_OLDEST_DISJOINT_RETAINED_VS_NEWEST_TWO_NO_FEE_OR_CAUSAL_GAIN','scientific_verdict':'NOT_ISSUED','activation':'NOT_AUTHORIZED','plan_sha256':ps,'cold_sha256':cs,'inventory_sha256':is_,'all':compare(issued),'primary':compare(primary_rows),'rows':details}
if __name__=='__main__':
    root,ps,cs,is_,out=sys.argv[1:];v=audit(root,ps,cs,is_);b=json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'
    with pathlib.Path(out).open('xb') as f:f.write(b)
    print(h(b))
