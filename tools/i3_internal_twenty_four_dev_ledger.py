"""Twenty-four restored distinct internal DEV corpora, two separate consumed technical stops. No native execution, pooled effect or scientific verdict."""
import gzip,os,sys,importlib
from pathlib import Path
from tools import i3_internal_dev_ledger as L
from tools import i3_internal_thirteen_dev_ledger as T
from tools import i3_internal_fourteen_dev_ledger as F
from tools import i3_internal_fifteen_dev_ledger as Q
from tools import i3_internal_sixteen_dev_ledger as S
from tools import i3_internal_seventeen_dev_ledger as N
from tools import i3_internal_eighteen_dev_ledger as E
from tools import i3_internal_nineteen_dev_ledger as M
from tools import i3_internal_twenty_dev_ledger as Z
from tools import i3_internal_twenty_one_dev_ledger as U
from tools import i3_internal_twenty_two_dev_ledger as V2
from tools import i3_internal_twenty_three_dev_ledger as V3
from tools.i3_origin_arrival_v2_dev.stopped_prior import STOPS,verify_arrival,local_arrival,summary
REGISTRY_SHA='e1844de38cf50f9eb36cf3da6850c53bc08c950e1bc5dfb0286a473f87de9a54'
TWENTY_THREE='docs/research/studies/i3-internal-twenty-three-cohort-ledger-20261231'
HERE='docs/research/studies/i3-internal-twenty-four-cohort-ledger-20261231'
STUDY='personal-marginal-recent-four'
CATEGORIES=V3.CATEGORIES+('marginal_early_regime_switch_studies',)
def inventory(root,spec,plan):
    root=Path(root)
    L.need(root.is_absolute() and root.resolve()==root and root.is_dir(),'unsafe marginal evidence root')
    raw=L.read(root/'CUSTODY_INVENTORY.json')
    L.need(L.h(raw)==spec['inventory_sha256'],'marginal inventory digest differs')
    inv=L.strict(raw)
    L.need(inv['schema']=='i3-origin-marginal-recent-four-originals-inventory/v1'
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




def recent_four_audit(repo,root,spec,seen):
    T.source_pins(repo,spec['source_pins'])
    for name,pin in spec['engine_observer_source_pins'].items():
        module=importlib.import_module(name.removeprefix('src/').removesuffix('.py').replace('/','.'))
        L.need(Path(module.__file__).resolve()==repo/name and L.h(L.read(repo/name))==pin,'cold observer module source differs')
    from tools.i3_origin_marginal_recent_four_dev import contract as C,verify as V,readout as R
    L.need(L.h(L.read(repo/C.STUDY/'READOUT_METHOD.md'))==spec['readout_method_sha256'],'prospective readout method differs')
    root=Path(root);L.need(root.is_absolute() and root.resolve()==root and root.is_dir(),'unsafe marginal root')
    pb,cb=L.read(root/'PLAN.json'),L.read(root/'COLD_REPORT.json');L.need(L.h(pb)==spec['plan_sha256'] and L.h(cb)==spec['cold_sha256'],'marginal plan/cold pin')
    plan,cold=L.strict(pb),L.strict(cb);coords=C.check_plan(plan);binding=spec['external_binding']
    L.need(plan['schema']==spec['schema'] and len(coords)==spec['numeric_coordinates'] and not seen&coords and plan['prior_stopped_reservations']==STOPS and plan['custody']['claim_ref']==spec['claim_ref'] and plan['custody']['originals_ref']==spec['originals_ref'],'marginal coordinate/context')
    L.need(binding['marker_commit']==spec['consumed_commit'] and binding['plan_sha256']==spec['plan_sha256'] and cold['external_binding']==binding,'independent external binding')
    L.need(cold['assigned']==cold['sealed']==spec['assigned'] and cold['complete_pairs']==spec['paired_seeds'] and cold['motor_ticks']==spec['motor_ticks'] and cold['status']==spec['expected_status'] and cold['partial_originals']==[] and cold['scientific_verdict']=='NOT_ISSUED' and cold['external_independence']=='NOT_ESTABLISHED','marginal disposition')
    L.need(len(cold['strata'])==32 and cold['schedule_label_coverage_complete'] is spec['expected_coverage'] and all(p['status']=='DEV_MATCHED_MARGINAL_OBSERVER_PARITY_WITNESSED' and 'custody' not in p for p in cold['pairs']),'marginal parity or coverage differs')
    custody=inventory(root,spec,plan)
    cv=spec['cross_version_cold'];L.need(cv=={'py311_sha256':spec['cold_sha256'],'py312_sha256':spec['cold_sha256'],'exact':True} and sys.version_info[:2] in ((3,11),(3,12)),'cross-version cold contract')
    rebuilt=L.canon(V.verify(root,binding));L.need(rebuilt==cb and inventory(root,spec,plan)==custody,'exact independent cold readback differs')
    rd=L.read(repo/HERE/'MARGINAL_RECENT_FOUR_PAIRED_READOUT.json');L.need(L.h(rd)==spec['readout_sha256'] and R.canon(R.reduce(rebuilt,spec['cold_sha256']))==rd,'fixed planned-arrival readout differs');result=L.strict(rd)
    L.need(result['counts']==spec['expected_counts'] and result['overall_descriptive']==spec['expected_overall'] and result['regime_blocks']==spec['expected_regime_blocks'] and len(result['regime_blocks'])==8 and result['regime_block_phases']==spec['expected_regime_block_phases'] and len(result['regime_block_phases'])==32 and result['technical_parity_complete'] and result['schedule_label_coverage_complete'] is spec['expected_coverage'] and result['paid_stamp_and_measured_query_work']==spec['expected_work'] and result['work_scope']==spec['expected_work_scope'] and result['scientific_verdict']=='NOT_ISSUED','marginal fixed denominators or reductions differ')
    from tools.i3_origin_marginal_recent_four_dev import renewal as W
    renewal_raw=L.read(repo/HERE/'PAID_RENEWAL_READOUT.json');L.need(L.h(renewal_raw)==spec['renewal_sha256'],'renewal digest differs')
    renewal=W.audit(root,spec['plan_sha256'],spec['cold_sha256'],spec['inventory_sha256']);L.need(L.canon(renewal)==renewal_raw and renewal['switch_issue_and_target_post']==spec['expected_renewal_switch_post'] and renewal['scientific_verdict']=='NOT_ISSUED','exact paid retained-stamp readback differs')
    from tools.i3_origin_marginal_recent_four_dev import recent_four as RF
    recent_raw=L.read(repo/HERE/'RECENT_FOUR_READOUT.json');L.need(L.h(recent_raw)==spec['recent_four_sha256'],'recent-four digest differs')
    recent=RF.audit(root,spec['plan_sha256'],spec['cold_sha256'],spec['inventory_sha256'])
    L.need(L.canon(recent)==recent_raw and recent['switch_issue_and_target_post']==spec['expected_recent_four_switch_post'] and recent['block_regime']==spec['expected_recent_four_block_regime'] and recent['scientific_verdict']=='NOT_ISSUED' and recent['native_complete_pairs']==spec['paired_seeds'],'exact fixed recent-four readback differs')
    decoded=sum(len(gzip.decompress(L.read(root/f'unit-{i:02}'/'ORIGINAL.json.gz'))) for i in range(spec['assigned']));L.need(decoded==spec['decoded_original_bytes'],'decoded byte count')
    T.source_pins(repo,spec['source_pins']);seen.update(coords)
    return {'study':spec['study'],'schema':spec['schema'],'assigned':spec['assigned'],'sealed':cold['sealed'],'motor_ticks':cold['motor_ticks'],'paired_seeds':cold['complete_pairs'],'numeric_coordinates':len(coords),'dev_status':cold['status'],'counts':result['counts'],'overall_descriptive':result['overall_descriptive'],'strata':result['strata'],'regime_blocks':result['regime_blocks'],'regime_block_phases':result['regime_block_phases'],'paid_stamp_and_measured_query_work':result['paid_stamp_and_measured_query_work'],'schedule_label_coverage_complete':result['schedule_label_coverage_complete'],'readout_sha256':spec['readout_sha256'],'renewal_sha256':spec['renewal_sha256'],'renewal_switch_post':renewal['switch_issue_and_target_post'],'recent_four_sha256':spec['recent_four_sha256'],'recent_four_switch_post':recent['switch_issue_and_target_post'],'recent_four_block_regime':recent['block_regime'],'plan_sha256':spec['plan_sha256'],'cold_sha256':spec['cold_sha256'],'original_commit':spec['original_commit'],'consumed_commit':spec['consumed_commit'],'originals_ref':spec['originals_ref'],'claim_ref':spec['claim_ref'],'custody':custody,'decoded_original_bytes':decoded,'cross_version_cold':cv,'reduction':'EXACT_NATIVE_MARGINAL_RECENT_FOUR_OBSERVER_PARITY_AND_RECORDED_LABEL_COVERAGE_NOT_POLICY_GAIN'}

def audit(repo,registry,old_roots,additional_roots,selection_root,truth_root,stopped_root,load_root,stock_root,arrival_stop_root,arrival_root,temporal_root,marginal_root,prevalence_root,regime_switch_root,early_regime_switch_root,recent_four_root):
    repo=Path(repo);L.need(repo.is_absolute() and repo.resolve()==repo,'invalid repo')
    rr=L.read(Path(registry));L.need(L.h(rr)==REGISTRY_SHA,'unknown twenty-four-study registry');reg=L.strict(rr)
    L.need(Path(V3.__file__).resolve()==repo/'tools/i3_internal_twenty_three_dev_ledger.py' and L.h(L.read(repo/'tools/i3_internal_twenty_three_dev_ledger.py'))==reg['twenty_three_verifier_sha256'],'frozen twenty-three verifier differs')
    old_reg=repo/TWENTY_THREE/'REGISTRY.json';old_report=repo/TWENTY_THREE/'COHORT_LEDGER.json'
    L.need(L.h(L.read(old_reg))==reg['twenty_three_registry_sha256'] and L.h(L.read(old_report))==reg['twenty_three_report_sha256'],'frozen twenty-three report differs')
    om,am=L.read(Path(old_roots)),L.read(Path(additional_roots));mapping=L.strict(om)|L.strict(am)|{F.STUDY:str(selection_root),Q.STUDY:str(truth_root),S.STUDY:str(load_root),N.STUDY:str(stock_root),E.STUDY:str(arrival_root),M.STUDY:str(temporal_root),Z.STUDY:str(marginal_root),U.STUDY:str(prevalence_root),V2.STUDY:str(regime_switch_root),V3.STUDY:str(early_regime_switch_root)}
    L.need(len(mapping)==23 and len(set(mapping.values())|{str(recent_four_root),str(stopped_root),str(arrival_stop_root)})==26,'distinct original and stop roots')
    L.need(not {'i3.runtime.life','i3.modules.world'}&set(sys.modules),'native execution module loaded')
    old=V3.audit(repo,old_reg,old_roots,additional_roots,selection_root,truth_root,stopped_root,load_root,stock_root,arrival_stop_root,arrival_root,temporal_root,marginal_root,prevalence_root,regime_switch_root,early_regime_switch_root)
    L.need(L.canon(old)==L.read(old_report) and L.read(Path(old_roots))==om and L.read(Path(additional_roots))==am,'old corpus cold readback differs')
    seen=set();rows=[v for k in CATEGORIES for v in old[k]]
    for row in rows:
        pb=L.read(Path(mapping[row['study']])/'PLAN.json');L.need(L.h(pb)==row['plan_sha256'],'old plan changed');p=L.strict(pb);keys=('index','world_seed','genome_seed','life_seed') if row['study'] in (T.PRIVATE,F.STUDY,Q.STUDY,S.STUDY,N.STUDY,E.STUDY,M.STUDY,Z.STUDY,U.STUDY,V2.STUDY,V3.STUDY) else ('index','seed');coords={u[k] for u in p['units'] for k in keys};L.need(len(coords)==row['numeric_coordinates'] and not seen&coords,'old coordinate conflict');seen|=coords
    L.need(len(seen)==2544 and reg['stopped_reservations']==STOPS and old['stopped_reservations']==[summary(x) for x in STOPS],'old coordinate and stop context')
    from tools.i3_hydration_load_v2_dev.stopped_prior import verify as first_stop,local_read
    stop1,_=first_stop(local_read(stopped_root),seen);stop2,_=verify_arrival(local_arrival(arrival_stop_root),seen);L.need(len(seen)==2864,'two stop coordinate count')
    n=reg['additional_study'];L.need(n['study']==STUDY,'additional study identity');s=recent_four_audit(repo,recent_four_root,n,seen)
    L.need(not {'i3.runtime.life','i3.modules.world'}&set(sys.modules),'native execution module imported');rows.append(s)
    totals={'studies':len(rows),'assigned':sum(x['assigned'] for x in rows),'motor_ticks':sum(x['motor_ticks'] for x in rows),'paired_seed_count':sum(x.get('paired_seeds',0) for x in rows),'numeric_study_coordinates':len(seen)-stop1['consumed_coordinates']-stop2['consumed_coordinates'],'original_files':sum(x['custody']['files'] for x in rows),'original_bytes':sum(x['custody']['bytes'] for x in rows),'decoded_marginal_recent_four_bytes':s['decoded_original_bytes']}
    L.need(totals==reg['expected_totals'] and len(seen)==reg['known_consumed_coords'],'twenty-four totals differ')
    return {'schema':'i3-internal-twenty-four-cohort-ledger/v1','registry_sha256':L.h(rr),'twenty_three_report_sha256':reg['twenty_three_report_sha256'],'status':'TWENTY_FOUR_DISTINCT_INTERNAL_DEV_COLD_EVIDENCE_VERIFIED','totals':totals,**{k:old[k] for k in CATEGORIES},'marginal_recent_four_studies':[s],'stopped_reservations':[stop1,stop2],'known_consumed_coordinates':len(seen),'combined_gate':'NONE','scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED','scope':'Technical evidence counts only; two separate technical stops with zero lives; no pooled effect, external independence, mediation or scientific admission.'}
if __name__=='__main__':
    repo,registry,old_roots,additional_roots,selection_root,truth_root,stopped_root,load_root,stock_root,arrival_stop_root,arrival_root,temporal_root,marginal_root,prevalence_root,regime_switch_root,early_regime_switch_root,recent_four_root,out=sys.argv[1:];p=Path(out);L.need(p.is_absolute() and p.parent.resolve()==p.parent and not p.exists(),'fresh output required');report=L.canon(audit(repo,registry,old_roots,additional_roots,selection_root,truth_root,stopped_root,load_root,stock_root,arrival_stop_root,arrival_root,temporal_root,marginal_root,prevalence_root,regime_switch_root,early_regime_switch_root,recent_four_root))
    with p.open('xb') as f:f.write(report);f.flush();os.fsync(f.fileno())
    print(L.h(report),len(report))
