"""Twenty-eight complete DEV corpora plus three zero-life stops. Cold-only evidence, no scientific verdict."""
import gzip,os,sys,importlib
from pathlib import Path
from tools import i3_internal_dev_ledger as L
from tools import i3_internal_thirteen_dev_ledger as T
from tools import i3_internal_twenty_seven_dev_ledger as V7
from tools.i3_origin_marginal_fresh_switch_agreement_dev.stops import STOPS,verify_third,local_third
from tools.i3_origin_marginal_fresh_switch_agreement_dev.prior import PRIOR
from tools.i3_origin_marginal_fresh_switch_agreement_dev.parallel_cold import qualify
from tools.i3_origin_marginal_fresh_switch_agreement_dev.parallel_chain import audit as verify_intermediate
from tools.i3_hydration_load_v2_dev.stopped_prior import verify as first_stop,local_read
from tools.i3_origin_arrival_v2_dev.stopped_prior import verify_arrival,local_arrival
REGISTRY_SHA='78f850bf0832d2b75aa564375341fd44878c09f23e7615a77e0d1270f44bba6d'
HERE='docs/research/studies/i3-internal-twenty-eight-cohort-three-stops-ledger-20261231'
PREV=V7.HERE
THIRD='docs/research/studies/i3-internal-twenty-seven-cohort-three-stops-ledger-20261231'
STUDY='personal-marginal-fresh-switch-agreement'
CATEGORIES=V7.CATEGORIES+('marginal_early_lag_agreement_studies',)
FORBIDDEN={'i3.runtime.life','i3.modules.world'}
def inventory(root,spec,plan):
    root=Path(root)
    L.need(root.is_absolute() and root.resolve()==root and root.is_dir(),'unsafe marginal evidence root')
    raw=L.read(root/'CUSTODY_INVENTORY.json')
    L.need(L.h(raw)==spec['inventory_sha256'],'marginal inventory digest differs')
    inv=L.strict(raw)
    L.need(inv['schema']=='i3-origin-marginal-fresh-switch-agreement-originals-inventory/v1'
           and inv['classification']=='INTERNAL_DEV_ORIGINALS_NO_EXTERNAL_ATTESTATION'
           and inv['scientific_verdict']=='NOT_ISSUED','marginal inventory scope differs')
    expected=set(L.ROOT_MEMBERS);dirs=set()
    for i,unit in enumerate(plan['units']):
        base=f'unit-{i:02}';key=L.h(L.canon([spec['plan_sha256'],unit['index']])[:-1])
        dirs|={base,base+'/'+key}
        expected|={base+'/'+n for n in L.UNIT_MEMBERS}
        expected|={base+'/'+key+'/'+n for n in ('CLAIM.json','ENTERED.json')}
        if i%2:expected.add(base+'/PAIR.json')
    names=[row['path'] for row in inv['files']]
    L.need(len(names)==len(set(names)) and set(names)==expected,'marginal inventory roster differs')
    actual_files,actual_dirs=set(),set()
    for p in root.rglob('*'):
        L.need(not p.is_symlink() and p.resolve()==p,'unsafe marginal original path')
        rel=p.relative_to(root).as_posix()
        if p.is_file():actual_files.add(rel)
        elif p.is_dir():actual_dirs.add(rel)
        else:raise PermissionError('nonregular marginal original')
    L.need(actual_files==expected|{'CUSTODY_INVENTORY.json'} and actual_dirs==dirs,'marginal original roster differs')
    total=0
    for row in inv['files']:
        L.need(set(row)=={'path','bytes','sha256','git_blob_sha1'} and type(row['bytes']) is int and row['bytes']>0,'marginal inventory member shape')
        b=L.read(root/row['path'])
        L.need(len(b)==row['bytes'] and L.h(b)==row['sha256'] and L.blob(b)==row['git_blob_sha1'],'marginal original bytes differ')
        total+=len(b)
    L.need(total==inv['total_bytes'] and total+len(raw)==spec['total_bytes'] and len(actual_files)==spec['files'],'marginal custody totals differ')
    return {'files':len(actual_files),'bytes':total+len(raw),'inventory_sha256':L.h(raw)}




