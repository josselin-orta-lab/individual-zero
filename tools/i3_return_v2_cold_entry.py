"""Candidate separate trusted-main cold job entry, no native dispatch."""
from pathlib import Path
import os,sys,re
from tools import i3_return_v2_launch as L
from tools import i3_return_v2_dispatch as D
from tools import i3_return_v2_cold_publish as C
from tools import i3_return_v2_custody_release as R
from tools import i3_return_v2_custody_packet as P
from tools.i3_return_v2_cold_release import download_release_asset
from tools.i3_return_v2_custody_http import ReleaseRead
from tools.i3_return_v2_dispatch_action.entry import split_credentials

def require(ok,msg):
    if not ok:raise PermissionError(msg)

def check_context(env,ctx):
    exact={'GITHUB_ACTIONS':'true','GITHUB_REPOSITORY':L.REPO,'GITHUB_EVENT_NAME':'workflow_dispatch','GITHUB_REF':'refs/heads/main','GITHUB_RUN_ATTEMPT':'1','GITHUB_WORKFLOW_REF':L.REPO+'/'+L.WORKFLOW+'@refs/heads/main','I3_CONFIRMATION':D.CONFIRM}
    require(all(env.get(k)==v for k,v in exact.items()),'foreign cold job context');run=env.get('GITHUB_RUN_ID','');head=env.get('GITHUB_SHA','');require(re.fullmatch(r'[1-9][0-9]*',run) and L.HEX.fullmatch(head) and ctx.get('run_id')==int(run) and ctx.get('launcher_commit')==head and ctx.get('run_attempt')==1 and ctx.get('event')=='workflow_dispatch' and ctx.get('repository')==L.REPO and ctx.get('workflow_ref')==exact['GITHUB_WORKFLOW_REF'] and str(ctx.get('python_version')).startswith('3.12.'),'cold run/source differs')
    t=Path(env.get('RUNNER_TEMP',''));w=Path(env.get('GITHUB_WORKSPACE',''));require(t.is_absolute() and t.is_dir() and t.resolve()==t and w.is_absolute() and w.resolve()==w==D.F.ROOT,'cold paths differ');require(env.get('GITHUB_TOKEN') and env.get('F1L_PROTECTION_AUDIT_TOKEN') and env['GITHUB_TOKEN']!=env['F1L_PROTECTION_AUDIT_TOKEN'],'cold release and audit credentials must differ')
    return t/('i3-return-v2-cold-'+run)

def verify_same_original_run(api,ctx):
    run=api.get(f"/actions/runs/{ctx['run_id']}");require(run.get('id')==ctx['run_id'] and run.get('head_sha')==ctx['launcher_commit'] and run.get('path')==L.WORKFLOW and run.get('event')=='workflow_dispatch' and run.get('run_attempt')==1 and run.get('repository',{}).get('full_name')==L.REPO,'cold workflow context differs')
    jobs=L.all_pages(api,f"/actions/runs/{ctx['run_id']}/jobs",'jobs');execution=[j for j in jobs if j.get('name')=='execute-native'];require(len(execution)==1 and execution[0].get('status')=='completed' and execution[0].get('conclusion') in ('success','failure','cancelled','timed_out'),'original writer job not terminal')
    rel=api.get('/releases/tags/'+R.TAG);target=rel['target_commitish'];R.eligible_release(rel,rel['id'],target,False);assets=L.all_pages(api,f"/releases/{rel['id']}/assets");need=[a for a in assets if a['name']=='REMOTE_RECEIPT.json'];require(len(assets)==5 and {a['name'] for a in assets}==R.ASSETS and len(need)==1,'raw asset roster differs');a=need[0];b=api.get(f"/releases/assets/{a['id']}",binary=True);require(len(b)==a['size'] and a['digest']=='sha256:'+C.h(b),'raw receipt bytes differ');r=P._strict(b);c=r['claim'];require(r['commit']==target and c['run_id']==ctx['run_id'] and c['run_attempt']==1 and c['launcher_commit']==ctx['launcher_commit'],'raw was not produced by this stopped writer job')
    R.verify_consumption(api,r,P.canonical(c));return target

class ColdJournal:
    def __init__(self,path):self.f=Path(path).open('xb')
    def __call__(self,row):
        require(row.get('operation') in ('CREATE_COLD_DRAFT','UPLOAD_COLD_ASSET','PUBLISH_COLD_DRAFT_ONCE') or row.get('status')=='IMMUTABLE_COLD_READBACK_ONLY','foreign cold journal row');raw=P.canonical(row);require(len(raw)<=8192,'cold journal bound');self.f.write(raw);self.f.flush();os.fsync(self.f.fileno())
    def close(self):self.f.close()

def main():
    env=split_credentials(os.environ)
    try:
        ctx=L.context();out=check_context(env,ctx);D.checkout_exact(ctx);require(not out.exists() and not out.is_symlink(),'cold output already exists; no retry');reader=L.GitHubRead(env['GITHUB_TOKEN'],env['F1L_PROTECTION_AUDIT_TOKEN']);target=verify_same_original_run(reader,ctx)
        assets,permit=C.prepare_readback_once(reader,lambda aid,path,size,digest:download_release_asset(env['GITHUB_TOKEN'],aid,path,size,digest),out);m=D.F.read_manifest(D.F.MANIFEST.read_bytes());api=ReleaseRead(reader,env['GITHUB_TOKEN']);journal=ColdJournal(out/'COLD_PUBLICATION_JOURNAL.jsonl')
        try:result=C.ColdPublisher(api,lambda commit:C.NarrowColdWriter(env['GITHUB_TOKEN'],commit),journal,m).run(assets,permit)
        finally:journal.close()
        require(result['target']==target,'cold target differs');L.write_once(out/'COLD_PUBLICATION_STATUS.json',result);print('I3_RETURN_V2_IMMUTABLE_COLD_READBACK_ONLY');return 0
    except BaseException as exc:
        print('I3_RETURN_V2_COLD_STOP_NO_RETRY:'+type(exc).__name__,file=sys.stderr);return 1
if __name__=='__main__':raise SystemExit(main())
