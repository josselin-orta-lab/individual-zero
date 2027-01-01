"""Full prior payload review extended to the fourth stop, no native execution."""
from pathlib import Path
from tools import i3_internal_dev_ledger as L
from tools import i3_internal_twenty_eight_dev_ledger as V8
from tools.i3_origin_personal_perceptual_local_paid_skill_dev import scan_payload as P
from tools.i3_origin_personal_perceptual_local_paid_skill_dev.prior import PRIOR
from tools.i3_exact_coordinate_match import CoordinateMatcher
from .stops import FOURTH,verify_fourth,local_fourth,REPORT
candidate=P.candidate
patterns=P.patterns
def known_before_fourth(prior_roots,stop1,stop2,stop3,prior35):
    mapping=L.strict(L.read(Path(prior_roots)))|{'personal-perceptual-gap-two-retained-paid':str(prior35)}
    L.need(len(mapping)==len(PRIOR)==34 and len(set(mapping.values()))==34,'prior root identities')
    known=set()
    for spec in PRIOR:
        b=L.read(Path(mapping[spec['study']])/'PLAN.json')
        L.need(L.h(b)==spec['plan_sha256'],'prior exact plan pin')
        p=L.strict(b);w={u[k] for u in p['units'] for k in spec['coordinate_fields']}
        L.need(len(w)==spec['distinct_numeric_coordinates'] and not known&w,'prior collision');known.update(w)
    L.need(len(known)==6544,'completed coordinates')
    a,_=V8.first_stop(V8.local_read(stop1),known);b,_=V8.verify_arrival(V8.local_arrival(stop2),known);c,_=V8.verify_third(V8.local_third(stop3),known)
    L.need([a,b,c]==REPORT['stopped_reservations'][:3] and len(known)==7184 and L.h(L.canon(sorted(known)))=='bd5d6efb974e73cf570d7a6436852d33f43067f6875721df4d1999de79348bb4','prior three stops')
    return known
def extend(old,candidates_raw,known,fourth_root):
    numbers=candidate(candidates_raw)
    L.need(old['schema']=='i3-internal-dev-thirty-four-plus-three-stopped-payload-exclusion-review/v1' and old['prior_coordinates']==7184 and old['candidate_sha256']==L.h(candidates_raw) and old['coordinate_set_sha256']==L.h(L.canon(numbers)) and old['stopped_reservations']==REPORT['stopped_reservations'][:3] and len(known)==7184,'previous scan identity')
    L.need(old['scope']=='EXACT_THIRTY_FOUR_RESTORED_NATIVE_CORPORA_PLUS_THREE_CONSUMED_STOPS_NOT_LIVE_GIT_OR_GLOBAL_FRESHNESS' and old['global_freshness']=='NOT_ESTABLISHED' and old['candidate_numbers']==len(numbers) and old['totals']=={'stored_files':14512,'stored_bytes':395536300,'decoded_originals':2688,'decoded_original_bytes':2244244998} and type(old['matches']) is list and type(old['coordinate_conflicts']) is list,'prior payload scope or counts')
    L.need(old['coordinate_conflicts']==[str(x) for x in sorted(set(numbers)&known)] and old['status']==('MATCH_STOP' if old['coordinate_conflicts'] or old['matches'] else 'NO_MATCH_REVIEWED_RESTORED_PAYLOADS_ONLY'),'old coordinate comparison')
    seen=set(known);fourth,files=verify_fourth(local_fourth(fourth_root),seen)
    L.need(fourth==REPORT['stopped_reservations'][3] and len(seen)==8784 and L.h(L.canon(sorted(seen)))==REPORT['known_coordinate_set_sha256'],'fourth receipt and union')
    matcher=CoordinateMatcher(numbers);matches=list(old['matches'])
    for rel,raw in files.items():
        for n,present in matcher.matches(raw).items():
            if present:matches.append({'study':FOURTH['study'],'path':rel,'coordinate':str(n),'representations_hex':present})
    conflicts=sorted(set(numbers)&seen)
    return old|{'schema':'i3-internal-dev-thirty-four-plus-four-stopped-payload-exclusion-review/v1','status':'MATCH_STOP' if conflicts or matches else 'NO_MATCH_REVIEWED_RESTORED_PAYLOADS_ONLY','scope':'EXACT_THIRTY_FOUR_RESTORED_NATIVE_CORPORA_PLUS_FOUR_CONSUMED_STOPS_NOT_LIVE_GIT_OR_GLOBAL_FRESHNESS','prior_coordinates':len(seen),'coordinate_conflicts':[str(c) for c in conflicts],'matches':matches,'stopped_reservations':old['stopped_reservations']+[fourth]}
def scan(repo,registry,candidates_raw,prior_roots,stop1,stop2,stop3,prior35,stop4):
    result=P.scan(repo,registry,candidates_raw,prior_roots,stop1,stop2,stop3,prior35)
    known=known_before_fourth(prior_roots,stop1,stop2,stop3,prior35)
    return extend(result,candidates_raw,known,stop4)
if __name__=='__main__':
    import sys
    repo,registry,candidates,prior_roots,stop1,stop2,stop3,prior35,stop4=sys.argv[1:]
    print(L.canon(scan(repo,registry,L.read(Path(candidates)),prior_roots,stop1,stop2,stop3,prior35,stop4)).decode(),end='')
