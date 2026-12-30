"""Candidate always-step wrapper: emit only fixed emergency upload path."""
import os,sys
from pathlib import Path
from tools import i3_return_v2_emergency as E
from tools import i3_return_v2_launch as L
from tools.i3_return_v2_custody_http import download_actions_zip
from tools.i3_return_v2_dispatch_action.entry import split_credentials

def main():
    env=split_credentials(os.environ)
    try:
        p=E.paths(env);token=env['GITHUB_TOKEN'];reader=L.GitHubRead(token,None);run=reader.get(f"/actions/runs/{p['run']}");E.need(run.get('id')==p['run'] and run.get('head_sha')==p['head'] and run.get('path')==L.WORKFLOW and run.get('event')=='workflow_dispatch' and run.get('run_attempt')==1 and run.get('repository',{}).get('full_name')==L.REPO,'emergency workflow run differs')
        terminal=env.get('I3_WRITER_STEP_OUTCOME') in ('success','failure','cancelled');r=E.prepare_after_stop(env,reader,lambda aid,dest,size,digest:download_actions_zip(token,aid,dest,size,digest),writer_step_terminal=terminal)
        output=Path(env['GITHUB_OUTPUT']);E.need(output.is_absolute() and output.is_file() and not output.is_symlink() and output.resolve().is_relative_to(p['base']),'invalid GitHub output path')
        with output.open('a',encoding='utf-8') as f:
            f.write('ready='+('true' if r['upload_emergency'] else 'false')+'\n')
            if r['upload_emergency']:f.write('artifact_name='+r['artifact_name']+'\narchive='+str(p['emergency']/'fallback.tar.gz')+'\n')
        print(r['status']);return 0
    except BaseException as exc:
        print('I3_RETURN_V2_EMERGENCY_STOP_NO_RETRY:'+type(exc).__name__,file=sys.stderr);return 1
if __name__=='__main__':raise SystemExit(main())
