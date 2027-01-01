"""Create-only, stopped-root original inventory and cold outcome.

The caller must separately establish that the authorized runner has stopped.
Cold failure is preserved as an error classification, never promoted. No
network or native engine and no destructive or overwrite operations.
"""
import json,sys,stat,hashlib,os,re
from pathlib import Path
from .contract import canon,h,need
from .verify import verify

ROOT_FILES={'PLAN.json','BINDING.json','EXCLUSION_DELTA.json','REMOTE_MARKER.json','REMOTE_COMMIT.txt','DISPOSITIONS.json','STOP.json','COLD_REPORT.json','COLD_ERROR.json'}
UNIT_FILES={'ATTEMPT_ENTERED.json','ORIGINAL.json.gz','RECEIPT.json','PAIR.json'}
UNIT=re.compile(r'unit-(?:[0-9]{2}|[1-5][0-9]{2}|6[0-3][0-9])\Z');CLAIM=re.compile(r'[a-f0-9]{64}\Z')
def write_once(path,raw):
    with path.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:os.fsync(fd)
    finally:os.close(fd)
def allowed(rel):
    p=rel.parts
    if len(p)==1:return p[0] in ROOT_FILES
    if not UNIT.fullmatch(p[0]):return False
    if len(p)==2:return p[1] in UNIT_FILES
    return len(p)==3 and CLAIM.fullmatch(p[1]) is not None and p[2] in ('CLAIM.json','ENTERED.json')
def inventory(root):
    root=Path(root);need(root.is_dir() and root.resolve()==root and not root.is_symlink(),'unsafe original root')
    rows=[]
    for p in sorted(root.rglob('*')):
        s=p.lstat();need(not p.is_symlink() and p.resolve()==p,'unsafe original path')
        if stat.S_ISDIR(s.st_mode):
            rel=p.relative_to(root).parts
            need((len(rel)==1 and UNIT.fullmatch(rel[0])) or (len(rel)==2 and UNIT.fullmatch(rel[0]) and CLAIM.fullmatch(rel[1])),'unexpected original directory')
            continue
        rel=p.relative_to(root);need(stat.S_ISREG(s.st_mode) and allowed(rel) and 0<s.st_size<=64*1024*1024,'unexpected or oversized original');raw=p.read_bytes();s2=p.lstat()
        need(len(raw)==s.st_size and (s.st_dev,s.st_ino,s.st_size,s.st_ctime_ns,s.st_mtime_ns)==(s2.st_dev,s2.st_ino,s2.st_size,s2.st_ctime_ns,s2.st_mtime_ns),'original changed during read')
        rows.append({'path':rel.as_posix(),'bytes':len(raw),'sha256':h(raw),'git_blob_sha1':hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()})
    return {'schema':'i3-origin-perceptual-local-paid-skill-distinct-post-stop-originals-inventory/v1','classification':'INTERNAL_DEV_ORIGINALS_NO_EXTERNAL_ATTESTATION','files':rows,'total_bytes':sum(r['bytes'] for r in rows),'scientific_verdict':'NOT_ISSUED'}
def seal(root,external,*,writer_stopped):
    root=Path(root);need(writer_stopped is True and root.is_dir() and root.resolve()==root and not root.is_symlink(),'stopped private root required')
    need(all(not (root/n).exists() and not (root/n).is_symlink() for n in ('COLD_REPORT.json','COLD_ERROR.json','CUSTODY_INVENTORY.json')),'cold/inventory files already exist; do not overwrite')
    # Preflight membership before creating any new receipt.
    inventory(root)
    try:report=verify(root,external)
    except (ValueError,TypeError,KeyError,OSError,OverflowError) as exc:
        report={'schema':'i3-origin-perceptual-local-paid-skill-distinct-post-stop-cold-error/v1','status':'COLD_REJECTED_PRESERVE_RAW_NO_RETRY','exception_type':type(exc).__name__,'external_binding':external,'scientific_verdict':'NOT_ISSUED'}
        name='COLD_ERROR.json'
    else:name='COLD_REPORT.json'
    write_once(root/name,canon(report)+b'\n')
    inv=inventory(root);raw=canon(inv)+b'\n';write_once(root/'CUSTODY_INVENTORY.json',raw)
    return {'cold_status':report['status'],'cold_file':name,'cold_sha256':h((root/name).read_bytes()),'inventory_sha256':h(raw),'stored_files':len(inv['files'])+1,'stored_bytes':len(raw)+inv['total_bytes']}
if __name__=='__main__':
    root,expected,flag=sys.argv[1:];print(canon(seal(root,json.loads(Path(expected).read_bytes()),writer_stopped=flag=='--writer-stopped')).decode())
