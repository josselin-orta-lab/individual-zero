"""Fixed seventeen restored DEV corpora with separate stopped allocation.
No native execution, no full World replay, no pooled effect or verdict.
"""
import collections,gzip,os,sys,math
from pathlib import Path
from tools import i3_internal_dev_ledger as L
from tools import i3_internal_thirteen_dev_ledger as T
from tools import i3_internal_fourteen_dev_ledger as F
from tools import i3_internal_fifteen_dev_ledger as Q
from tools import i3_internal_sixteen_dev_ledger as S
from tools.i3_hydration_load_v2_dev.stopped_prior import STOP,verify as verify_stopped,local_read

REGISTRY_SHA='3b702bf8bfc5ac3ddcd210799260552e0aa9b9e7a2ac07a8545f93450143bcce'
SIXTEEN='docs/research/studies/i3-internal-sixteen-cohort-ledger-20261231'
HERE='docs/research/studies/i3-internal-seventeen-cohort-ledger-20261231'
STUDY='stock-predictability-v2'
CATEGORIES=('ordinary_studies','matched_observer_controls','paid_content_studies','selection_boundary_studies','origin_truth_observer_studies','hydration_load_studies')

def inventory(root,spec,plan):
    root=Path(root)
    L.need(root.is_absolute() and root.resolve()==root and root.is_dir(),'unsafe stock evidence root')
    raw=L.read(root/'CUSTODY_INVENTORY.json')
    L.need(L.h(raw)==spec['inventory_sha256'],'stock inventory digest differs')
    inv=L.strict(raw)
    L.need(inv['schema']=='i3-stock-predictability-originals-inventory/v1'
           and inv['classification']=='INTERNAL_DEV_ORIGINALS_NO_EXTERNAL_ATTESTATION'
           and inv['scientific_verdict']=='NOT_ISSUED','stock inventory scope differs')
    expected=set(L.ROOT_MEMBERS);dirs=set()
    for i,unit in enumerate(plan['units']):
        base=f'unit-{i:02}';key=L.h(L.canon([spec['plan_sha256'],unit['index']])[:-1])
        dirs|={base,base+'/'+key}
        expected|={base+'/'+n for n in L.UNIT_MEMBERS}
        expected|={base+'/'+key+'/'+n for n in ('CLAIM.json','ENTERED.json')}
        if i%2:expected.add(base+'/PAIR.json')
    names=[row['path'] for row in inv['files']]
    L.need(len(names)==len(set(names)) and set(names)==expected,'stock inventory roster differs')
    actual_files,actual_dirs=set(),set()
    for p in root.rglob('*'):
        L.need(not p.is_symlink() and p.resolve()==p,'unsafe stock original path')
        rel=p.relative_to(root).as_posix()
        if p.is_file():actual_files.add(rel)
        elif p.is_dir():actual_dirs.add(rel)
        else:raise PermissionError('nonregular stock original')
    L.need(actual_files==expected|{'CUSTODY_INVENTORY.json'} and actual_dirs==dirs,'stock original roster differs')
    total=0
    for row in inv['files']:
        L.need(set(row)=={'path','bytes','sha256','git_blob_sha1'} and type(row['bytes']) is int and row['bytes']>0,'stock inventory member shape')
        b=L.read(root/row['path'])
        L.need(len(b)==row['bytes'] and L.h(b)==row['sha256'] and L.blob(b)==row['git_blob_sha1'],'stock original bytes differ')
        total+=len(b)
    L.need(total==inv['total_bytes'] and total+len(raw)==spec['total_bytes'] and len(actual_files)==spec['files'],'stock custody totals differ')
    return {'files':len(actual_files),'bytes':total+len(raw),'inventory_sha256':L.h(raw)}




