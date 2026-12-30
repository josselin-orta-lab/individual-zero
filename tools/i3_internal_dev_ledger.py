"""Read-only internal DEV cold corpus ledger; no native execution or science gate."""
import argparse,hashlib,importlib,json,os,re,stat,sys
from pathlib import Path,PurePosixPath
REGISTRY_SHA='e19b0c1b163e9baa4a592896c0bcc62d2d8b2172abc52247825d746f04f2b360'
ROOT_MEMBERS={'PLAN.json','BINDING.json','EXCLUSION_DELTA.json','REMOTE_MARKER.json','REMOTE_COMMIT.txt','DISPOSITIONS.json','COLD_REPORT.json'}
UNIT_MEMBERS={'ATTEMPT_ENTERED.json','ORIGINAL.json.gz','RECEIPT.json'}

def need(ok,msg):
    if not ok: raise PermissionError(msg)

def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()+b'\n'
def h(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def unique_pairs(rows):
    seen={};
    for k,v in rows:
        need(k not in seen,'duplicate field in evidence');seen[k]=v
    return seen

def strict(raw):
    x=json.loads(raw,object_pairs_hook=unique_pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError('nonfinite data')))
    need(canon(x)==raw,'noncanonical evidence');return x

def ident(s):return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode,s.st_nlink)

def read(p,limit=64*1024*1024):
    p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and 0<=s.st_size<=limit and p.resolve()==p,'unsafe evidence member')
    with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),'rb') as f:
        need(ident(os.fstat(f.fileno()))==ident(s),'file replaced before read');b=f.read(s.st_size+1);need(len(b)==s.st_size and ident(os.fstat(f.fileno()))==ident(s),'file changed during read')
    need(ident(p.lstat())==ident(s),'file changed after read');return b

def expected_members(n):
    return ROOT_MEMBERS|{f'unit-{i:02}/{f}' for i in range(n) for f in UNIT_MEMBERS}

def check_inventory(root,expected):
    root=Path(root);need(root.is_absolute() and root.is_dir() and root.resolve()==root,'invalid stopped evidence root')
    raw=read(root/'CUSTODY_INVENTORY.json');need(h(raw)==expected['inventory_sha256'],'inventory SHA differs');inv=strict(raw)
    roster=inv['files'];names=[r['path'] for r in roster];need(len(names)==len(set(names)) and set(names)==expected_members(expected['assigned']),'inventory roster differs')
    actual=set();dirs=set()
    for p in root.rglob('*'):
        need(not p.is_symlink(),'symlink in evidence root')
        if p.is_file():actual.add(p.relative_to(root).as_posix())
        elif p.is_dir():dirs.add(p.relative_to(root).as_posix())
        else:raise PermissionError('nonregular evidence path')
    need(dirs=={f'unit-{i:02}' for i in range(expected['assigned'])},'unexpected evidence directory')
    required=set(names)|{'CUSTODY_INVENTORY.json'};extra=actual-required
    need(required<=actual and (not extra or (expected['local_extra_report_permitted'] and extra=={'REMOTE_COLD_RECHECK.json'})),'unexpected/missing evidence member')
    if extra:need(read(root/'REMOTE_COLD_RECHECK.json')==read(root/'COLD_REPORT.json'),'local-only readback differs')
    total=0
    for r in roster:
        need(set(r)=={'path','bytes','sha256','git_blob_sha1'} and type(r['bytes']) is int and r['bytes']>0,'invalid file record')
        p=PurePosixPath(r['path']);need(not p.is_absolute() and not any(q in ('.','..') for q in p.parts),'unsafe relative name')
        b=read(root/r['path']);need(len(b)==r['bytes'] and h(b)==r['sha256'] and blob(b)==r['git_blob_sha1'],'original bytes mismatch');total+=len(b)
    need(inv['scientific_verdict']=='NOT_ISSUED' and total==inv['total_bytes'] and total+len(raw)==expected['total_bytes'] and len(roster)+1==expected['files'],'inventory totals or disposition differ')
    return {'files':len(roster)+1,'bytes':total+len(raw),'inventory_sha256':h(raw),'local_only_recheck':bool(extra)}

def bind_source(repo,s):
    pins=s['source_pins'];need(set(pins) <= {s['module'].replace('.','/')+'/'+n for n in ('__init__.py','verify.py','cold.py','phase_contract.py','funding_contract.py')} and all(s['module'].replace('.','/')+'/'+n in pins for n in ('__init__.py','verify.py','cold.py')),'source roster differs')
    for rel,digest in pins.items():need(h(read(repo/rel))==digest,'cold reducer source SHA differs')
    m=importlib.import_module(s['module']+'.verify');need(Path(m.__file__).resolve()==repo/(s['module'].replace('.','/')+'/verify.py'),'foreign module origin')
    return m

