"""Read-only fixed eleven internal cohorts; ordinary and matched units never pooled."""
import collections,importlib,os,sys
from pathlib import Path
from tools import i3_internal_dev_ledger as L
REGISTRY_SHA='bc97eae8c6154a16d72ad77a1beadef9ddd77d38d713994b3beba47346539419'
SEVEN='docs/research/studies/i3-internal-seven-cohort-ledger-20261230'
PAIRS=('history-profile-pair','history-periodic-pair','history-return-support','history-mixed-support')

def paired_inventory(root,s):
    root=Path(root);L.need(root.is_absolute() and root.resolve()==root and root.is_dir(),'invalid paired root');raw=L.read(root/'CUSTODY_INVENTORY.json');L.need(L.h(raw)==s['inventory_sha256'],'inventory SHA differs');v=L.strict(raw);names=[x['path'] for x in v['files']];expected=L.ROOT_MEMBERS|{f'unit-{i:02}/{f}' for i in range(s['assigned']) for f in L.UNIT_MEMBERS|{'PROFILE.json'}}
    L.need(len(names)==len(set(names)) and set(names)==expected,'paired file roster differs');files=set();dirs=set()
    for q in root.rglob('*'):
        L.need(not q.is_symlink(),'symlink in paired originals')
        if q.is_file():files.add(q.relative_to(root).as_posix())
        elif q.is_dir():dirs.add(q.relative_to(root).as_posix())
        else:raise PermissionError('nonregular evidence path')
    L.need(files==expected|{'CUSTODY_INVENTORY.json'} and dirs=={f'unit-{i:02}' for i in range(s['assigned'])},'unexpected paired originals');n=0
    for x in v['files']:
        L.need(set(x)=={'path','bytes','sha256','git_blob_sha1'} and type(x['bytes']) is int and x['bytes']>0,'invalid file record');b=L.read(root/x['path']);L.need(len(b)==x['bytes'] and L.h(b)==x['sha256'] and L.blob(b)==x['git_blob_sha1'],'original bytes mismatch');n+=len(b)
    L.need(n==v['total_bytes'] and n+len(raw)==s['total_bytes'] and len(files)==s['files'] and v['scientific_verdict']=='NOT_ISSUED','paired inventory total or disposition differs');return {'files':len(files),'bytes':n+len(raw),'inventory_sha256':L.h(raw)}

def pins(repo,s):
    folder=s['module'].replace('.','/');required={folder+'/'+n for n in ('__init__.py','cold.py','verify.py','roster.py','phase_contract.py','funding_contract.py','history_contract.py')}|{'tools/i3_history_representation_cold.py'}
    if s['study']!='history-profile-pair':required.add(folder+'/coverage.py')
    L.need(set(s['source_pins'])==required,'paired source roster differs')
    for file,sha in s['source_pins'].items():L.need(L.h(L.read(repo/file))==sha,'paired reducer source differs')
    verify=importlib.import_module(s['module']+'.verify');roster=importlib.import_module(s['module']+'.roster');L.need(Path(verify.__file__).resolve()==repo/folder/'verify.py' and Path(roster.__file__).resolve()==repo/folder/'roster.py','foreign paired module');return verify,roster

