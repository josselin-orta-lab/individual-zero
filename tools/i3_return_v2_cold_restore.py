"""Candidate independent stopped archive restoration; no native import or birth.

This is a local byte/readback boundary only. It does not authenticate remote
release/anchor provenance; the future cold caller must supply those proofs.
"""
from pathlib import Path
from hashlib import sha256
import io,os,tarfile
from tools import i3_return_v2_custody_packet as P

def need(ok,msg):
    if not ok:raise PermissionError(msg)
def h(b):return sha256(b).hexdigest()

def restore(raw,receipt_raw,dest):
    need(type(raw) is bytes and 0<len(raw)<=P.LIMIT_TOTAL,'archive bound')
    need(type(receipt_raw) is bytes and len(receipt_raw)<=65536,'receipt bound')
    receipt=P._strict(receipt_raw)
    need(receipt_raw==P.canonical(receipt) and receipt.get('status')=='LOCAL_SNAPSHOT_READBACK_ONLY' and receipt.get('originals_sha256')==h(raw) and receipt.get('originals_bytes')==len(raw),'raw receipt differs')
    dest=Path(dest);need(dest.is_absolute() and dest.parent.resolve()==dest.parent and dest.parent.is_dir() and not dest.exists() and not dest.is_symlink(),'new restore path required')
    observed={};total=0;summary_raw=None
    # First pass authenticates membership and hashes without extracting paths.
    with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as archive:
        for member in archive:
            name=member.name;need(member.isfile() and name not in observed and (P.allowed(name) or name in ('SNAPSHOT_INVENTORY.json','ANCHORS.json')) and 0<=member.size<=P.LIMIT_FILE,'foreign, linked, duplicate or oversized member')
            total+=member.size;need(total<=P.LIMIT_TOTAL and len(observed)<P.LIMIT_MEMBERS+4,'bounded archive required')
            b=archive.extractfile(member).read(member.size+1);need(len(b)==member.size,'truncated archive member');observed[name]={'bytes':len(b),'sha256':h(b)}
            if name=='SNAPSHOT_INVENTORY.json':summary_raw=b
    need(type(summary_raw) is bytes and h(summary_raw)==receipt['inventory_sha256'],'snapshot inventory seal differs')
    inv=P._strict(summary_raw);need(summary_raw==P.canonical(inv) and inv.get('unclassified')==[] and inv.get('data_files')=={k:v for k,v in observed.items() if k!='SNAPSHOT_INVENTORY.json'},'snapshot inventory membership differs')
    need({'OPERATIONAL_MANIFEST_V1.json','ALLOCATION_V2.json','INPUT_SHA256.json','RUN_BINDING.json','REMOTE_RECEIPT.json','ANCHORS.json'}<=set(observed),'required frozen/raw files missing')
    # Second pass writes exact members to a fresh isolated directory, never
    # tar.extract/extractall, symlinks, hardlinks or a live original store.
    dest.mkdir(mode=0o700,exist_ok=False)
    with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as archive:
        seen=set()
        for member in archive:
            name=member.name;need(member.isfile() and name in observed and name not in seen and member.size==observed[name]['bytes'],'restore membership differs');seen.add(name)
            target=dest/name
            need(target.is_absolute() and target.resolve().is_relative_to(dest) and not target.exists() and not target.is_symlink(),'unsafe or repeated restore target')
            target.parent.mkdir(mode=0o700,parents=True,exist_ok=True);need(target.parent.resolve()==target.parent,'restore parent changed')
            b=archive.extractfile(member).read(member.size+1);need(len(b)==observed[name]['bytes'] and h(b)==observed[name]['sha256'],'restore source bytes differ')
            with target.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
            need(target.is_file() and not target.is_symlink() and h(target.read_bytes())==observed[name]['sha256'],'restore readback differs')
        need(seen==set(observed),'missing restore member')
    return {'status':'STOPPED_RAW_RESTORATION_BYTES_ONLY','files':observed,'originals_sha256':h(raw),'originals_bytes':len(raw),'restored_bytes':total,'remote_authority':'NONE','scientific_verdict':'NOT_ISSUED'}