def coords(plan,seen):
    units=plan['units'];out=set();labels=set()
    for u in units:
        need(type(u['unit']) is str and u['unit'] not in labels,'duplicate unit');labels.add(u['unit'])
        for k in ('index','seed'):
            x=u[k];need(type(x) is int and x>=1<<255 and x.bit_length()==256 and x not in out and x not in seen,'study coordinate overlap or wrong namespace');out.add(x)
    seen.update(out);return len(out)

def audit_study(repo,root,s,seen):
    root=Path(root);custody=check_inventory(root,s);plan_raw=read(root/'PLAN.json');cold_raw=read(root/'COLD_REPORT.json');need(h(plan_raw)==s['plan_sha256'] and h(cold_raw)==s['cold_sha256'],'plan/cold SHA differs');plan=strict(plan_raw);cold=strict(cold_raw)
    need(plan['schema']==s['schema'] and len(plan['units'])==s['assigned'] and cold['assigned']==cold['sealed']==s['assigned'] and cold['motor_ticks']==s['motor_ticks'] and cold['remote_commit']==s['consumed_commit'] and cold['status']==s['expected_status'] and cold['scientific_verdict']=='NOT_ISSUED' and cold['external_independence']=='NOT_ESTABLISHED','known cohort receipt differs')
    assigned=[{'unit':u['unit'],'index':u['index'],'seed':u['seed']} for u in plan['units']];marker=strict(read(root/'REMOTE_MARKER.json'));need(marker['assigned']==assigned and marker['manifest_sha256']==s['plan_sha256'] and marker['source_commit']==plan['engine_source_commit'] and marker['status']=='CONSUMED_BEFORE_EXPOSURE_NO_RETRY' and marker['ref']==s['claim_ref'],'consumed roster binding differs')
    need(read(root/'REMOTE_COMMIT.txt')==(s['consumed_commit']+'\n').encode(),'consumed commit receipt differs')
    ncoords=coords(plan,seen);module=bind_source(repo,s);reduced=module.verify(root);need(canon(reduced)==cold_raw,'fresh engine-free cold report differs')
    need(check_inventory(root,s)==custody,'inventory drift during cold reduction');bind_source(repo,s)
    terms={};
    for row in cold['receipts']:
        t=row.get('terminal');need(t in ('censored','dead'),'unknown terminal');terms[t]=terms.get(t,0)+1
    need(sum(terms.values())==s['assigned'],'terminal disposition roster differs')
    return {'study':s['study'],'schema':s['schema'],'assigned':s['assigned'],'sealed':cold['sealed'],'motor_ticks':s['motor_ticks'],'terminal':terms,'dev_status':cold['status'],'numeric_coordinates':ncoords,'plan_sha256':s['plan_sha256'],'cold_sha256':s['cold_sha256'],'original_commit':s['original_commit'],'consumed_commit':s['consumed_commit'],'originals_ref':s['originals_ref'],'claim_ref':s['claim_ref'],'custody':custody,'reduction':'BYTE_IDENTICAL_ENGINE_FREE_COLD_READBACK_ONLY'}

def audit(repo,registry,roots):
    repo=Path(repo);need(repo.is_absolute() and repo.resolve()==repo and repo.is_dir(),'invalid software root');raw=read(Path(registry));need(h(raw)==REGISTRY_SHA,'unknown ledger registry');r=strict(raw);rootmap=strict(read(Path(roots)));studies=r['expected_studies'];need(set(rootmap)=={x['study'] for x in studies} and len(set(rootmap.values()))==len(studies),'root mapping differs')
    seen=set();rows=[];sys.path.insert(0,str(repo));need(not any(m in sys.modules for m in ('i3.runtime.life','i3.modules.world')),'native module already loaded')
    for s in studies:rows.append(audit_study(repo,rootmap[s['study']],s,seen))
    need(not any(m in sys.modules for m in ('i3.runtime.life','i3.modules.world')),'native module loaded in cold process')
    totals={'studies':len(rows),'assigned':sum(x['assigned'] for x in rows),'motor_ticks':sum(x['motor_ticks'] for x in rows),'numeric_study_coordinates':len(seen),'original_files':sum(x['custody']['files'] for x in rows),'original_bytes':sum(x['custody']['bytes'] for x in rows)};need(totals==r['expected_totals'],'corpus totals differ')
    return {'schema':'i3-internal-six-cohort-ledger/v1','registry_sha256':h(raw),'status':'SIX_DISTINCT_INTERNAL_DEV_COLD_REPORTS_BYTE_IDENTICAL','totals':totals,'studies':rows,'scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED','combined_gate':'NONE','scope':'Local readback of previously independently Git-restored originals. Not a new remote attestation, native execution, pooled effect, or scientific admission.'}

def main(argv=None):
    p=argparse.ArgumentParser();p.add_argument('repo');p.add_argument('registry');p.add_argument('roots');p.add_argument('output');a=p.parse_args(argv);r=audit(a.repo,a.registry,a.roots);out=Path(a.output);need(out.is_absolute() and out.parent.resolve()==out.parent and not out.exists(),'fresh output required');b=canon(r)
    with out.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
    print(h(b),json.dumps(r['totals'],sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
