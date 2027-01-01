"""Re-audit 34 existing cold corpora and five distinct consumed zero-life stops."""
import os,sys
from pathlib import Path
from tools import i3_internal_dev_ledger as L
from tools import i3_internal_thirty_four_dev_ledger as V
from tools import i3_internal_twenty_eight_dev_ledger as V8
from tools.i3_origin_personal_perceptual_local_paid_skill_dev.prior import PRIOR
from tools.i3_origin_personal_perceptual_local_paid_skill_dev import stopped_prior as S
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev import stopped_prior as T
HERE=T.HERE
FORBIDDEN={'i3.runtime.life','i3.modules.world'}
def audit(repo,prior_roots,stop1,stop2,stop3,newroot,stop4,stop5):
    repo=Path(repo);L.need(repo.is_absolute() and repo.resolve()==repo,'unsafe repository')
    L.need(not FORBIDDEN&set(sys.modules),'native execution module loaded')
    pb=L.read(repo/V.HERE/'COHORT_LEDGER.json');L.need(L.h(pb)=='b7d7be247e558c79669c164510fed237ba1175d19dc5b59ed290a18f61f10109','previous full cold report pin')
    rb=L.read(Path(prior_roots));mapping=L.strict(rb)
    L.need(len(mapping)==33 and len({*mapping.values(),str(stop1),str(stop2),str(stop3),str(newroot),str(stop4),str(stop5)})==39,'distinct evidence roots')
    old=V.audit(repo,repo/V.HERE/'REGISTRY.json',prior_roots,stop1,stop2,stop3,newroot)
    L.need(L.canon(old)==pb,'previous full cold chain differs')
    mapping=mapping|{V.STUDY:str(newroot)}
    rows=[v for k in V.CATEGORIES+('personal_perceptual_gap_two_retained_paid_studies',) for v in old[k]];prior={x['study']:x for x in PRIOR}
    L.need(len(rows)==len(prior)==len(mapping)==34 and set(mapping)==set(prior)=={x['study'] for x in rows},'exact completed prior roster')
    seen=set()
    for row in rows:
        k=row['study'];raw=L.read(Path(mapping[k])/'PLAN.json');L.need(L.h(raw)==row['plan_sha256']==prior[k]['plan_sha256'],'prior plan pin')
        p=L.strict(raw);coords={u[f] for u in p['units'] for f in prior[k]['coordinate_fields']}
        L.need(len(coords)==row['numeric_coordinates']==prior[k]['distinct_numeric_coordinates'] and not seen&coords,'prior coordinate collision');seen.update(coords)
    L.need(len(seen)==6544,'completed coordinate count')
    a,_=V8.first_stop(V8.local_read(stop1),seen);b,_=V8.verify_arrival(V8.local_arrival(stop2),seen);c,_=V8.verify_third(V8.local_third(stop3),seen)
    L.need([a,b,c]==old['stopped_reservations'] and len(seen)==7184 and L.h(L.canon(sorted(seen)))==old['known_coordinate_set_sha256'],'three prior stops')
    reg=S.registry(repo/S.HERE/'STOP_REGISTRY.json')
    d,_=S.verify(S.local_stop(stop4),seen,reg)
    L.need(len(seen)==8784 and sum(v['consumed_coordinates'] for v in (a,b,c,d))==2240 and all(v['native_lives']==v['motor_ticks']==0 for v in (a,b,c,d)),'four stops/no native count')
    L.need(old['totals']['studies']==34 and old['totals']['assigned']==2688 and old['totals']['motor_ticks']==122752 and old['totals']['paired_seed_count']==1264 and old['totals']['numeric_study_coordinates']==6544,'no completed-corpus count change')
    L.need(not FORBIDDEN&set(sys.modules) and L.read(Path(prior_roots))==rb,'native import or prior map changed')
    four={'schema':'i3-internal-thirty-four-cohort-four-stops-ledger/v1','status':'THIRTY_FOUR_DISTINCT_INTERNAL_DEV_COLD_EVIDENCE_AND_FOUR_STOPS_VERIFIED','previous_report_sha256':L.h(pb),'fourth_stop_registry_sha256':S.REGISTRY_SHA,'totals':old['totals'],'completed_study_report_unchanged':True,'stopped_reservations':[a,b,c,d],'known_consumed_coordinates':len(seen),'known_coordinate_set_sha256':L.h(L.canon(sorted(seen))),'stopped_coordinates':2240,'combined_gate':'NONE','scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED','scope':'Technical cold evidence only; four zero-life stops, fourth has no numeric exit receipt; no pooled effect, external independence, mediation or scientific admission.'}
    four_raw=L.read(repo/S.HERE/'COHORT_LEDGER.json')
    L.need(L.h(four_raw)=='88a2ea85c32c4d4a8b991e85c67333531d75d8672b52dd52bf8f8f5b045d95cc' and L.canon(four)==four_raw,'prior four stop chain differs')
    e,_=T.verify(T.local_stop(stop5),seen,T.registry(repo/HERE/'STOP_REGISTRY.json'))
    L.need(len(seen)==10384 and sum(v['consumed_coordinates'] for v in (a,b,c,d,e))==3840 and e['native_lives']==e['motor_ticks']==0,'fifth stop must not change native count')
    L.need(not FORBIDDEN&set(sys.modules),'native execution module loaded')
    return {'schema':'i3-internal-thirty-four-cohort-five-stops-ledger/v1','status':'THIRTY_FOUR_DISTINCT_INTERNAL_DEV_COLD_EVIDENCE_AND_FIVE_STOPS_VERIFIED','previous_report_sha256':L.h(four_raw),'fifth_stop_registry_sha256':T.REGISTRY_SHA,'totals':old['totals'],'completed_study_report_unchanged':True,'stopped_reservations':[a,b,c,d,e],'known_consumed_coordinates':len(seen),'known_coordinate_set_sha256':L.h(L.canon(sorted(seen))),'stopped_coordinates':3840,'combined_gate':'NONE','scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED','scope':'Technical cold evidence only; five zero-life stops, fourth and fifth have no numeric exit receipt; no pooled effect, external independence, mediation or scientific admission.'}
if __name__=='__main__':
    repo,prior_roots,s1,s2,s3,newroot,s4,s5,out=sys.argv[1:];p=Path(out);L.need(p.is_absolute() and p.parent.resolve()==p.parent and not p.exists(),'fresh output required')
    v=L.canon(audit(repo,prior_roots,s1,s2,s3,newroot,s4,s5))
    with p.open('xb') as f:f.write(v);f.flush();os.fsync(f.fileno())
    print(L.h(v),len(v))
