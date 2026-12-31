"""Fixed sixteen restored DEV corpora and separate stopped reservation.
No native execution, no full World replay, no pooled effect or verdict.
"""
import collections,gzip,os,sys
from pathlib import Path
from tools import i3_internal_dev_ledger as L
from tools import i3_internal_thirteen_dev_ledger as T
from tools import i3_internal_fourteen_dev_ledger as F
from tools import i3_internal_fifteen_dev_ledger as Q
from tools.i3_hydration_load_v2_dev.stopped_prior import STOP,verify as verify_stopped,local_read

REGISTRY_SHA='8002c7524f3b849e4623432f5be181f6007add96d02ce054729e0fef7618dbac'
FIFTEEN='docs/research/studies/i3-internal-fifteen-cohort-ledger-20261231'
STUDY='hydration-load-appraisal-v2'

def inventory(root,spec,plan):
    root=Path(root)
    L.need(root.is_absolute() and root.resolve()==root and root.is_dir(),'unsafe load evidence root')
    raw=L.read(root/'CUSTODY_INVENTORY.json')
    L.need(L.h(raw)==spec['inventory_sha256'],'load inventory digest differs')
    inv=L.strict(raw)
    L.need(inv['schema']=='i3-hydration-load-v2-originals-inventory/v1'
           and inv['classification']=='INTERNAL_DEV_ORIGINALS_NO_EXTERNAL_ATTESTATION'
           and inv['scientific_verdict']=='NOT_ISSUED','load inventory scope differs')
    expected=set(L.ROOT_MEMBERS);dirs=set()
    for i,unit in enumerate(plan['units']):
        base=f'unit-{i:02}';key=L.h(L.canon([spec['plan_sha256'],unit['index']])[:-1])
        dirs|={base,base+'/'+key}
        expected|={base+'/'+n for n in L.UNIT_MEMBERS}
        expected|={base+'/'+key+'/'+n for n in ('CLAIM.json','ENTERED.json')}
        if i%2:expected.add(base+'/PAIR.json')
    names=[row['path'] for row in inv['files']]
    L.need(len(names)==len(set(names)) and set(names)==expected,'load inventory roster differs')
    actual_files,actual_dirs=set(),set()
    for p in root.rglob('*'):
        L.need(not p.is_symlink() and p.resolve()==p,'unsafe load original path')
        rel=p.relative_to(root).as_posix()
        if p.is_file():actual_files.add(rel)
        elif p.is_dir():actual_dirs.add(rel)
        else:raise PermissionError('nonregular load original')
    L.need(actual_files==expected|{'CUSTODY_INVENTORY.json'} and actual_dirs==dirs,'load original roster differs')
    total=0
    for row in inv['files']:
        L.need(set(row)=={'path','bytes','sha256','git_blob_sha1'} and type(row['bytes']) is int and row['bytes']>0,'load inventory member shape')
        b=L.read(root/row['path'])
        L.need(len(b)==row['bytes'] and L.h(b)==row['sha256'] and L.blob(b)==row['git_blob_sha1'],'load original bytes differ')
        total+=len(b)
    L.need(total==inv['total_bytes'] and total+len(raw)==spec['total_bytes'] and len(actual_files)==spec['files'],'load custody totals differ')
    return {'files':len(actual_files),'bytes':total+len(raw),'inventory_sha256':L.h(raw)}




