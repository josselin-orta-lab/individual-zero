"""Thirty-three complete internal DEV corpora plus three zero-life stops.
Exact frozen cold readbacks, technical evidence only, no scientific verdict.
"""
import gzip,os,sys,importlib,tempfile
from pathlib import Path
from tools import i3_internal_dev_ledger as L
from tools import i3_internal_thirteen_dev_ledger as T
from tools import i3_internal_thirty_two_dev_ledger as V32
from tools import i3_internal_twenty_eight_dev_ledger as V8
from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev.prior import PRIOR
from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev.stops import STOPS
REGISTRY_SHA='6c0e86dfe4d573715fb18b58525fc5cdfaae693b8f3514b2b05d65ec97e8c4db'
HERE='docs/research/studies/i3-internal-thirty-three-cohort-three-stops-ledger-20270101'
PREV=V32.HERE
STUDY='personal-perceptual-gap-two-stationary-stronger-signal'
CATEGORIES=V32.CATEGORIES+('personal_perceptual_gap_two_stationary_signal_studies',)
FORBIDDEN={'i3.runtime.life','i3.modules.world'}
def inventory(root,spec,plan):
    root=Path(root)
    L.need(root.is_absolute() and root.resolve()==root and root.is_dir(),'unsafe feedback evidence root')
    raw=L.read(root/'CUSTODY_INVENTORY.json')
    L.need(L.h(raw)==spec['inventory_sha256'],'feedback inventory digest differs')
    inv=L.strict(raw)
    L.need(inv['schema']=='i3-origin-perceptual-gap-two-stationary-stronger-signal-originals-inventory/v1'
           and inv['classification']=='INTERNAL_DEV_ORIGINALS_NO_EXTERNAL_ATTESTATION'
           and inv['scientific_verdict']=='NOT_ISSUED','feedback inventory scope differs')
    expected=set(L.ROOT_MEMBERS);dirs=set()
    for i,unit in enumerate(plan['units']):
        base=f'unit-{i:02}';key=L.h(L.canon([spec['plan_sha256'],unit['index']])[:-1])
        dirs|={base,base+'/'+key}
        expected|={base+'/'+n for n in L.UNIT_MEMBERS}
        expected|={base+'/'+key+'/'+n for n in ('CLAIM.json','ENTERED.json')}
        if i%2:expected.add(base+'/PAIR.json')
    names=[row['path'] for row in inv['files']]
    L.need(len(names)==len(set(names)) and set(names)==expected,'feedback inventory roster differs')
    actual_files,actual_dirs=set(),set()
    for p in root.rglob('*'):
        L.need(not p.is_symlink() and p.resolve()==p,'unsafe feedback original path')
        rel=p.relative_to(root).as_posix()
        if p.is_file():actual_files.add(rel)
        elif p.is_dir():actual_dirs.add(rel)
        else:raise PermissionError('nonregular feedback original')
    L.need(actual_files==expected|{'CUSTODY_INVENTORY.json'} and actual_dirs==dirs,'feedback original roster differs')
    total=0
    for row in inv['files']:
        L.need(set(row)=={'path','bytes','sha256','git_blob_sha1'} and type(row['bytes']) is int and row['bytes']>0,'feedback inventory member shape')
        b=L.read(root/row['path'])
        L.need(len(b)==row['bytes'] and L.h(b)==row['sha256'] and L.blob(b)==row['git_blob_sha1'],'feedback original bytes differ')
        total+=len(b)
    L.need(total==inv['total_bytes'] and total+len(raw)==spec['total_bytes'] and len(actual_files)==spec['files'],'feedback custody totals differ')
    return {'files':len(actual_files),'bytes':total+len(raw),'inventory_sha256':L.h(raw)}