def audit_pair(repo,root,s,seen):
    root=Path(root);inventory=paired_inventory(root,s);pb=L.read(root/'PLAN.json');cb=L.read(root/'COLD_REPORT.json');L.need(L.h(pb)==s['plan_sha256'] and L.h(cb)==s['cold_sha256'],'plan/cold digest differs');plan=L.strict(pb);cold=L.strict(cb);verify,roster=pins(repo,s)
    L.need(plan['schema']==s['schema'] and len(plan['units'])==s['assigned']==cold['sealed']==cold['assigned'] and cold['motor_ticks']==s['motor_ticks'] and cold['remote_commit']==s['consumed_commit'] and cold['complete_pairs']==cold['equal_pairs']==s['paired_seeds'] and cold['divergent_pairs']==0 and cold['status']=='DEV_PAIRED_PROFILE_PARITY_PASS' and cold['scientific_verdict']=='NOT_ISSUED' and cold['external_independence']=='NOT_ESTABLISHED','paired cohort disposition differs')
    assigned=roster.assigned(plan['units']);marker=L.strict(L.read(root/'REMOTE_MARKER.json'));L.need(marker['assigned']==assigned and marker['manifest_sha256']==s['plan_sha256'] and marker['source_commit']==plan['engine_source_commit'] and marker['status']=='CONSUMED_BEFORE_EXPOSURE_NO_RETRY' and marker['ref']==s['claim_ref'] and L.read(root/'REMOTE_COMMIT.txt')==(s['consumed_commit']+'\n').encode(),'paired marker differs')
    coords=roster.check_plan_pairs(plan);L.need(coords==roster.check_roster(assigned) and len(coords)==s['numeric_coordinates'] and not coords&seen,'coordinate collision');seen.update(coords)
    L.need(L.canon(verify.verify(root))==cb and paired_inventory(root,s)==inventory,'fresh paired cold readback differs');pins(repo,s)
    term=collections.Counter(r['terminal'] for r in cold['receipts']);L.need(set(term)<={'dead','censored'} and sum(term.values())==s['assigned'],'terminal roster differs')
    secondary={k:v['status'] for k,v in cold.items() if isinstance(v,dict) and k.endswith('_coverage') and 'status' in v}
    return {'study':s['study'],'schema':s['schema'],'assigned':s['assigned'],'sealed':cold['sealed'],'motor_ticks':s['motor_ticks'],'terminal':dict(term),'dev_status':cold['status'],'paired_seeds':s['paired_seeds'],'numeric_coordinates':len(coords),'secondary_coverage':secondary,'fractional_nonvisible_profile_score_rows':cold['fractional_nonvisible_profile_score_rows'],'unequal_branch_return_profile_score_rows':cold['unequal_branch_return_profile_score_rows'],'plan_sha256':s['plan_sha256'],'cold_sha256':s['cold_sha256'],'original_commit':s['original_commit'],'consumed_commit':s['consumed_commit'],'originals_ref':s['originals_ref'],'claim_ref':s['claim_ref'],'custody':inventory,'reduction':'BYTE_IDENTICAL_ENGINE_FREE_COLD_READBACK_ONLY'}

def audit(repo,registry,roots):
    repo=Path(repo);L.need(repo.is_absolute() and repo.resolve()==repo,'invalid repository');raw=L.read(Path(registry));L.need(L.h(raw)==REGISTRY_SHA,'unknown eleven-study registry');reg=L.strict(raw);L.need(Path(L.__file__).resolve()==repo/'tools/i3_internal_dev_ledger.py' and L.h(L.read(repo/'tools/i3_internal_dev_ledger.py'))==reg['ordinary_verifier_sha256'],'ordinary verifier differs');old=L.read(repo/SEVEN/'REGISTRY.json');report=L.read(repo/SEVEN/'COHORT_LEDGER.json');L.need(L.h(old)==reg['ordinary_registry_sha256'] and L.h(report)==reg['ordinary_report_sha256'],'ordinary snapshot differs');ordinary=L.strict(old)['expected_studies'];pairs=reg['paired_studies'];L.need([s['study'] for s in pairs]==list(PAIRS) and len(ordinary)==7,'study roster differs');mapping=L.strict(L.read(Path(roots)));L.need(set(mapping)=={s['study'] for s in ordinary+pairs} and len(set(mapping.values()))==11,'root mapping differs');seen=set();sys.path.insert(0,str(repo));L.need(not {'i3.runtime.life','i3.modules.world'}&set(sys.modules),'native execution module loaded')
    rr=[L.audit_study(repo,mapping[s['study']],s,seen) for s in ordinary];L.need(rr==L.strict(report)['studies'],'ordinary ledger rows differ');pp=[audit_pair(repo,mapping[s['study']],s,seen) for s in pairs];L.need(not {'i3.runtime.life','i3.modules.world'}&set(sys.modules),'native execution module imported');rows=rr+pp;totals={'studies':len(rows),'assigned':sum(x['assigned'] for x in rows),'motor_ticks':sum(x['motor_ticks'] for x in rows),'paired_seed_count':sum(x['paired_seeds'] for x in pp),'numeric_study_coordinates':len(seen),'original_files':sum(x['custody']['files'] for x in rows),'original_bytes':sum(x['custody']['bytes'] for x in rows)};L.need(totals==reg['expected_totals'],'corpus totals differ');return {'schema':'i3-internal-eleven-cohort-ledger/v1','registry_sha256':L.h(raw),'ordinary_report_sha256':L.h(report),'status':'ELEVEN_DISTINCT_INTERNAL_DEV_COLD_REPORTS_BYTE_IDENTICAL','totals':totals,'ordinary_studies':rr,'paired_studies':pp,'combined_gate':'NONE','scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED','scope':'Fixed ordinary and matched internal technical studies; totals count evidence, not independent samples or pooled effect; readback only, no native run.'}

if __name__=='__main__':
    repo,registry,roots,out=sys.argv[1:];p=Path(out);L.need(p.is_absolute() and p.parent.resolve()==p.parent and not p.exists(),'fresh output required');b=L.canon(audit(repo,registry,roots))
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
    print(L.h(b),len(b))
