"""Read-only final operator preclaim; makes durable local canonical handoff.
It never creates a remote claim, opens the native root or executes a life.
"""
import json,sys,subprocess
from pathlib import Path
from .ref_read import read_remote_refs
from urllib.request import build_opener,Request,HTTPRedirectHandler
from .contract import STUDY,CLAIM_REF,ORIGINALS_REF,canon,h,validate_binding,need
from .prepare_claim import canonical_read,prior_refs
from .scan_history import refs_from,validate_refs
from .plan import validate_plan_shape
from .pins import pins
from tools.i3_hydration_load_v2_dev.marker_handoff import writer,expected_from_inputs
from .launch_gate import local_review
from .preclaim_full_transport import review as full_readiness
from tools.i3_private_transition_dev.transport import verify_ci
REPO='josselin-orta-lab/individual-zero';API='https://api.github.com/repos/'+REPO;URL='https://github.com/'+REPO+'.git'
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*a,**k):return None
def get(url):
    with build_opener(NoRedirect()).open(Request(url,headers={'User-Agent':'i3-preclaim-review','Accept':'application/vnd.github+json'}),timeout=20) as r:
        need(r.status==200 and r.geturl()==url,'foreign response');raw=r.read(8*1024*1024+1);need(len(raw)<=8*1024*1024,'response bound');return json.loads(raw)
def verify(o,root,marker):
    o=Path(o);root=Path(root);need(o.is_absolute() and o.resolve()==o and root.is_absolute() and root.parent.resolve()==root.parent,'unsafe paths')
    need(not root.exists() and not root.is_symlink() and not Path(str(root)+'.preflight-git').exists() and not Path(str(root)+'.preflight-git').is_symlink(),'fresh root and preflight sibling required')
    pre=canonical_read((o/'LOCAL_MARKER_TREE.json').read_bytes());need(pre['status']=='LOCAL_MARKER_TREE_VERIFIED_NO_RESERVATION','local marker tree context')
    c=get(API+'/git/commits/'+marker)
    need(c['sha']==marker and c['tree']['sha']==pre['tree_sha'] and [p['sha'] for p in c['parents']]==[pre['parent']],'remote marker parent/tree differs')
    comp=get(API+'/compare/'+pre['parent']+'...'+marker)
    need(comp['ahead_by']==1 and comp['behind_by']==0 and len(comp['files'])==3 and {(f['filename'],f['status'],f['sha']) for f in comp['files']}=={(f['path'],'added',f['sha']) for f in pre['files']},'marker added file roster differs')
    raw=read_remote_refs()
    need(raw==(o/'CURRENT_REFS_AFTER.txt').read_bytes(),'refs changed after marker preparation')
    refs=refs_from(raw);validate_refs(refs,prior_refs())
    need(CLAIM_REF not in refs and ORIGINALS_REF not in refs,'reservation or original exists')
    p=(Path(STUDY)/'PLAN.json').read_bytes();b=(o/'claim-prep/BINDING.json').read_bytes();d=(o/'claim-prep/EXCLUSION_DELTA.json').read_bytes();m=(o/'claim-prep/CONSUMED_ONCE.json').read_bytes()
    plan=canonical_read(p);validate_plan_shape(plan)
    binding,delta=validate_binding(plan,p,b,d,pins(),h(str(root).encode()))
    need(refs['refs/heads/main']==pre['parent']==binding['prereg_commit'] and h(canon(refs))==delta['live_ref_snapshot_sha256'],'publication/refs identity differs')
    need(subprocess.check_output(['git','rev-parse','HEAD']).decode().strip()==pre['parent'] and not subprocess.check_output(['git','status','--porcelain']).strip(),'unclean publication checkout')
    payloads={'BINDING.json':b,'EXCLUSION_DELTA.json':d,'CONSUMED_ONCE.json':m}
    need(len(pre['files'])==3 and {f['relative'] for f in pre['files']}==set(payloads)
         and all(h(payloads[f['relative']])==f['sha256'] and len(payloads[f['relative']])==f['bytes'] for f in pre['files']),'marker bytes differ from local tree')
    publication_tree=subprocess.check_output(['git','rev-parse','HEAD^{tree}']).decode().strip()
    readiness,ci_review=full_readiness(plan=plan,plan_raw=p,binding_raw=b,delta_raw=d,marker_raw=m,marker=marker,marker_tree=pre['tree_sha'],pub_tree=publication_tree,claim=o,root=root,transport_pins=pins(),read_refs=read_remote_refs,verify_ci=verify_ci,read_quota=lambda:get('https://api.github.com/rate_limit')['resources']['core']['remaining'])
    expected=expected_from_inputs(marker,p,b,d,m)
    sha=writer(o/'EXPECTED_MARKER.json',expected)
    # EXACT same read, byte checks, pinned source regeneration and local gate
    # that the actual runner MUST use, BEFORE any consumed ref may be created.
    actual,bb,dd=local_review(Path.cwd().resolve(),o,marker,root)
    need(actual==expected and bb==binding and dd==delta,'shared preclaim/runner byte gate differs')
    need(read_remote_refs()==raw,'live refs changed during shared local gate')
    return {'status':'PRECLAIM_CANONICAL_HANDOFF_AND_SHARED_LOCAL_GATE_VERIFIED_NOT_CONSUMED','expected':expected,'expected_marker_file_sha256':sha,'public_core_remaining':ci_review['remaining_public_core_quota'],'pre_reservation_ci':ci_review,'full_transport_readiness':readiness}
if __name__=='__main__':
    claim,root,marker=sys.argv[1:]
    print(canon(verify(claim,root,marker)).decode())
