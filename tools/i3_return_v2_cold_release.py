"""Candidate separate, GET-only Return V2 immutable raw release reader.

Never publishes, consumes a reservation, or starts a life. The caller must
run on a fresh isolated computer after the original writer terminated.
"""
from pathlib import Path
from hashlib import sha256
from urllib.request import build_opener,Request
from urllib.error import HTTPError
import os,re,zipfile,zlib
from tools import i3_return_v2_launch as L
from tools import i3_return_v2_operational_manifest as F
from tools import i3_return_v2_custody_release as R
from tools import i3_return_v2_custody_packet as P
from tools import i3_return_v2_custody_anchor as A
from tools.i3_return_v2_custody_http import NoRedirect,headers,_storage_url,API,MAX_ASSET
from tools.i3_return_v2_cold_restore import restore

def need(ok,msg):
    if not ok:raise PermissionError(msg)
def h(b):return sha256(b).hexdigest()
def download_release_asset(token,aid,dest,size,digest,opener=None):
    need(type(token) is str and bool(token) and '\n' not in token and '\r' not in token,'read credential missing')
    need(type(aid) is int and aid>0 and type(size) is int and 0<size<=MAX_ASSET and type(digest) is str and R.SHA256.fullmatch(digest),'invalid asset identity')
    dest=Path(dest);part=dest.with_name(dest.name+'.part');need(dest.is_absolute() and dest.parent.resolve()==dest.parent and dest.parent.is_dir() and not dest.exists() and not dest.is_symlink() and not part.exists() and not part.is_symlink(),'new private asset path required')
    opener=opener or build_opener(NoRedirect());url=f'{API}/releases/assets/{aid}'
    try:
        try:response=opener.open(Request(url,headers=headers(token,'application/octet-stream'),method='GET'),timeout=120)
        except HTTPError as exc:
            try:
                need(exc.code in (301,302,307),'asset GET failed');url=exc.headers.get('Location','');need(_storage_url(url),'foreign storage redirect')
            finally:exc.close()
            response=opener.open(Request(url,method='GET'),timeout=120)
        with response,part.open('xb') as f:
            need(response.status==200 and response.geturl()==url,'asset response origin/status differs');n=0;d=sha256()
            while True:
                b=response.read(min(1024*1024,size+1-n))
                if not b:break
                n+=len(b);need(n<=size,'asset exceeds bound');d.update(b);f.write(b)
            need(n==size and d.hexdigest()==digest,'downloaded asset bytes differ');f.flush();os.fsync(f.fileno())
        os.link(part,dest);part.unlink();need(dest.stat().st_size==size and P.sha_stream(dest)==digest,'local asset readback differs')
        return {'id':aid,'bytes':size,'sha256':digest}
    except Exception:raise PermissionError('asset retrieval stopped; no content inference') from None

def fetch_raw(reader,download,out,m):
    """Fetch only exact named assets of the immutable frozen raw release."""
    out=Path(out);need(out.is_absolute() and out.parent.resolve()==out.parent and not out.exists() and not out.is_symlink(),'new raw download root')
    repo=reader.get('');need(repo.get('full_name')==L.REPO and repo.get('id')==A.REPO_ID,'repository identity differs')
    release=reader.get('/releases/tags/'+R.TAG);rid=release.get('id');target=release.get('target_commitish')
    need(type(rid) is int and rid>0 and type(target) is str and R.SHA1.fullmatch(target),'invalid raw release identity')
    R.eligible_release(release,rid,target,False)
    ref=reader.get('/git/ref/tags/'+R.TAG)['object']
    if ref.get('type')=='tag':ref=reader.get('/git/tags/'+ref['sha'])['object']
    need(ref.get('type')=='commit' and ref.get('sha')==target,'immutable raw tag target differs')
    listed=L.all_pages(reader,f'/releases/{rid}/assets');need(len(listed)==len(R.ASSETS) and {a['name'] for a in listed}==R.ASSETS and len({a['id'] for a in listed})==len(listed),'raw asset roster differs')
    for a in listed:
        need(type(a['id']) is int and a['id']>0 and a.get('state')=='uploaded' and type(a.get('size')) is int and 0<a['size']<=MAX_ASSET and isinstance(a.get('digest'),str) and re.fullmatch(r'sha256:[a-f0-9]{64}',a['digest']),'raw asset metadata differs')
    out.mkdir(mode=0o700,exist_ok=False);assets={};receipts=[]
    for a in sorted(listed,key=lambda a:a['name']):
        name=a['name'];dst=out/name;digest=a['digest'].split(':')[1];expected={'id':a['id'],'bytes':a['size'],'sha256':digest}
        need(download(a['id'],dst,a['size'],digest)==expected,'asset download receipt differs');b=dst.read_bytes();need(len(b)==a['size'] and h(b)==digest and not dst.is_symlink(),'asset readback differs');assets[name]=b;receipts.append({'name':name,**expected})
    expected={'manifest_sha256':F.MANIFEST_SHA256,'allocation_sha256':m['allocation']['sha256'],'batch_sha256':m['local_reservation']['commitment_sha256'],'source_commit':m['source']['engine_and_native_transport_commit']}
    claim,marker=R.bound_packet(assets,expected);need(claim['commit']==target,'raw release does not target consumed claim');R.verify_consumption(reader,claim,marker)
    R.eligible_release(reader.get(f'/releases/{rid}'),rid,target,False)
    return assets,{'release_id':rid,'target':target,'assets':receipts,'remote_consumed_marker_verified':True,'scope':'INTERNAL_IMMUTABLE_RAW_READBACK_ONLY'},claim