def feedback_audit(repo,root,spec,seen):
    for rel,pin in spec['transport_source_pins'].items():L.need(L.h(L.read(repo/rel))==pin,'transport source digest differs (not imported)')
    T.source_pins(repo,spec['source_pins'])
    for name,pin in spec['engine_observer_source_pins'].items():
        module=importlib.import_module(name.removeprefix('src/').removesuffix('.py').replace('/','.'))
        L.need(Path(module.__file__).resolve()==repo/name and L.h(L.read(repo/name))==pin,'cold observer source differs')
    from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev import contract as C,verify as V,readout as R
    from tools import i3_perceptual_gap_two_stationary_stronger_actual_work_audit as A,i3_perceptual_gap_two_stationary_stronger_opportunity_funnel_audit as F
    L.need(L.h(L.read(repo/C.STUDY/'READOUT_METHOD.md'))==spec['readout_method_sha256'],'prospective readout method differs')
    root=Path(root);L.need(root.is_absolute() and root.resolve()==root and root.is_dir(),'unsafe evidence root')
    pb,cb=L.read(root/'PLAN.json'),L.read(root/'COLD_REPORT.json');L.need(L.h(pb)==spec['plan_sha256'] and L.h(cb)==spec['cold_sha256'],'plan/cold pin')
    plan,cold=L.strict(pb),L.strict(cb);coords=C.check_plan(plan);binding=spec['external_binding']
    L.need(plan['schema']==spec['schema'] and len(coords)==spec['numeric_coordinates'] and not seen&coords and plan['prior_stopped_reservations']==STOPS and plan['custody']['claim_ref']==spec['claim_ref'] and plan['custody']['originals_ref']==spec['originals_ref'],'coordinate/context')
    L.need(binding['marker_commit']==spec['consumed_commit'] and binding['plan_sha256']==spec['plan_sha256'] and cold['external_binding']==binding,'independent external binding')
    L.need(cold['assigned']==cold['sealed']==spec['assigned'] and cold['complete_pairs']==spec['paired_seeds'] and cold['motor_ticks']==spec['motor_ticks'] and cold['status']==spec['expected_status'] and cold['partial_originals']==[] and cold['scientific_verdict']=='NOT_ISSUED' and cold['external_independence']=='NOT_ESTABLISHED','native disposition')
    L.need(len(cold['strata'])==16 and cold['personal_feedback_coverage_complete'] is spec['expected_coverage'] and all(p['status']=='DEV_MATCHED_PERCEPTUAL_FEEDBACK_OBSERVER_PARITY_WITNESSED' and 'custody' not in p for p in cold['pairs']),'parity or coverage differs')
    custody=inventory(root,spec,plan)
    remote=spec['remote_custody_method'];rb=L.read(repo/HERE/'PUBLIC_GIT_CUSTODY_RECEIPT.json');r=L.strict(rb)
    L.need(remote['scope']=='PUBLIC_GIT_FETCH_RAW_BYTES_PRE_AND_POST_REF_VERIFIED_REST_TREE_404_NOT_PASSED' and L.h(rb)==remote['unreferenced_raw_proof_sha256']==remote['fresh_branch_proof_sha256'],'raw public Git proof identity')
    L.need(r=={'status':'FRESH_GIT_RESTORE_BYTE_HASH_VERIFIED','commit':spec['original_commit'],'tree_sha':'8919e913d75a3d26f79cc49d4295f7a450812e17','files':spec['files'],'bytes':spec['total_bytes'],'inventory_sha256':spec['inventory_sha256']},'raw public Git proof differs')
    cv=spec['cross_version_cold'];L.need(cv=={'py311_sha256':spec['cold_sha256'],'py312_sha256':spec['cold_sha256'],'exact':True} and sys.version_info[:2] in ((3,11),(3,12)),'cross-version cold contract')
    rebuilt=L.canon(V.verify(root,binding));L.need(rebuilt==cb and inventory(root,spec,plan)==custody,'exact independent cold readback differs')
    rd=L.read(repo/HERE/'GAP_TWO_STATIONARY_STRONGER_PAIRED_READOUT.json');L.need(L.h(rd)==spec['readout_sha256'] and L.canon(R.readout(rebuilt,spec['cold_sha256']))==rd,'fixed readout differs');result=L.strict(rd)
    L.need(result['cells']==spec['expected_cells'] and result['coverage_only_all_four'] is spec['expected_coverage'] and result['total_measured_rows']==291 and result['scientific_verdict']=='NOT_ISSUED','readout denominators')
    work=L.read(repo/HERE/'GAP_TWO_STATIONARY_STRONGER_ACTUAL_WORK.json');funnel=L.read(repo/HERE/'GAP_TWO_STATIONARY_STRONGER_FUNNEL.json')
    L.need(L.h(work)==spec['actual_work_sha256'] and L.canon(A.audit(root,spec['plan_sha256'],spec['cold_sha256'],spec['inventory_sha256']))==work,'actual component cost ancillary differs')
    L.need(L.h(funnel)==spec['funnel_sha256'] and L.canon(F.audit(cold)|{'cold_sha256':spec['cold_sha256']})==funnel,'opportunity ancillary differs')
    wo,fu=L.strict(work),L.strict(funnel)
    L.need(wo['one_arm_per_pair']==spec['expected_actual_work'] and fu['primary']==spec['expected_primary_funnel'] and fu['all_measured']==spec['expected_all_funnel'],'ancillary denominators')
    from tools import i3_perceptual_gap_two_stationary_stronger_geometry_audit as G,i3_gap_two_stationary_stronger_known_rate_benchmark as A2,i3_gap_two_stationary_stronger_detached_probe_filter as F2
    from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev import lag2_probe as K
    geo=L.read(repo/HERE/'GAP_TWO_STATIONARY_STRONGER_GEOMETRY.json');probe=L.read(repo/HERE/'GAP_TWO_STATIONARY_STRONGER_LAG2_PROBE.json')
    filt=L.read(repo/HERE/'GAP_TWO_STATIONARY_STRONGER_LAG2_PROBE_DEV_FILTER.json');alignment=L.read(repo/HERE/'GAP_TWO_STATIONARY_STRONGER_PRIVILEGED_BENCHMARK.json')
    L.need(L.h(geo)==spec['geometry_sha256'] and L.canon(G.audit(root,spec['plan_sha256'],spec['cold_sha256'],spec['inventory_sha256']))==geo,'geometry ancillary differs')
    L.need(L.h(probe)==spec['probe_sha256'] and L.canon(K.audit(root,spec['plan_sha256'],spec['cold_sha256'],spec['inventory_sha256']))==probe,'prospective detached probe differs')
    pj=L.strict(probe);fj=L.strict(filt)
    L.need(L.h(filt)==spec['filter_sha256'] and L.canon(F2.summarize(pj)|{'dual_probe_sha256':spec['probe_sha256']})==filt and fj==spec['expected_filter'],'fixed development filter differs')
    L.need(L.h(alignment)==spec['privileged_sha256'] and L.canon(A2.audit(root,repo/HERE/'GAP_TWO_STATIONARY_STRONGER_LAG2_PROBE.json',spec['plan_sha256'],spec['cold_sha256'],spec['inventory_sha256'],spec['probe_sha256']))==alignment,'privileged diagnostic differs')
    gj,aj=L.strict(geo),L.strict(alignment)
    L.need({k:gj[k] for k in ('all','primary','cells')}==spec['expected_geometry'] and {k:pj[k] for k in ('all','primary','cells')}==spec['expected_probe'] and {k:aj[k] for k in ('all','cells')}==spec['expected_privileged'],'ancillary denominators')
    decoded=sum(len(gzip.decompress(L.read(root/f'unit-{i:02}'/'ORIGINAL.json.gz'))) for i in range(spec['assigned']));L.need(decoded==spec['decoded_original_bytes'],'decoded byte count')
    T.source_pins(repo,spec['source_pins']);seen.update(coords)
    return {'study':spec['study'],'schema':spec['schema'],'assigned':spec['assigned'],'sealed':cold['sealed'],'motor_ticks':cold['motor_ticks'],'paired_seeds':cold['complete_pairs'],'numeric_coordinates':len(coords),'dev_status':cold['status'],'personal_feedback_coverage_complete':result['coverage_only_all_four'],'readout_sha256':spec['readout_sha256'],'cells':result['cells'],'total_measured_rows':result['total_measured_rows'],'actual_work_sha256':spec['actual_work_sha256'],'funnel_sha256':spec['funnel_sha256'],'geometry_sha256':spec['geometry_sha256'],'probe_sha256':spec['probe_sha256'],'filter_sha256':spec['filter_sha256'],'privileged_sha256':spec['privileged_sha256'],'geometry':spec['expected_geometry'],'probe':spec['expected_probe'],'filter':spec['expected_filter'],'privileged_benchmark':spec['expected_privileged'],'actual_work_one_arm_per_pair':wo['one_arm_per_pair'],'all_measured_funnel':fu['all_measured'],'primary_funnel':fu['primary'],'plan_sha256':spec['plan_sha256'],'cold_sha256':spec['cold_sha256'],'original_commit':spec['original_commit'],'consumed_commit':spec['consumed_commit'],'originals_ref':spec['originals_ref'],'claim_ref':spec['claim_ref'],'custody':custody,'remote_custody_method':remote,'decoded_original_bytes':decoded,'cross_version_cold':cv,'reduction':'EXACT_NATIVE_MASKED_FEEDBACK_PARITY_AND_ACTUAL_PAID_RETURNS_NOT_POLICY_GAIN'}
