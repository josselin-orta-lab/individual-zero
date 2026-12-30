"""Candidate trusted-main assembly for Return V2. No workflow invokes it yet.

Only an admitted workflow with exact frozen inputs, protection and custody may
call this function. Do not expose it as a CLI or a PR job. The existing public
CLI remains GET-only. Every staged path and adapter is fixed, not user supplied.
"""
from hashlib import sha256
from pathlib import Path
import json,os,re,subprocess
from tools import i3_return_v2_launch as L
from tools import i3_return_v2_operational_manifest as F
from tools.i3_return_v2_custody import actions_custody
from tools.i3_return_v2_custody_http import NarrowRawWriter
from tools.i3_return_v2_custody_sdk_bridge import RUNTIME_ENV

HELPER_SHA='099aec633c31ef66a362ec868103e6bd9e7a5242fc6b0f5e1145d2a135c1edcd'
LOCK_SHA='e38bd7a7d1f64dc9b04eaa4fe9bfd4c56c5aba7344bb1330d81a9d22fa2288c6'
CONFIRM='CONSUME_FROZEN_RETURN_V2_ONCE'
HEX256=re.compile(r'[0-9a-f]{64}\Z')
def require(ok,msg):
    if not ok:raise PermissionError(msg)
def h(b):return sha256(b).hexdigest()
def exact_context(env,ctx,ci_run,artifact,delta_sha,confirmation):
    # No local, fork, PR, re-run, ambiguous arguments or alternate workflow path.
    need={'GITHUB_ACTIONS':'true','GITHUB_REPOSITORY':L.REPO,'GITHUB_EVENT_NAME':'workflow_dispatch','GITHUB_REF':'refs/heads/main','GITHUB_RUN_ATTEMPT':'1','GITHUB_WORKFLOW_REF':L.REPO+'/'+L.WORKFLOW+'@refs/heads/main'}
    require(all(env.get(k)==v for k,v in need.items()),'trusted main first-attempt dispatch required')
    require(confirmation==CONFIRM and type(ci_run) is int and ci_run>0 and type(artifact) is int and artifact>0 and type(delta_sha) is str and HEX256.fullmatch(delta_sha),'explicit fixed one-shot parameters required')
    head=env.get('GITHUB_SHA');run=env.get('GITHUB_RUN_ID','')
    require(type(head) is str and L.HEX.fullmatch(head) and re.fullmatch(r'[1-9][0-9]*',run) and ci_run!=int(run),'wrong source or CI identity')
    require(ctx.get('repository')==L.REPO and ctx.get('event')=='workflow_dispatch' and ctx.get('ref')=='refs/heads/main' and ctx.get('workflow_ref')==need['GITHUB_WORKFLOW_REF'] and ctx.get('run_id')==int(run) and ctx.get('run_attempt')==1 and ctx.get('launcher_commit')==head and str(ctx.get('python_version')).startswith('3.12.'),'runtime context differs')
    workspace=Path(env.get('GITHUB_WORKSPACE',''));temp=Path(env.get('RUNNER_TEMP',''))
    require(workspace.is_absolute() and workspace.resolve()==workspace==F.ROOT and temp.is_absolute() and temp.resolve()==temp and temp.is_dir() and workspace not in temp.parents and temp not in workspace.parents,'runner paths differ')
    tokens=[env.get(n) for n in ('GITHUB_TOKEN','F1L_PROTECTION_AUDIT_TOKEN','ACTIONS_RUNTIME_TOKEN')]
    require(all(type(t) is str and t and '\n' not in t and '\r' not in t for t in tokens) and len(set(tokens))==3,'separate repository-write, admin-GET and runtime credentials required')
    # Return paths only; credentials remain in the caller's trusted process.
    paths={'parent':temp/'i3-return-v2','root':temp/'i3-return-v2'/run,'staging':temp/('i3-return-v2-staging-'+run),'snapshot':temp/('i3-return-v2-snapshot-'+run),'fallback':temp/('i3-return-v2-fallback-'+run)}
    require(not paths['parent'].is_symlink() and (not paths['parent'].exists() or paths['parent'].is_dir()) and all(not p.exists() and not p.is_symlink() for k,p in paths.items() if k!='parent'),'existing work path; no retry')
    return paths

def sdk_environment(env):
    # Only the whitelist accepted by the existing SDKBridge survives. Never
    # pass either repository or privileged audit credential to Node uploads.
    return {k:env[k] for k in RUNTIME_ENV if k in env}

def checkout_exact(ctx):
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=F.ROOT,text=True).strip()
    tracked=subprocess.check_output(['git','status','--porcelain','--untracked-files=normal','-z'],cwd=F.ROOT,text=True)
    entries=[x for x in tracked.split('\0') if x]
    require(head==ctx['launcher_commit'] and all(x=='?? tools/i3_return_v2_sdk/node_modules/' for x in entries),'checkout differs')
    helper=F.ROOT/'tools/i3_return_v2_sdk/helper.mjs';lock=helper.parent/'package-lock.json'
    require(helper.is_file() and not helper.is_symlink() and lock.is_file() and not lock.is_symlink() and h(helper.read_bytes())==HELPER_SHA and h(lock.read_bytes())==LOCK_SHA,'SDK helper/lock pin differs')
    return helper