def load_audit(repo,root,spec,seen):
    T.source_pins(repo,spec['source_pins'])
    from tools.i3_hydration_load_v2_dev import contract as C,verify as V
    from i3.runtime import personal_transition_truth_observer as W
    p=repo/'src/i3/runtime/personal_transition_truth_observer.py'
    L.need(Path(W.__file__).resolve()==p and L.h(L.read(p))==spec['truth_observer_pin'],'observer source differs')
    root=Path(root);L.need(root.is_absolute() and root.resolve()==root and root.is_dir(),'unsafe root')
    pb,cb=L.read(root/'PLAN.json'),L.read(root/'COLD_REPORT.json');L.need(L.h(pb)==spec['plan_sha256'] and L.h(cb)==spec['cold_sha256'],'load plan/cold pin')
    plan,cold=L.strict(pb),L.strict(cb);coords=C.check_plan(plan);binding=spec['external_binding']
    L.need(plan['schema']==spec['schema'] and len(coords)==spec['numeric_coordinates'] and not seen&coords and plan['prior_stopped_reservations']==[STOP] and plan['custody']['claim_ref']==spec['claim_ref'] and plan['custody']['originals_ref']==spec['originals_ref'],'load coordinates/context')
    L.need(binding['marker_commit']==spec['consumed_commit'] and binding['plan_sha256']==spec['plan_sha256'] and cold['external_binding']==binding,'independent external binding')
    L.need(cold['assigned']==cold['sealed']==spec['assigned'] and cold['complete_pairs']==spec['paired_seeds'] and cold['motor_ticks']==spec['motor_ticks'] and cold['status']==spec['expected_status'] and cold['partial_originals']==[] and cold['scientific_verdict']=='NOT_ISSUED' and cold['external_independence']=='NOT_ESTABLISHED','load disposition')
    counts={a:collections.Counter() for a in ('normal_load','double_load')};terminals={a:collections.Counter() for a in counts}
    for pair in cold['pairs']:
        L.need(pair['status']=='DEV_MATCHED_LOAD_INPUTS_AND_WATER_PATHS_WITNESSED' and 'custody' not in pair,'pair disposition')
        for a in counts:counts[a].update(pair[a]['counts']);terminals[a][pair[a]['terminal']]+=1
    L.need({a:dict(v) for a,v in counts.items()}==spec['expected_counts'] and all(dict(v)=={'censored':32} for v in terminals.values()),'actual load denominators/terminals')
    L.need(len(cold['strata'])==8 and all(s['assigned_pairs']==s['complete_pairs']==4 and all(s['arms'][a]['positive_urgency_offers']>0 for a in counts) for s in cold['strata']),'coverage gate differs')
    custody=inventory(root,spec,plan)
    L.need(L.canon(V.verify(root,binding))==cb and inventory(root,spec,plan)==custody,'load fresh cold differs')
    T.source_pins(repo,spec['source_pins']);L.need(L.h(L.read(p))==spec['truth_observer_pin'],'observer altered')
    decoded=sum(len(gzip.decompress(L.read(root/f'unit-{i:02}'/'ORIGINAL.json.gz'))) for i in range(spec['assigned']))
    L.need(decoded==spec['decoded_original_bytes'],'decoded byte count')
    seen.update(coords)
    return {'study':spec['study'],'schema':spec['schema'],'assigned':spec['assigned'],'sealed':cold['sealed'],'motor_ticks':cold['motor_ticks'],
            'paired_seeds':cold['complete_pairs'],'numeric_coordinates':len(coords),'dev_status':cold['status'],
            'counts_by_load':{a:dict(v) for a,v in counts.items()},'terminal_by_load':{a:dict(v) for a,v in terminals.items()},'strata':cold['strata'],
            'plan_sha256':spec['plan_sha256'],'cold_sha256':spec['cold_sha256'],'original_commit':spec['original_commit'],'consumed_commit':spec['consumed_commit'],
            'originals_ref':spec['originals_ref'],'claim_ref':spec['claim_ref'],'custody':custody,'decoded_original_bytes':decoded,
            'reduction':'BYTE_IDENTICAL_ENGINE_FREE_COLD_READBACK_ONLY'}