def fetch_prereg_evidence(reader,download,out,m):
    info=L.prereg_readback(reader,m);rows=info['assets'];r=next(x for x in rows if x['name']=='OPERATIONAL_EVIDENCE.zip');custody=m['custody']
    need(info['resolved_commit']==L.PUBLICATION and info['verification']['input_evidence']=='BYTES_RECHECKED' and r['sha256']==custody['input_bundle_sha256'] and r['bytes']==custody['input_bundle_bytes'],'exact prereg input differs')
    path=Path(out);need(path.is_absolute() and path.name=='OPERATIONAL_EVIDENCE.zip','fixed evidence filename required')
    need(download(r['id'],path,r['bytes'],r['sha256'])=={'id':r['id'],'bytes':r['bytes'],'sha256':r['sha256']},'prereg download readback differs')
    raw=path.read_bytes();need(len(raw)==r['bytes'] and h(raw)==r['sha256'],'prereg evidence changed');v=F.verify(path);need(v.get('input_evidence')=='BYTES_RECHECKED' and v.get('launch_authority')=='NONE','prereg evidence unverified');return raw

def restore_bound(assets,claim,remote,evidence,root,m):
    # The exact prereg evidence bytes must come from the approved immutable
    # prereg release; no reconstruction from manifest or local output.
    root=Path(root);r=restore(assets['ORIGINALS.tar.gz'],assets['RAW_SHA256.json'],root)
    for name in ('RUN_BINDING.json','REMOTE_RECEIPT.json','ANCHORS.json'):
        need((root/name).read_bytes()==assets[name],'detached release asset differs from restored copy')
    manifest=(root/'OPERATIONAL_MANIFEST_V1.json').read_bytes();allocation=(root/'ALLOCATION_V2.json').read_bytes();inputs=P.external_inputs(manifest,allocation,evidence)
    need((root/'INPUT_SHA256.json').read_bytes()==inputs['INPUT_SHA256.json'],'restored frozen input receipt differs')
    need(claim['commit']==remote['target'] and remote['remote_consumed_marker_verified'] is True,'raw release claim not bound')
    return r,allocation

def verified_anchors(reader,root,claim):
    """GET each original Actions anchor. Local ACK alone never qualifies."""
    root=Path(root);c=claim['claim'];run=c['run_id'];head=c['launcher_commit'];expected={};rows=[];seen=set()
    try:dispositions=P._strict((root/'DISPOSITIONS.json').read_bytes());need(len(dispositions)==16 and {d['unit'] for d in dispositions}==set(P.LABELS),'disposition roster differs');by={d['unit']:d for d in dispositions}
    except (OSError,ValueError,TypeError,KeyError):by={}
    ids=[d.get('acknowledgment',{}).get('artifact_id') for d in by.values() if type(d.get('acknowledgment')) is dict]
    repeated={i for i in ids if type(i) is int and ids.count(i)>1}
    for unit in P.LABELS:
        try:
            d=by[unit];ack=d['acknowledgment'];a=d['anchor'];path=root/('anchors/'+unit+'.json');raw=A.exact_anchor(path,a);receipt=(root/('units/'+unit+'/RECEIPT.json')).read_bytes()
            need(a['unit']==unit and a['run_id']==run and a['receipt_sha256']==h(receipt) and P._strict(receipt)['native_head']==a['native_head'],'local anchor/receipt relation differs')
            aid=ack['artifact_id'];need(type(aid) is int and aid>0 and aid not in seen and aid not in repeated and d['custody']=='ANCHOR_ACKNOWLEDGED' and ack['run_id']==run and ack['unit']==unit and ack['downloaded_anchor_sha256']==h(raw) and ack['run_attempt']==1,'anchor receipt differs');seen.add(aid)
            meta=reader.get(f'/actions/artifacts/{aid}');upload={'id':aid,'size':meta['size_in_bytes'],'digest':ack['artifact_zip_sha256']};observed,sha,zipsha=A.verify_uploaded(reader,name=A.artifact_name(run,unit),run_id=run,head=head,uploaded=upload,expected=raw)
            need(observed==aid and sha==h(raw) and zipsha==ack['artifact_zip_sha256'],'remote anchor readback differs');expected[unit]=a['receipt_sha256'];rows.append({'unit':unit,'status':'REMOTE_ANCHOR_VERIFIED','artifact_id':aid,'receipt_sha256':a['receipt_sha256']})
        except (OSError,ValueError,TypeError,KeyError,EOFError,OverflowError,zipfile.BadZipFile,zlib.error,L.RemoteError):rows.append({'unit':unit,'status':'ANCHOR_NOT_VERIFIED'})
    need(len(rows)==16,'assigned anchor roster differs')
    return expected,rows