def materialize_bundle(reader,report,m,path):
    # The complete preflight read **all four** exact immutable preregistration
    # assets. Recover only the same inner evidence asset by its verified ID.
    require(report.get('status')=='PREFLIGHT_COMPLETE_NOT_CONSUMED' and report.get('blockers')==[] and report.get('binding') is not None,'complete fresh preflight required')
    prereg=report['checks']['preregistration'];value=prereg['value'];rows=value['assets'];custody=m['custody']
    require(prereg['status']=='PASS' and value.get('resolved_commit')==L.PUBLICATION and type(value.get('release_id')) is int and value['release_id']>0 and len(rows)==len(custody['prereg_assets']) and {r['name'] for r in rows}==set(custody['prereg_assets']) and len({r['id'] for r in rows})==len(rows),'unverified preregistration roster')
    r=next(q for q in rows if q['name']=='OPERATIONAL_EVIDENCE.zip')
    require(type(r['id']) is int and r['id']>0 and r['sha256']==custody['input_bundle_sha256'] and r['bytes']==custody['input_bundle_bytes'],'exact frozen evidence identity differs')
    raw=reader.get(f"/releases/assets/{r['id']}",binary=True)
    require(type(raw) is bytes and len(raw)==r['bytes'] and h(raw)==r['sha256'],'frozen evidence changed on retrieval')
    path=Path(path);require(path.name=='OPERATIONAL_EVIDENCE.zip' and path.is_absolute() and path.parent.resolve()==path.parent and path.parent.is_dir() and not path.is_symlink(),'private evidence path differs')
    with path.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    verification=F.verify(path)
    require(verification.get('input_evidence')=='BYTES_RECHECKED' and verification.get('launch_authority')=='NONE','frozen evidence verification failed')
    return {'release_id':value['release_id'],'asset_id':r['id'],'bytes':len(raw),'sha256':h(raw)}

class Journal:
    def __init__(self,path):
        self.path=Path(path);self.file=self.path.open('xb');self.rows=[]
    def __call__(self,row):
        require(type(row) is dict and (row.get('operation') in ('CREATE_DRAFT','UPLOAD_ASSET','PUBLISH_DRAFT_ONCE') or row.get('status')=='IMMUTABLE_RAW_READBACK'),'foreign journal event')
        raw=L.canonical(row)+b'\n';require(len(raw)<=8192,'oversized journal row');self.file.write(raw);self.file.flush();os.fsync(self.file.fileno());self.rows.append(json.loads(raw))
    def close(self):self.file.close()

def dispatch(env,*,ci_run,artifact,delta_sha,confirmation,node):
    """One trusted composition; requires genuine preflight, never a fallback launch.

    This callable is deliberately not exposed by the read-only CLI or workflow.
    Its boundary tests replace transports, not the policy, and cannot run lives.
    """
    ctx=L.context();paths=exact_context(env,ctx,ci_run,artifact,delta_sha,confirmation);helper=checkout_exact(ctx)
    node=Path(node);require(node.is_absolute() and node.resolve()==node and node.is_file() and os.access(node,os.X_OK),'exact Node executable required')
    repo_token=env['GITHUB_TOKEN'];audit_token=env['F1L_PROTECTION_AUDIT_TOKEN']
    reader=L.GitHubRead(repo_token,audit_token);delta=L.remote_delta(reader,artifact,delta_sha)
    report=L.audit_live(reader,ctx,ci_run=ci_run,delta=delta)
    require(report.get('status')=='PREFLIGHT_COMPLETE_NOT_CONSUMED' and not report['blockers'] and report['binding'] is not None,'preflight blocked before any reservation')
    m=F.read_manifest(F.MANIFEST.read_bytes());paths['parent'].mkdir(mode=0o700,exist_ok=True);require(paths['parent'].resolve()==paths['parent'],'parent changed');paths['staging'].mkdir(mode=0o700,exist_ok=False)
    evidence=paths['staging']/'OPERATIONAL_EVIDENCE.zip';receipt=materialize_bundle(reader,report,m,evidence);L.write_once(paths['staging']/'INPUT_RECEIPT.json',receipt)
    journal=Journal(paths['staging']/'RAW_PUBLICATION_JOURNAL.jsonl')
    try:
        anchor,preserve=actions_custody(root=paths['root'],output=paths['snapshot'],fallback_output=paths['fallback'],evidence_bundle=evidence,run_id=ctx['run_id'],launcher_commit=ctx['launcher_commit'],reader=reader,asset_token=repo_token,writer_factory=lambda target:NarrowRawWriter(repo_token,target),journal=journal,node=node,helper=helper,helper_sha=HELPER_SHA,lock_sha=LOCK_SHA,env=sdk_environment(env))
        # launch_once repeats a *fresh* full live audit and exclusive marker
        # creation; a prior successful report cannot serve as a lease.
        writer=L.GitHubWriter(repo_token,audit_token)
        rows=L.launch_once(writer,paths['root'],ci_run=ci_run,delta=delta,publish_anchor=anchor,preserve_raw=preserve)
        outcome=journal.rows[-1] if journal.rows else {}
        require(outcome.get('status')=='IMMUTABLE_RAW_READBACK' and len(rows)==16 and all(r['custody']=='ANCHOR_ACKNOWLEDGED' for r in rows),'raw custody or anchors incomplete; no retry')
        return {'status':'RETURN_V2_INTERNAL_RAW_READBACK_ONLY','assigned':16,'raw_release_id':outcome['release_id'],'publication_target':outcome['target'],'native_dispositions':rows,'scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED'}
    finally:journal.close()