def audit(repo,registry,old_roots,additional_roots,selection_root,truth_root,stopped_root,load_root):
    repo=Path(repo);L.need(repo.is_absolute() and repo.resolve()==repo,'invalid repo')
    rr=L.read(Path(registry));L.need(L.h(rr)==REGISTRY_SHA,'unknown sixteen-study registry');reg=L.strict(rr)
    L.need(Path(Q.__file__).resolve()==repo/'tools/i3_internal_fifteen_dev_ledger.py' and L.h(L.read(repo/'tools/i3_internal_fifteen_dev_ledger.py'))==reg['fifteen_verifier_sha256'],'frozen fifteen verifier differs')
    old_reg=repo/FIFTEEN/'REGISTRY.json';old_report=repo/FIFTEEN/'COHORT_LEDGER.json'
    L.need(L.h(L.read(old_reg))==reg['fifteen_registry_sha256'] and L.h(L.read(old_report))==reg['fifteen_report_sha256'],'frozen fifteen report differs')
    om,am=L.read(Path(old_roots)),L.read(Path(additional_roots));mapping=L.strict(om)|L.strict(am)|{F.STUDY:str(selection_root),Q.STUDY:str(truth_root)}
    root=Path(load_root);L.need(len(mapping)==15 and len(set(mapping.values())|{str(root),str(stopped_root)})==17,'distinct original and stop roots')
    L.need(not {'i3.runtime.life','i3.modules.world'}&set(sys.modules),'native execution module loaded')
    old=Q.audit(repo,old_reg,old_roots,additional_roots,selection_root,truth_root)
    L.need(L.canon(old)==L.read(old_report) and L.read(Path(old_roots))==om and L.read(Path(additional_roots))==am,'old corpus cold readback differs')
    categories=('ordinary_studies','matched_observer_controls','paid_content_studies','selection_boundary_studies','origin_truth_observer_studies')
    seen=set()
    for row in [v for k in categories for v in old[k]]:
        pb=L.read(Path(mapping[row['study']])/'PLAN.json');L.need(L.h(pb)==row['plan_sha256'],'old plan changed')
        p=L.strict(pb);keys=('index','world_seed','genome_seed','life_seed') if row['study'] in (T.PRIVATE,F.STUDY,Q.STUDY) else ('index','seed')
        coords={u[k] for u in p['units'] for k in keys};L.need(len(coords)==row['numeric_coordinates'] and not seen&coords,'old coordinate conflict');seen|=coords
    L.need(len(seen)==864 and reg['stopped_reservations']==[STOP],'old/stopped namespace')
    stop,_=verify_stopped(local_read(stopped_root),seen);L.need(len(seen)==1024,'stopped coordinate count')
    n=reg['additional_study'];L.need(n['study']==STUDY,'additional study identity');s=load_audit(repo,root,n,seen)
    L.need(not {'i3.runtime.life','i3.modules.world'}&set(sys.modules),'native execution module imported')
    rows=[v for k in categories for v in old[k]]+[s]
    totals={'studies':len(rows),'assigned':sum(x['assigned'] for x in rows),'motor_ticks':sum(x['motor_ticks'] for x in rows),
            'paired_seed_count':sum(x.get('paired_seeds',0) for x in rows),'numeric_study_coordinates':len(seen)-stop['consumed_coordinates'],
            'original_files':sum(x['custody']['files'] for x in rows),'original_bytes':sum(x['custody']['bytes'] for x in rows)}
    L.need(totals==reg['expected_totals'] and len(seen)==reg['known_consumed_coords'],'sixteen totals differ')
    return {'schema':'i3-internal-sixteen-cohort-ledger/v1','registry_sha256':L.h(rr),'fifteen_report_sha256':reg['fifteen_report_sha256'],
            'status':'SIXTEEN_DISTINCT_INTERNAL_DEV_COLD_REPORTS_BYTE_IDENTICAL','totals':totals,**{k:old[k] for k in categories},
            'hydration_load_studies':[s],'stopped_reservations':[stop],'known_consumed_coordinates':len(seen),
            'combined_gate':'NONE','scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED',
            'scope':'Technical evidence counts only; separate technical stop with zero lives; no pooled effect, external independence, mediation or scientific admission.'}
if __name__=='__main__':
    repo,registry,old_roots,additional_roots,selection_root,truth_root,stopped_root,load_root,out=sys.argv[1:]
    p=Path(out);L.need(p.is_absolute() and p.parent.resolve()==p.parent and not p.exists(),'fresh output required')
    report=L.canon(audit(repo,registry,old_roots,additional_roots,selection_root,truth_root,stopped_root,load_root))
    with p.open('xb') as f:f.write(report);f.flush();os.fsync(f.fileno())
    print(L.h(report),len(report))