def scoped_rounding(official,recomputed):
    """Only recorded descriptive stratum sum/mean arithmetic may differ."""
    differences=[]
    def walk(a,b,p=()):
        L.need(type(a) is type(b),'cold type differs')
        if type(a) is dict:
            L.need(a.keys()==b.keys(),'cold keys differ')
            for k in sorted(a):walk(a[k],b[k],p+(k,))
        elif type(a) is list:
            L.need(len(a)==len(b),'cold length differs')
            for i,(x,y) in enumerate(zip(a,b)):walk(x,y,p+(i,))
        elif a!=b:
            L.need(len(p)==6 and p[0]=='strata' and p[2]=='arms' and p[4] in ('squared_error_sums','mean_squared_errors') and type(a) is float and math.isfinite(a) and math.isfinite(b),'non-descriptive cold evidence differs')
            ulps=abs(a-b)/max(math.ulp(a),math.ulp(b));L.need(ulps<=2,'roundoff exceeds recorded bound')
            differences.append({'path':list(p),'py312':a,'py311':b,'ulp_distance':ulps})
    walk(official,recomputed)
    return differences

def stock_audit(repo,root,spec,seen):
    T.source_pins(repo,spec['source_pins'])
    from tools.i3_stock_predictability_dev import contract as C,verify as V,readout as R
    L.need(L.h(L.read(repo/C.STUDY/'READOUT_METHOD.md'))==spec['readout_method_sha256'],'prospective readout method differs')
    root=Path(root);L.need(root.is_absolute() and root.resolve()==root and root.is_dir(),'unsafe stock root')
    pb,cb=L.read(root/'PLAN.json'),L.read(root/'COLD_REPORT.json');L.need(L.h(pb)==spec['plan_sha256'] and L.h(cb)==spec['cold_sha256'],'stock plan/cold pin')
    plan,cold=L.strict(pb),L.strict(cb);coords=C.check_plan(plan);binding=spec['external_binding']
    L.need(plan['schema']==spec['schema'] and len(coords)==spec['numeric_coordinates'] and not seen&coords and plan['prior_stopped_reservations']==[STOP] and plan['custody']['claim_ref']==spec['claim_ref'] and plan['custody']['originals_ref']==spec['originals_ref'],'stock coordinate/context')
    L.need(binding['marker_commit']==spec['consumed_commit'] and binding['plan_sha256']==spec['plan_sha256'] and cold['external_binding']==binding,'independent external binding')
    L.need(cold['assigned']==cold['sealed']==spec['assigned'] and cold['complete_pairs']==spec['paired_seeds'] and cold['motor_ticks']==spec['motor_ticks'] and cold['status']==spec['expected_status'] and cold['partial_originals']==[] and cold['scientific_verdict']=='NOT_ISSUED' and cold['external_independence']=='NOT_ESTABLISHED','stock disposition')
    counts={a:collections.Counter() for a in C.ARMS};terminals={a:collections.Counter() for a in counts}
    for pair in cold['pairs']:
        L.need(pair['status']=='DEV_MATCHED_STOCK_INPUTS_AND_WATER_PATHS_WITNESSED' and 'custody' not in pair,'pair disposition')
        for a in counts:counts[a].update(pair[a]['counts']);terminals[a][pair[a]['terminal']]+=1
    L.need({a:dict(v) for a,v in counts.items()}==spec['expected_counts'] and {a:dict(v) for a,v in terminals.items()}==spec['expected_terminals'],'actual stock denominators/terminals')
    L.need(len(cold['strata'])==8 and all(s['assigned_pairs']==s['complete_pairs']==4 and all(s['arms'][a]['supported_labeled']>0 for a in counts) for s in cold['strata']),'coverage gate differs')
    custody=inventory(root,spec,plan)
    rebuilt=V.verify(root,binding);rebuilt_raw=L.canon(rebuilt);cv=spec['cross_version_cold']
    L.need(cv['py312_sha256']==spec['cold_sha256'] and len(cv['rounding_differences'])==24 and max(d['ulp_distance'] for d in cv['rounding_differences'])==2,'recorded cross-version scope')
    L.need(sys.version_info[:2] in ((3,11),(3,12)),'unqualified cold reader version')
    expected=cv['py311_sha256'] if sys.version_info[:2]==(3,11) else cv['py312_sha256']
    L.need(L.h(rebuilt_raw)==expected and scoped_rounding(cold,rebuilt)==(cv['rounding_differences'] if sys.version_info[:2]==(3,11) else []) and inventory(root,spec,plan)==custody,'stock cold pin or scoped roundoff differs')
    rd=L.read(repo/HERE/'STOCK_PAIRED_READOUT.json')
    L.need(L.h(rd)==spec['readout_sha256'] and R.canon(R.reduce(cb,spec['cold_sha256']))==rd,'fixed paired readout differs')
    result=L.strict(rd)
    derived=R.reduce(rebuilt_raw,L.h(rebuilt_raw));L.need({k:v for k,v in derived.items() if k!='cold_sha256'}=={k:v for k,v in result.items() if k!='cold_sha256'},'cross-version paired readout differs beyond input hash')
    L.need(result['raw_dev_screen'] is spec['expected_raw_dev_screen'] and result['complete_cold_coverage'] and sum(v['comparable_pairs'] for v in result['cells'])==spec['expected_comparable_pairs'] and sum(v['raw_dev_screen'] for v in result['cells'])==spec['expected_passed_cells'] and result['scientific_verdict']=='NOT_ISSUED','paired screen disposition')
    T.source_pins(repo,spec['source_pins'])
    decoded=sum(len(gzip.decompress(L.read(root/f'unit-{i:02}'/'ORIGINAL.json.gz'))) for i in range(spec['assigned']))
    L.need(decoded==spec['decoded_original_bytes'],'decoded byte count')
    seen.update(coords)
    return {'study':spec['study'],'schema':spec['schema'],'assigned':spec['assigned'],'sealed':cold['sealed'],'motor_ticks':cold['motor_ticks'],
            'paired_seeds':cold['complete_pairs'],'numeric_coordinates':len(coords),'dev_status':cold['status'],
            'counts_by_stock':{a:dict(v) for a,v in counts.items()},'terminal_by_stock':{a:dict(v) for a,v in terminals.items()},'strata':cold['strata'],
            'readout_sha256':spec['readout_sha256'],'comparable_pairs':spec['expected_comparable_pairs'],'raw_dev_screen':result['raw_dev_screen'],'passed_cells':spec['expected_passed_cells'],
            'plan_sha256':spec['plan_sha256'],'cold_sha256':spec['cold_sha256'],'original_commit':spec['original_commit'],'consumed_commit':spec['consumed_commit'],
            'originals_ref':spec['originals_ref'],'claim_ref':spec['claim_ref'],'custody':custody,'decoded_original_bytes':decoded,
            'cross_version_cold':cv,'reduction':'NATIVE_EVIDENCE_AND_FIXED_READOUT_EXACT_DESCRIPTIVE_CELL_ROUNDING_DOCUMENTED'}