def audit(repo,registry,prior_roots,stop1,stop2,stop3,newroot):
    repo=Path(repo);L.need(repo.is_absolute() and repo.resolve()==repo,'invalid repo')
    rr=L.read(Path(registry));L.need(L.h(rr)==REGISTRY_SHA,'unknown thirty-three-study registry');reg=L.strict(rr)
    L.need(Path(V32.__file__).resolve()==repo/'tools/i3_internal_thirty_two_dev_ledger.py' and L.h(L.read(Path(V32.__file__)))==reg['thirty_two_verifier_sha256'],'prior verifier differs')
    L.need(L.h(L.read(repo/PREV/'REGISTRY.json'))==reg['thirty_two_registry_sha256'] and L.h(L.read(repo/PREV/'COHORT_LEDGER.json'))==reg['thirty_two_report_sha256'],'prior report differs')
    rb=L.read(Path(prior_roots));mapping=L.strict(rb);L.need(len(mapping)==32 and len({*mapping.values(),str(stop1),str(stop2),str(stop3),str(newroot)})==36,'distinct roots')
    L.need(not FORBIDDEN&set(sys.modules),'native execution module loaded')
    old33=mapping['personal-perceptual-gap-two-stationary-signal'];older={k:v for k,v in mapping.items() if k!='personal-perceptual-gap-two-stationary-signal'}
    with tempfile.TemporaryDirectory(prefix='i3-thirty-three-prior-') as tmp:
        mp=Path(tmp)/'roots.json';mp.write_bytes(L.canon(older))
        old=V32.audit(repo,repo/PREV/'REGISTRY.json',mp,stop1,stop2,stop3,old33)
    L.need(L.canon(old)==L.read(repo/PREV/'COHORT_LEDGER.json'),'prior cold chain differs')
    rows=[v for k in CATEGORIES for v in old[k]];prior={x['study']:x for x in PRIOR}
    L.need(len(rows)==32 and set(mapping)==set(prior)=={x['study'] for x in rows},'prior roster')
    seen=set()
    for row in rows:
        name=row['study'];b=L.read(Path(mapping[name])/'PLAN.json');L.need(L.h(b)==row['plan_sha256']==prior[name]['plan_sha256'],'prior plan pin')
        p=L.strict(b);coords={u[k] for u in p['units'] for k in prior[name]['coordinate_fields']}
        L.need(len(coords)==row['numeric_coordinates'] and not seen&coords,'prior coordinate overlap');seen.update(coords)
    L.need(len(seen)==5424,'prior completed coordinates')
    a,_=V8.first_stop(V8.local_read(stop1),seen);b,_=V8.verify_arrival(V8.local_arrival(stop2),seen);c,_=V8.verify_third(V8.local_third(stop3),seen)
    L.need([a,b,c]==old['stopped_reservations'] and len(seen)==6064 and L.h(L.canon(sorted(seen)))==old['known_coordinate_set_sha256'],'three stop identities and coordinate extension')
    n=reg['additional_study'];L.need(n['study']==STUDY and reg['stopped_reservations']==STOPS,'new study/stop identity')
    s=feedback_audit(repo,newroot,n,seen);rows.append(s)
    totals={'studies':len(rows),'assigned':sum(x['assigned'] for x in rows),'motor_ticks':sum(x['motor_ticks'] for x in rows),'paired_seed_count':sum(x.get('paired_seeds',0) for x in rows),'numeric_study_coordinates':len(seen)-sum(x['consumed_coordinates'] for x in (a,b,c)),'original_files':sum(x['custody']['files'] for x in rows),'original_bytes':sum(x['custody']['bytes'] for x in rows),'decoded_perceptual_gap_two_stationary_stronger_signal_bytes':s['decoded_original_bytes']}
    L.need(totals==reg['expected_totals'] and len(seen)==reg['known_consumed_coords'],'aggregate totals '+str(totals));L.need(not FORBIDDEN&set(sys.modules),'native execution module imported');L.need(L.read(Path(prior_roots))==rb,'prior root map changed')
    return {'schema':'i3-internal-thirty-three-cohort-three-stops-ledger/v1','registry_sha256':L.h(rr),'thirty_two_report_sha256':reg['thirty_two_report_sha256'],'status':'THIRTY_THREE_DISTINCT_INTERNAL_DEV_COLD_EVIDENCE_VERIFIED','totals':totals,**{k:old[k] for k in CATEGORIES},'personal_perceptual_gap_two_stationary_stronger_signal_studies':[s],'stopped_reservations':[a,b,c],'known_consumed_coordinates':len(seen),'known_coordinate_set_sha256':L.h(L.canon(sorted(seen))),'combined_gate':'NONE','scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED','scope':'Technical evidence counts only; three separate technical stops with zero lives; no pooled effect, external independence, mediation or scientific admission.'}
if __name__=='__main__':
    repo,registry,prior_roots,stop1,stop2,stop3,newroot,out=sys.argv[1:];p=Path(out);L.need(p.is_absolute() and p.parent.resolve()==p.parent and not p.exists(),'fresh output required')
    report=L.canon(audit(repo,registry,prior_roots,stop1,stop2,stop3,newroot))
    with p.open('xb') as f:f.write(report);f.flush();os.fsync(f.fileno())
    print(L.h(report),len(report))