def reduce_stopped(root,allocation,m,expected_receipts,anchors,restoration):
    """Call the existing frozen cold transport, never native producer."""
    from tools.i3_dev_native_archive import read_archived_return_batch
    root=Path(root);observed=restoration['files'];need(restoration['status']=='STOPPED_RAW_RESTORATION_BYTES_ONLY','restore proof differs')
    def check_bytes():
        members=list(root.rglob('*'));need(not any(p.is_symlink() for p in members),'restored copy contains a link')
        paths={p.relative_to(root).as_posix() for p in members if p.is_file()};need(paths==set(observed),'restored copy membership changed')
        for name,value in observed.items():
            p=root/name;need(p.is_file() and not p.is_symlink() and p.stat().st_size==value['bytes'] and P.sha_stream(p)==value['sha256'],'restored copy bytes changed')
    check_bytes();dirs={u:root/('units/'+u) for u in P.LABELS if (root/('units/'+u)).is_dir()};result=read_archived_return_batch(root/'batch',allocation=allocation,expected_allocation_sha256=m['allocation']['sha256'],expected_batch_sha256=m['local_reservation']['commitment_sha256'],unit_directories=dirs,expected_receipt_sha256=expected_receipts);check_bytes()
    return {'status':'RETURN_V2_COLD_INTERNAL_DEVELOPMENT_ONLY','remote_anchors':anchors,'result':result,'scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED'}

def prepare_cold(reader,download,out):
    """Produce exactly four local cold assets; never publishes or starts native.

    Call in a separate process/job, with a GET-only credential and fresh root.
    Raw release and detached per-unit anchors independently read from GitHub,
    then the stopped-store reader alone decides coverage in the fixed roster.
    """
    out=Path(out);need(out.is_absolute() and out.parent.resolve()==out.parent and out.parent.is_dir() and not out.exists() and not out.is_symlink(),'new isolated cold output required')
    m=F.read_manifest(F.MANIFEST.read_bytes());out.mkdir(mode=0o700,exist_ok=False)
    assets,remote,claim=fetch_raw(reader,download,out/'downloaded-raw',m)
    evidence=fetch_prereg_evidence(reader,download,out/'OPERATIONAL_EVIDENCE.zip',m)
    root=out/'restored';proof,allocation=restore_bound(assets,claim,remote,evidence,root,m)
    expected,anchors=verified_anchors(reader,root,claim)
    try:
        report=reduce_stopped(root,allocation,m,expected,anchors,proof)
    except (OSError,ValueError,TypeError,KeyError,EOFError,OverflowError,zipfile.BadZipFile,zlib.error):
        # Failure to authenticate a stopped batch is not evidence that all
        # assigned lives were absent or unattempted. Retain all 16 anchor rows
        # and a distinct incomplete readback status, no invented gate.
        report={'status':'RETURN_V2_COLD_BATCH_UNVERIFIED','remote_anchors':anchors,'result':None,'scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED'}
    destination=out/'cold-assets';destination.mkdir(mode=0o700,exist_ok=False)
    report.update(raw_release=remote,manifest_sha256=F.MANIFEST_SHA256,assigned=16,publication_authority='NONE')
    restore_report={'status':'INDEPENDENT_PROCESS_LOCAL_BYTES_READBACK_ONLY','raw_release':remote,'restoration':proof,'remote_anchor_count':len(expected),'scope':'INTERNAL_NOT_EXTERNALLY_ATTESTED'}
    log=('RETURN_V2_COLD_READBACK_ONLY\n'+f"Raw release ID: {remote['release_id']}\nVerified detached anchors: {len(expected)} / 16\nStatus: {report['status']}\nScientific verdict: NOT_ISSUED\n").encode()
    payload={'COLD_REPORT.json':P.canonical(report),'COLD_LOG.txt':log,'RESTORATION_REPORT.json':P.canonical(restore_report),'INPUT_SHA256.json':(root/'INPUT_SHA256.json').read_bytes()}
    need(set(payload)==set(m['custody']['cold_assets']),'frozen cold asset roster differs')
    for name,b in payload.items():P.write_once(destination/name,b);need((destination/name).read_bytes()==b,'cold local readback differs')
    return {'status':report['status'],'assigned':16,'remote_anchor_count':len(expected),'cold_assets':{n:{'sha256':h(b),'bytes':len(b)} for n,b in sorted(payload.items())},'publication_authority':'NONE','scientific_verdict':'NOT_ISSUED'}