def audit(repo,registry,old_roots,additional_roots,selection_root,truth_root,stopped_root,load_root,stock_root):
    repo=Path(repo);L.need(repo.is_absolute() and repo.resolve()==repo,'invalid repo')
    rr=L.read(Path(registry));L.need(L.h(rr)==REGISTRY_SHA,'unknown seventeen-study registry');reg=L.strict(rr)
    L.need(Path(S.__file__).resolve()==repo/'tools/i3_internal_sixteen_dev_ledger.py' and L.h(L.read(repo/'tools/i3_internal_sixteen_dev_ledger.py'))==reg['sixteen_verifier_sha256'],'frozen sixteen verifier differs')
    old_reg=repo/SIXTEEN/'REGISTRY.json';old_report=repo/SIXTEEN/'COHORT_LEDGER.json'
    L.need(L.h(L.read(old_reg))==reg['sixteen_registry_sha256'] and L.h(L.read(old_report))==reg['sixteen_report_sha256'],'frozen sixteen report differs')
    om,am=L.read(Path(old_roots)),L.read(Path(additional_roots));mapping=L.strict(om)|L.strict(am)|{F.STUDY:str(selection_root),Q.STUDY:str(truth_root),S.STUDY:str(load_root)}
    root=Path(stock_root);L.need(len(mapping)==16 and len(set(mapping.values())|{str(root),str(stopped_root)})==18,'distinct original and stop roots')
    L.need(not {'i3.runtime.life','i3.modules.world'}&set(sys.modules),'native execution module loaded')
    old=S.audit(repo,old_reg,old_roots,additional_roots,selection_root,truth_root,stopped_root,load_root)
    L.need(L.canon(old)==L.read(old_report) and L.read(Path(old_roots))==om and L.read(Path(additional_roots))==am,'old corpus cold readback differs')
    seen=set()
    for row in [v for k in CATEGORIES for v in old[k]]:
        pb=L.read(Path(mapping[row['study']])/'PLAN.json');L.need(L.h(pb)==row['plan_sha256'],'old plan changed')
        p=L.strict(pb);keys=('index','world_seed','genome_seed','life_seed') if row['study'] in (T.PRIVATE,F.STUDY,Q.STUDY,S.STUDY) else ('index','seed')
        coords={u[k] for u in p['units'] for k in keys};L.need(len(coords)==row['numeric_coordinates'] and not seen&coords,'old coordinate conflict');seen|=coords
    L.need(len(seen)==1024 and reg['stopped_reservations']==[STOP],'old/stopped namespace')
    stop,_=verify_stopped(local_read(stopped_root),seen);L.need(len(seen)==1184,'stopped coordinate count')
    n=reg['additional_study'];L.need(n['study']==STUDY,'additional study identity');s=stock_audit(repo,root,n,seen)
    L.need(not {'i3.runtime.life','i3.modules.world'}&set(sys.modules),'native execution module imported')
    rows=[v for k in CATEGORIES for v in old[k]]+[s]
    totals={'studies':len(rows),'assigned':sum(x['assigned'] for x in rows),'motor_ticks':sum(x['motor_ticks'] for x in rows),
            'paired_seed_count':sum(x.get('paired_seeds',0) for x in rows),'numeric_study_coordinates':len(seen)-stop['consumed_coordinates'],
            'original_files':sum(x['custody']['files'] for x in rows),'original_bytes':sum(x['custody']['bytes'] for x in rows),'decoded_stock_bytes':s['decoded_original_bytes']}
    L.need(totals==reg['expected_totals'] and len(seen)==reg['known_consumed_coords'],'seventeen totals differ')
    return {'schema':'i3-internal-seventeen-cohort-ledger/v1','registry_sha256':L.h(rr),'sixteen_report_sha256':reg['sixteen_report_sha256'],
            'status':'SEVENTEEN_DISTINCT_INTERNAL_DEV_COLD_EVIDENCE_VERIFIED_SCOPED_ROUNDING','totals':totals,**{k:old[k] for k in CATEGORIES},
            'stock_predictability_studies':[s],'stopped_reservations':[stop],'known_consumed_coordinates':len(seen),
            'combined_gate':'NONE','scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED',
            'scope':'Technical evidence counts only; separate technical stop with zero lives; no pooled effect, external independence, mediation or scientific admission.'}
if __name__=='__main__':
    repo,registry,old_roots,additional_roots,selection_root,truth_root,stopped_root,load_root,stock_root,out=sys.argv[1:]
    p=Path(out);L.need(p.is_absolute() and p.parent.resolve()==p.parent and not p.exists(),'fresh output required')
    report=L.canon(audit(repo,registry,old_roots,additional_roots,selection_root,truth_root,stopped_root,load_root,stock_root))
    with p.open('xb') as f:f.write(report);f.flush();os.fsync(f.fileno())
    print(L.h(report),len(report))
