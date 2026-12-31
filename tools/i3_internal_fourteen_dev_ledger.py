"""Fixed fourteen internal DEV studies. Engine-free restored original audit.

Separates ordinary, matched observer-only, paid-content and selection-boundary
cohorts. The insufficient repeat coverage remains explicit, not promoted.
"""
import collections
import os
import sys
from pathlib import Path
from tools import i3_internal_dev_ledger as L
from tools import i3_internal_thirteen_dev_ledger as T

REGISTRY_SHA='5d87e60f1abc28c5784b6aff63b1b121a96ab40be74b3e1c3c35f8e771cac92b'
THIRTEEN='docs/research/studies/i3-internal-thirteen-cohort-ledger-20261231'
STUDY='personal-transition-alternative-availability'


def inventory(root,spec,plan):
    root=Path(root)
    L.need(root.is_absolute() and root.resolve()==root and root.is_dir(),'unsafe selection evidence root')
    raw=L.read(root/'CUSTODY_INVENTORY.json')
    L.need(L.h(raw)==spec['inventory_sha256'],'selection inventory digest differs')
    inv=L.strict(raw)
    L.need(inv['schema']=='i3-alternative-content-originals-inventory/v1'
           and inv['classification']=='INTERNAL_DEV_ORIGINALS_NO_EXTERNAL_ATTESTATION'
           and inv['scientific_verdict']=='NOT_ISSUED','selection inventory scope differs')
    expected=set(L.ROOT_MEMBERS);dirs=set()
    for i,unit in enumerate(plan['units']):
        base=f'unit-{i:02}';key=L.h(L.canon([spec['plan_sha256'],unit['index']])[:-1])
        dirs|={base,base+'/'+key}
        expected|={base+'/'+n for n in L.UNIT_MEMBERS}
        expected|={base+'/'+key+'/'+n for n in ('CLAIM.json','ENTERED.json')}
        if i%2:expected.add(base+'/PAIR.json')
    names=[row['path'] for row in inv['files']]
    L.need(len(names)==len(set(names)) and set(names)==expected,'selection inventory roster differs')
    actual_files,actual_dirs=set(),set()
    for p in root.rglob('*'):
        L.need(not p.is_symlink() and p.resolve()==p,'unsafe selection original path')
        rel=p.relative_to(root).as_posix()
        if p.is_file():actual_files.add(rel)
        elif p.is_dir():actual_dirs.add(rel)
        else:raise PermissionError('nonregular selection original')
    L.need(actual_files==expected|{'CUSTODY_INVENTORY.json'} and actual_dirs==dirs,'selection original roster differs')
    total=0
    for row in inv['files']:
        L.need(set(row)=={'path','bytes','sha256','git_blob_sha1'} and type(row['bytes']) is int and row['bytes']>0,'selection inventory member shape')
        b=L.read(root/row['path'])
        L.need(len(b)==row['bytes'] and L.h(b)==row['sha256'] and L.blob(b)==row['git_blob_sha1'],'selection original bytes differ')
        total+=len(b)
    L.need(total==inv['total_bytes'] and total+len(raw)==spec['total_bytes'] and len(actual_files)==spec['files'],'selection custody totals differ')
    return {'files':len(actual_files),'bytes':total+len(raw),'inventory_sha256':L.h(raw)}


def selection_audit(repo,root,spec,seen):
    T.source_pins(repo,spec['source_pins'])
    from tools.i3_alternative_content_dev import contract as C,verify as V
    root=Path(root)
    L.need(root.is_absolute() and root.resolve()==root and root.is_dir(),'unsafe root')
    pb,cb=L.read(root/'PLAN.json'),L.read(root/'COLD_REPORT.json')
    L.need(L.h(pb)==spec['plan_sha256'] and L.h(cb)==spec['cold_sha256'],'selection plan/cold pin differs')
    plan,cold=L.strict(pb),L.strict(cb)
    coords=C.check_plan(plan);binding=spec['external_binding']
    L.need(plan['schema']==spec['schema'] and len(coords)==spec['numeric_coordinates'] and not seen&coords
           and plan['custody']['claim_ref']==spec['claim_ref'] and plan['custody']['originals_ref']==spec['originals_ref'],'selection coordinate/custody scope')
    L.need(binding['marker_commit']==spec['consumed_commit'] and binding['plan_sha256']==spec['plan_sha256'] and cold['external_binding']==binding,'independent external binding differs')
    L.need(cold['assigned']==cold['sealed']==spec['assigned'] and cold['complete_pairs']==spec['paired_seeds']
           and cold['motor_ticks']==spec['motor_ticks'] and cold['contrasting_pairs']==21
           and cold['status']==spec['expected_status'] and cold['immediate_repeat_cells']==[] and cold['partial_originals']==[]
           and cold['scientific_verdict']=='NOT_ISSUED' and cold['external_independence']=='NOT_ESTABLISHED','selection disposition differs')
    dispositions=collections.Counter(p['selection_boundary']['status'] for p in cold['pairs'])
    L.need(dict(dispositions)==spec['expected_selection_dispositions'],'selection boundary counts differ')
    custody=inventory(root,spec,plan)
    L.need(L.canon(V.verify(root,binding))==cb and inventory(root,spec,plan)==custody,'selection fresh cold readback differs')
    T.source_pins(repo,spec['source_pins'])
    terminals=collections.Counter(r['terminal'] for r in cold['receipts'])
    L.need(set(terminals)<={'dead','censored'} and sum(terminals.values())==spec['assigned'],'selection terminal roster differs')
    seen.update(coords)
    return {'study':spec['study'],'schema':spec['schema'],'assigned':spec['assigned'],'sealed':cold['sealed'],
            'motor_ticks':cold['motor_ticks'],'terminal':dict(terminals),'dev_status':cold['status'],
            'paired_seeds':cold['complete_pairs'],'numeric_coordinates':len(coords),'contrasting_pairs':cold['contrasting_pairs'],
            'selection_dispositions':dict(dispositions),'immediate_repeat_cells':cold['immediate_repeat_cells'],
            'strata':cold['strata'],'plan_sha256':spec['plan_sha256'],'cold_sha256':spec['cold_sha256'],
            'original_commit':spec['original_commit'],'consumed_commit':spec['consumed_commit'],
            'originals_ref':spec['originals_ref'],'claim_ref':spec['claim_ref'],'custody':custody,
            'reduction':'BYTE_IDENTICAL_ENGINE_FREE_COLD_READBACK_ONLY'}