def fresh_switch_agreement_audit(repo,root,spec,seen):
    for rel,pin in spec['transport_source_pins'].items():L.need(L.h(L.read(repo/rel))==pin,'transport source digest differs (not imported)')
    T.source_pins(repo,spec['source_pins'])
    for name,pin in spec['engine_observer_source_pins'].items():
        module=importlib.import_module(name.removeprefix('src/').removesuffix('.py').replace('/','.'))
        L.need(Path(module.__file__).resolve()==repo/name and L.h(L.read(repo/name))==pin,'cold observer module source differs')
    from tools.i3_origin_marginal_fresh_switch_agreement_dev import contract as C,verify as V,readout as R
    L.need(L.h(L.read(repo/C.STUDY/'READOUT_METHOD.md'))==spec['readout_method_sha256'],'prospective readout method differs')
    root=Path(root);L.need(root.is_absolute() and root.resolve()==root and root.is_dir(),'unsafe marginal root')
    pb,cb=L.read(root/'PLAN.json'),L.read(root/'COLD_REPORT.json');L.need(L.h(pb)==spec['plan_sha256'] and L.h(cb)==spec['cold_sha256'],'marginal plan/cold pin')
    plan,cold=L.strict(pb),L.strict(cb);coords=C.check_plan(plan);binding=spec['external_binding']
    L.need(plan['schema']==spec['schema'] and len(coords)==spec['numeric_coordinates'] and not seen&coords and plan['prior_stopped_reservations']==STOPS and plan['custody']['claim_ref']==spec['claim_ref'] and plan['custody']['originals_ref']==spec['originals_ref'],'marginal coordinate/context')
    L.need(binding['marker_commit']==spec['consumed_commit'] and binding['plan_sha256']==spec['plan_sha256'] and cold['external_binding']==binding,'independent external binding')
    L.need(cold['assigned']==cold['sealed']==spec['assigned'] and cold['complete_pairs']==spec['paired_seeds'] and cold['motor_ticks']==spec['motor_ticks'] and cold['status']==spec['expected_status'] and cold['partial_originals']==[] and cold['scientific_verdict']=='NOT_ISSUED' and cold['external_independence']=='NOT_ESTABLISHED','marginal disposition')
    L.need(len(cold['strata'])==16 and cold['schedule_label_coverage_complete'] is spec['expected_coverage'] and all(p['status']=='DEV_MATCHED_MARGINAL_OBSERVER_PARITY_WITNESSED' and 'custody' not in p for p in cold['pairs']),'marginal parity or coverage differs')
    custody=inventory(root,spec,plan)
    cv=spec['cross_version_cold'];L.need(cv=={'py311_sha256':spec['cold_sha256'],'py312_sha256':spec['cold_sha256'],'exact':True} and sys.version_info[:2] in ((3,11),(3,12)),'cross-version cold contract')
    rebuilt=L.canon(V.verify(root,binding));L.need(rebuilt==cb and inventory(root,spec,plan)==custody,'exact independent cold readback differs')
    rd=L.read(repo/HERE/'MARGINAL_FRESH_SWITCH_AGREEMENT_PAIRED_READOUT.json');L.need(L.h(rd)==spec['readout_sha256'] and R.canon(R.reduce(rebuilt,spec['cold_sha256']))==rd,'fixed planned-arrival readout differs');result=L.strict(rd)
    L.need(result['counts']==spec['expected_counts'] and result['overall_descriptive']==spec['expected_overall'] and result['regime_blocks']==spec['expected_regime_blocks'] and len(result['regime_blocks'])==4 and result['regime_block_phases']==spec['expected_regime_block_phases'] and len(result['regime_block_phases'])==12 and result['technical_parity_complete'] and result['schedule_label_coverage_complete'] is spec['expected_coverage'] and result['paid_stamp_and_measured_query_work']==spec['expected_work'] and result['work_scope']==spec['expected_work_scope'] and result['scientific_verdict']=='NOT_ISSUED','marginal fixed denominators or reductions differ')
    from tools.i3_origin_marginal_fresh_switch_agreement_dev import lag_agreement as D
    lag_raw=L.read(repo/HERE/'FRESH_SWITCH_AGREEMENT_READOUT.json');L.need(L.h(lag_raw)==spec['fresh_switch_agreement_sha256'],'agreement digest differs')
    lag=L.strict(L.canon(D.audit(root,spec['plan_sha256'],spec['cold_sha256'],spec['inventory_sha256'])))
    L.need(L.canon(lag)==lag_raw and lag['cells']==spec['expected_fresh_switch_agreement_cells'] and lag['overall_primary_descriptive_not_gate']==spec['expected_fresh_switch_agreement_overall_primary'] and lag['all_within_segment_gap3_secondary']==spec['expected_fresh_switch_agreement_all_within'] and lag['switch_cells_coverage_complete'] is spec['expected_switch_cells_coverage_complete'] and lag['scientific_verdict']=='NOT_ISSUED' and lag['native_complete_pairs']==spec['paired_seeds'],'exact early bounded agreement readback differs')
    decoded=sum(len(gzip.decompress(L.read(root/f'unit-{i:02}'/'ORIGINAL.json.gz'))) for i in range(spec['assigned']));L.need(decoded==spec['decoded_original_bytes'],'decoded byte count')
    T.source_pins(repo,spec['source_pins']);seen.update(coords)
    return {'study':spec['study'],'schema':spec['schema'],'assigned':spec['assigned'],'sealed':cold['sealed'],'motor_ticks':cold['motor_ticks'],'paired_seeds':cold['complete_pairs'],'numeric_coordinates':len(coords),'dev_status':cold['status'],'counts':result['counts'],'overall_descriptive':result['overall_descriptive'],'strata':result['strata'],'regime_blocks':result['regime_blocks'],'regime_block_phases':result['regime_block_phases'],'paid_stamp_and_measured_query_work':result['paid_stamp_and_measured_query_work'],'schedule_label_coverage_complete':result['schedule_label_coverage_complete'],'readout_sha256':spec['readout_sha256'],'fresh_switch_agreement_sha256':spec['fresh_switch_agreement_sha256'],'fresh_switch_agreement_cells':lag['cells'],'fresh_switch_agreement_overall_primary':lag['overall_primary_descriptive_not_gate'],'fresh_switch_agreement_all_within':lag['all_within_segment_gap3_secondary'],'switch_cells_coverage_complete':lag['switch_cells_coverage_complete'],'plan_sha256':spec['plan_sha256'],'cold_sha256':spec['cold_sha256'],'original_commit':spec['original_commit'],'consumed_commit':spec['consumed_commit'],'originals_ref':spec['originals_ref'],'claim_ref':spec['claim_ref'],'custody':custody,'decoded_original_bytes':decoded,'cross_version_cold':cv,'reduction':'EXACT_NATIVE_MARGINAL_FRESH_SWITCH_AGREEMENT_OBSERVER_PARITY_AND_RECORDED_LABEL_COVERAGE_NOT_POLICY_GAIN'}

