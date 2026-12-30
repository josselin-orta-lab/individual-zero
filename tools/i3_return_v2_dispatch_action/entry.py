"""Layer isolating inherited credentials before any Git or SDK subprocess."""
import os,re,sys
from pathlib import Path
from tools import i3_return_v2_dispatch as D
from tools import i3_return_v2_launch as L
CREDENTIALS=('GITHUB_TOKEN','F1L_PROTECTION_AUDIT_TOKEN','ACTIONS_RUNTIME_TOKEN')
def split_credentials(environ):
    env=dict(environ)
    for key in CREDENTIALS:environ.pop(key,None)
    return env

def main():
    env=split_credentials(os.environ)
    try:
        args={'ci_run':int(env['I3_CI_RUN']),'artifact':int(env['I3_DELTA_ARTIFACT']),'delta_sha':env['I3_DELTA_SHA256'],'confirmation':env['I3_CONFIRMATION']}
        paths=D.exact_context(env,L.context(),**args)
        status=Path(env['RUNNER_TEMP'])/('i3-return-v2-dispatch-status-'+env['GITHUB_RUN_ID'])
        status.mkdir(mode=0o700,exist_ok=False)
    except (ValueError,TypeError,KeyError,OSError,PermissionError):
        print('I3_RETURN_V2_DISPATCH_CONTEXT_BLOCKED',file=sys.stderr);return 1
    try:
        result=D.dispatch(env,node=Path(env['I3_DISPATCH_NODE']),**args)
        # Public summary, no admin data, secret or raw trace printed.
        L.write_once(status/'DISPATCH_STATUS.json',{'status':result['status'],'assigned':result['assigned'],'raw_release_id':result['raw_release_id'],'publication_target':result['publication_target'],'scientific_verdict':'NOT_ISSUED'})
        print('I3_RETURN_V2_INTERNAL_RAW_READBACK_ONLY');return 0
    except BaseException as exc:
        # No retry and no claim that an interruption occurred before native.
        L.write_once(status/'DISPATCH_STATUS.json',{'status':'STOP_NO_RETRY_RECONCILE_MARKER_AND_CUSTODY','exception_type':type(exc).__name__,'scientific_verdict':'NOT_ISSUED'})
        print('I3_RETURN_V2_DISPATCH_STOP_NO_RETRY',file=sys.stderr);return 1
if __name__=='__main__':raise SystemExit(main())
