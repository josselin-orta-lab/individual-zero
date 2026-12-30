"""Candidate stopped-copy emergency retention after a trusted dispatch step.

This never re-invokes an SDK upload, a reservation or native execution. A
future `always()` job step may retain the one exact emergency file. Loss of
the entire runner remains an unresolved custody failure, not a proof of absence.
"""
from pathlib import Path
import tempfile,re,zipfile,stat,zlib
from datetime import datetime
from tools import i3_return_v2_launch as L
from tools import i3_return_v2_custody_packet as P
from tools import i3_return_v2_custody_release as R
from tools import i3_return_v2_custody_fallback as B
from tools.i3_return_v2_custody_anchor import REPO_ID

def need(ok,msg):
    if not ok:raise PermissionError(msg)

def paths(env):
    required={'GITHUB_ACTIONS':'true','GITHUB_REPOSITORY':L.REPO,'GITHUB_EVENT_NAME':'workflow_dispatch','GITHUB_REF':'refs/heads/main','GITHUB_RUN_ATTEMPT':'1','GITHUB_WORKFLOW_REF':L.REPO+'/'+L.WORKFLOW+'@refs/heads/main'}
    need(all(env.get(k)==v for k,v in required.items()),'foreign emergency context');run=env.get('GITHUB_RUN_ID','');head=env.get('GITHUB_SHA','');need(re.fullmatch(r'[1-9][0-9]*',run) and L.HEX.fullmatch(head),'bad emergency run identity');base=Path(env.get('RUNNER_TEMP',''));need(base.is_absolute() and base.is_dir() and base.resolve()==base,'runner temp differs')
    return {'run':int(run),'head':head,'base':base,'root':base/'i3-return-v2'/run,'status':base/('i3-return-v2-dispatch-status-'+run)/'DISPATCH_STATUS.json','fallback':base/('i3-return-v2-fallback-'+run),'emergency':base/('i3-return-v2-emergency-'+run)}

def raw_confirmed(reader,p):
    # The success status alone is not a remote custody proof.
    raw=p['status'].read_bytes();s=P._strict(raw);need(raw==P.canonical(s) and s['status']=='RETURN_V2_INTERNAL_RAW_READBACK_ONLY' and s['assigned']==16,'raw dispatch status differs')
    rid=s['raw_release_id'];target=s['publication_target'];need(type(rid) is int and rid>0 and R.SHA1.fullmatch(target),'raw release identity differs');R.eligible_release(reader.get(f'/releases/{rid}'),rid,target,False)
    t=reader.get('/git/ref/tags/'+R.TAG)['object']
    if t['type']=='tag':t=reader.get('/git/tags/'+t['sha'])['object']
    need(t['type']=='commit' and t['sha']==target,'raw tag differs');claim_ref=reader.get('/git/ref/heads/'+R.REF.removeprefix('refs/heads/'));need(claim_ref.get('ref')==R.REF and claim_ref['object']['sha']==target,'raw claim differs')
    listed=L.all_pages(reader,f'/releases/{rid}/assets');need(len(listed)==len(R.ASSETS) and {a['name'] for a in listed}==R.ASSETS and len({a['id'] for a in listed})==len(listed) and all(a.get('state')=='uploaded' and a['size']>0 and re.fullmatch(r'sha256:[a-f0-9]{64}',a.get('digest','')) for a in listed),'raw immutable asset roster differs')
    return True

def fallback_confirmed(reader,download,p):
    rpath=p['fallback']/'FALLBACK_RECEIPT.json';raw=rpath.read_bytes();r=P._strict(raw);need(raw==P.canonical(r) and r['status']=='ACTIONS_FALLBACK_READBACK_ONLY' and r['publication_authority']=='NONE','fallback receipt differs');a=r['artifact_id'];need(type(a) is int and a>0,'fallback artifact identity');meta=reader.get(f'/actions/artifacts/{a}');run=meta['workflow_run'];size=meta['size_in_bytes'];digest=r['artifact_zip_sha256'];expected=r['archive']
    need(meta.get('id')==a and meta.get('name')==f"i3-return-v2-{p['run']}-attempt1-fallback-raw" and meta.get('expired') is False and meta.get('digest')=='sha256:'+digest and meta.get('expires_at')==r['expires_at'] and run.get('id')==p['run'] and run.get('head_sha')==p['head'] and run.get('repository_id')==REPO_ID and run.get('head_repository_id')==REPO_ID and run.get('head_branch')=='main','fallback remote identity differs')
    expiry=datetime.fromisoformat(meta['expires_at'].replace('Z','+00:00'));created=datetime.fromisoformat(meta['created_at'].replace('Z','+00:00'));need(expiry.tzinfo is not None and created.tzinfo is not None and expiry>created,'fallback retention unknown')
    with tempfile.TemporaryDirectory(prefix='i3-fallback-check-',dir=p['base']) as d:
        out=Path(d)/'retrieved.zip';receipt=download(a,out,size,digest);need(receipt=={'id':a,'bytes':size,'sha256':digest},'fallback download receipt differs');need(out.is_file() and not out.is_symlink() and out.stat().st_size==size and P.sha_stream(out)==digest,'fallback ZIP differs')
        with zipfile.ZipFile(out) as z:
            entries=z.infolist();need(len(entries)==1 and entries[0].filename=='fallback.tar.gz' and not entries[0].is_dir() and not stat.S_ISLNK(entries[0].external_attr>>16) and entries[0].file_size==expected['bytes'] and not(entries[0].flag_bits&1),'fallback inner member differs');from hashlib import sha256
            h=sha256();n=0
            with z.open(entries[0]) as f:
                for chunk in iter(lambda:f.read(1024*1024),b''):
                    n+=len(chunk);need(n<=expected['bytes'],'fallback inner bound');h.update(chunk)
            need(n==expected['bytes'] and h.hexdigest()==expected['sha256'],'fallback exact inner differs')
    return True

def prepare_after_stop(env,reader,download,*,writer_step_terminal):
    p=paths(env);need(writer_step_terminal is True,'writer step not terminal; do not copy live store')
    # If existing durable raw or original fallback is still verifiably
    # available, do not create an additional emergency artifact.
    for test,name in ((lambda:raw_confirmed(reader,p),'RAW_IMMUTABLE_METADATA_CONFIRMED'),(lambda:fallback_confirmed(reader,download,p),'FALLBACK_REMOTE_READBACK_CONFIRMED')):
        try:
            if test():return {'status':name,'upload_emergency':False,'publication_authority':'NONE'}
        except (OSError,ValueError,TypeError,KeyError,EOFError,OverflowError,zlib.error,L.RemoteError,zipfile.BadZipFile):pass
    # Separate emergency phase/file; not a retry of SDK fallback or a release.
    # B.prepare_fallback records a missing root explicitly, never reconstructs.
    need(not p['emergency'].exists() and not p['emergency'].is_symlink(),'emergency copy already attempted')
    archive,expected=B.prepare_fallback(p['root'],p['emergency'],p['run'],'RAW_PRESERVATION_STOPPED')
    need(archive==p['emergency']/'fallback.tar.gz' and archive.is_file() and archive.stat().st_size==expected['bytes'] and P.sha_stream(archive)==expected['sha256'],'emergency archive bytes differ')
    return {'status':'EMERGENCY_STOPPED_COPY_READY_NO_PUBLICATION','upload_emergency':True,'archive':expected,'artifact_name':f"i3-return-v2-{p['run']}-attempt1-emergency-stopped-copy",'publication_authority':'NONE'}