def audit(repo,registry,prior_roots,stop1,stop2,stop3,newroot):
    repo=Path(repo);L.need(repo.is_absolute() and repo.resolve()==repo,'invalid repo')
    rr=L.read(Path(registry));L.need(L.h(rr)==REGISTRY_SHA,'unknown twenty-eight-study registry');reg=L.strict(rr)
    L.need(Path(V7.__file__).resolve()==repo/'tools/i3_internal_twenty_seven_dev_ledger.py' and L.h(L.read(Path(V7.__file__)))==reg['twenty_seven_verifier_sha256'],'prior verifier differs')
    L.need(L.h(L.read(repo/PREV/'REGISTRY.json'))==reg['twenty_seven_registry_sha256'] and L.h(L.read(repo/PREV/'COHORT_LEDGER.json'))==reg['twenty_seven_report_sha256'],'prior report differs')
    L.need(L.h(L.read(repo/THIRD/'COORDINATE_EXTENSION.json'))==reg['third_extension_sha256'] and L.h(L.read(repo/THIRD/'STOP_REGISTRY.json'))==reg['third_registry_sha256'],'third stop pin')
    rb=L.read(Path(prior_roots));mapping=L.strict(rb)
    L.need(len(mapping)==27 and len({*mapping.values(),str(stop1),str(stop2),str(stop3),str(newroot)})==31,'distinct roots')
    L.need(not FORBIDDEN&set(sys.modules),'native execution module loaded')
    cold_raw,_=qualify(repo,mapping,str(stop1),str(stop2),3)
    chain=verify_intermediate(repo,mapping,cold_raw)
    L.need(cold_raw==L.read(repo/PREV/'COHORT_LEDGER.json') and len(chain['intermediate_and_final_checks'])==18 and chain['full_report_sha256']==L.h(cold_raw),'prior cold chain differs')
    old=L.strict(cold_raw)
    rows=[v for k in CATEGORIES for v in old[k]];prior={x['study']:x for x in PRIOR}
    L.need(len(rows)==27 and set(mapping)==set(prior)=={x['study'] for x in rows},'prior roster')
    seen=set()
    for row in rows:
        name=row['study'];b=L.read(Path(mapping[name])/'PLAN.json');L.need(L.h(b)==row['plan_sha256']==prior[name]['plan_sha256'],'prior plan pin')
        p=L.strict(b);coords={u[k] for u in p['units'] for k in prior[name]['coordinate_fields']}
        L.need(len(coords)==row['numeric_coordinates'] and not seen&coords,'prior coordinate overlap');seen.update(coords)
    L.need(len(seen)==3824,'prior completed coordinates')
    a,_=first_stop(local_read(stop1),seen);b,_=verify_arrival(local_arrival(stop2),seen)
    L.need([a,b]==old['stopped_reservations'] and len(seen)==4144,'two stop identities')
    c,_=verify_third(local_third(stop3),seen)
    ext=L.strict(L.read(repo/THIRD/'COORDINATE_EXTENSION.json'))
    L.need(c==ext['third_stop'] and len(seen)==4464 and L.h(L.canon(sorted(seen)))==ext['known_coordinate_set_sha256'],'third stop coordinate extension differs')
    n=reg['additional_study'];L.need(n['study']==STUDY and reg['stopped_reservations']==STOPS,'new study/stop identity')
    s=fresh_switch_agreement_audit(repo,newroot,n,seen);rows.append(s)
    totals={'studies':len(rows),'assigned':sum(x['assigned'] for x in rows),'motor_ticks':sum(x['motor_ticks'] for x in rows),'paired_seed_count':sum(x.get('paired_seeds',0) for x in rows),'numeric_study_coordinates':len(seen)-sum(x['consumed_coordinates'] for x in (a,b,c)),'original_files':sum(x['custody']['files'] for x in rows),'original_bytes':sum(x['custody']['bytes'] for x in rows),'decoded_marginal_fresh_switch_agreement_bytes':s['decoded_original_bytes']}
    L.need(totals==reg['expected_totals'],'aggregate totals '+str(totals));L.need(len(seen)==reg['known_consumed_coords'],'known coordinate count');L.need(not FORBIDDEN&set(sys.modules),'native execution module imported');L.need(L.read(Path(prior_roots))==rb,'prior root map changed')
    return {'schema':'i3-internal-twenty-eight-cohort-three-stops-ledger/v1','registry_sha256':L.h(rr),'twenty_seven_report_sha256':reg['twenty_seven_report_sha256'],'third_extension_sha256':reg['third_extension_sha256'],'status':'TWENTY_EIGHT_DISTINCT_INTERNAL_DEV_COLD_EVIDENCE_VERIFIED','totals':totals,**{k:old[k] for k in CATEGORIES},'marginal_fresh_switch_agreement_studies':[s],'stopped_reservations':[a,b,c],'known_consumed_coordinates':len(seen),'known_coordinate_set_sha256':L.h(L.canon(sorted(seen))),'combined_gate':'NONE','scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED','scope':'Technical evidence counts only; three separate technical stops with zero lives; no pooled effect, external independence, mediation or scientific admission.'}
if __name__=='__main__':
    repo,registry,prior_roots,stop1,stop2,stop3,newroot,out=sys.argv[1:];p=Path(out);L.need(p.is_absolute() and p.parent.resolve()==p.parent and not p.exists(),'fresh output required')
    report=L.canon(audit(repo,registry,prior_roots,stop1,stop2,stop3,newroot))
    with p.open('xb') as f:f.write(report);f.flush();os.fsync(f.fileno())
    print(L.h(report),len(report))