def audit(repo,registry,old_roots,additional_roots,selection_root):
    repo=Path(repo)
    L.need(repo.is_absolute() and repo.resolve()==repo,'invalid repo')
    rr=L.read(Path(registry));L.need(L.h(rr)==REGISTRY_SHA,'unknown fourteen-study registry');reg=L.strict(rr)
    L.need(Path(T.__file__).resolve()==repo/'tools/i3_internal_thirteen_dev_ledger.py'
           and L.h(L.read(repo/'tools/i3_internal_thirteen_dev_ledger.py'))==reg['thirteen_verifier_sha256'],'frozen thirteen verifier differs')
    old_reg=repo/THIRTEEN/'REGISTRY.json';old_report=repo/THIRTEEN/'COHORT_LEDGER.json'
    L.need(L.h(L.read(old_reg))==reg['thirteen_registry_sha256'] and L.h(L.read(old_report))==reg['thirteen_report_sha256'],'frozen thirteen report differs')
    om,am=L.read(Path(old_roots)),L.read(Path(additional_roots))
    mapping=L.strict(om)|L.strict(am)
    root=Path(selection_root)
    L.need(len(mapping)==13 and len(set(mapping.values())|{str(root)})==14,'distinct original roots required')
    L.need(not {'i3.runtime.life','i3.modules.world'}&set(sys.modules),'native execution module loaded')
    old=T.audit(repo,old_reg,old_roots,additional_roots)
    L.need(L.canon(old)==L.read(old_report) and L.read(Path(old_roots))==om and L.read(Path(additional_roots))==am,'old corpus cold readback differs')
    seen=set()
    for row in old['ordinary_studies']+old['matched_observer_controls']+old['paid_content_studies']:
        pb=L.read(Path(mapping[row['study']])/'PLAN.json')
        L.need(L.h(pb)==row['plan_sha256'],'old plan changed during audit')
        p=L.strict(pb)
        keys=('index','world_seed','genome_seed','life_seed') if row['study']==T.PRIVATE else ('index','seed')
        coords={u[k] for u in p['units'] for k in keys}
        L.need(len(coords)==row['numeric_coordinates'] and not seen&coords,'old coordinate conflict')
        seen|=coords
    L.need(len(seen)==544,'thirteen-study namespace differs')
    n=reg['additional_study'];L.need(n['study']==STUDY,'additional study identity')
    s=selection_audit(repo,root,n,seen)
    L.need(not {'i3.runtime.life','i3.modules.world'}&set(sys.modules),'native execution module imported')
    ordinary,controls,content,selection=old['ordinary_studies'],old['matched_observer_controls'],old['paid_content_studies'],[s]
    rows=ordinary+controls+content+selection
    totals={'studies':len(rows),'assigned':sum(x['assigned'] for x in rows),'motor_ticks':sum(x['motor_ticks'] for x in rows),
            'paired_seed_count':sum(x['paired_seeds'] for x in controls+content+selection),'numeric_study_coordinates':len(seen),
            'original_files':sum(x['custody']['files'] for x in rows),'original_bytes':sum(x['custody']['bytes'] for x in rows)}
    L.need(totals==reg['expected_totals'],'fourteen-study totals differ')
    return {'schema':'i3-internal-fourteen-cohort-ledger/v1','registry_sha256':L.h(rr),'thirteen_report_sha256':reg['thirteen_report_sha256'],
            'status':'FOURTEEN_DISTINCT_INTERNAL_DEV_COLD_REPORTS_BYTE_IDENTICAL','totals':totals,'ordinary_studies':ordinary,
            'matched_observer_controls':controls,'paid_content_studies':content,'selection_boundary_studies':selection,
            'combined_gate':'NONE','scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED',
            'scope':'Technical evidence counts only; distinct study classes and insufficient repeat retained. No pooled effect, independent sample claim or scientific admission.'}


if __name__=='__main__':
    repo,registry,old_roots,additional_roots,selection_root,out=sys.argv[1:]
    p=Path(out);L.need(p.is_absolute() and p.parent.resolve()==p.parent and not p.exists(),'fresh output required')
    report=L.canon(audit(repo,registry,old_roots,additional_roots,selection_root))
    with p.open('xb') as f:f.write(report);f.flush();os.fsync(f.fileno())
    print(L.h(report),len(report))
