"""Additional independently authorized, read-only transport review before claim.

No remote ref is created here. An unreferenced marker may be fetched only
through the same explicitly permitted public repository; any denial aborts.
The actual post-claim transport repeats its own complete checks, unchanged.
"""
import subprocess
from pathlib import Path
from tools import i3_pre_reservation_transport_readiness_fixture as F
from .contract import CLAIM_REF,ORIGINALS_REF,STUDY,canon,h,need
from .prepare_claim import prior_refs,canonical_read
from .scan_history import refs_from,validate_refs
from .stops import REPORT_RAW
from . import transport as T
from .preclaim_source_ci_gate import verify_receipt as verify_ci_receipt

def identity(plan,binding,delta,marker,marker_tree,pub_tree):
    return {'publication_commit':binding['prereg_commit'],'publication_tree':pub_tree,
            'source_commit':plan['source_lock']['source_commit'],'source_tree':plan['source_lock']['ci_tree'],
            'plan_sha256':binding['manifest_sha256'],'coordinate_set_sha256':delta['coordinate_set_sha256'],
            'prior_registry_sha256':h(REPORT_RAW),'unreferenced_marker_commit':marker,
            'unreferenced_marker_tree':marker_tree,'expected_ref_snapshot_sha256':delta['live_ref_snapshot_sha256']}

def verify_readiness(receipt,expected):
    need(type(receipt) is dict and type(receipt.get('steps')) is list and len(receipt['steps'])==len(F.ORDER),'exact readiness roster')
    rows=receipt['steps']
    need(all(type(v) is dict and set(v)=={'phase','receipt'} and v['phase']==k for v,k in zip(rows,F.ORDER)),'readiness phase order')
    callbacks={row['phase']:(lambda e,v=row['receipt']:v) for row in rows}
    need(F.exact(receipt,F.check(expected,callbacks)),'readiness receipt differs')
    return receipt

def ci_receipt(plan,b,tree,readiness):
    rows={v['phase']:v['receipt'] for v in readiness['steps']}
    lock=plan['source_lock']
    r={'status':'PRE_RESERVATION_BOTH_EXACT_CI_RECHECKED_NO_CLAIM','scope':'ADDITIONAL_CHECK_NO_NATIVE_OR_RETRY',
       'source':{'run':lock['ci_run'],'head':lock['ci_head'],'commit':lock['source_commit'],'tree':rows['source_ci']['tree']},
       'publication':{'run':b['ci_run'],'head':b['ci_head'],'commit':b['prereg_commit'],'tree':rows['publication_ci']['tree']},
       'remaining_public_core_quota':rows['quota']['remaining'],'runner_ci_verification_still_required':True}
    return verify_ci_receipt(plan,b,tree,r)

def fetch_preclaim(path,marker,publication,refs):
    path=Path(path);need(path.is_absolute() and path.parent.resolve()==path.parent and not path.exists() and not path.is_symlink(),'fresh preclaim repository required')
    expected=prior_refs()|{'refs/heads/main':publication}
    validate_refs(refs,prior_refs())
    need(all(refs.get(k)==v for k,v in expected.items()),'prior/publication reference identity')
    path.mkdir(mode=0o700);T.fsync_dir(path.parent)
    subprocess.check_call(['git','init','--bare',str(path)],stdout=subprocess.DEVNULL,timeout=30)
    # Fetch only expected prior public refs plus the already-created unreferenced
    # prospective commit. This does not create, update or claim any remote ref.
    # An unadvertised-object or policy refusal is terminal for this review.
    local=lambda ref:'refs/check/'+ref.removeprefix('refs/')
    spec=[ref+':'+local(ref) for ref in sorted(expected)]+[marker+':refs/check/prospective-marker']
    subprocess.check_call(['git','--git-dir='+str(path),'fetch','--no-tags','--depth=2',T.URL,*spec],timeout=240)
    for k,v in expected.items():need(T.git(path,'rev-parse',local(k)+'^{commit}').decode().strip()==v,'fetched exact prior ref differs')
    need(T.git(path,'rev-parse','refs/check/prospective-marker^{commit}').decode().strip()==marker,'fetched prospective marker differs')
    return path

def review(*,plan,plan_raw,binding_raw,delta_raw,marker_raw,marker,marker_tree,pub_tree,claim,root,transport_pins,read_refs,verify_ci,read_quota):
    claim=Path(claim);root=Path(root)
    need(claim.is_absolute() and claim.resolve()==claim and root.is_absolute() and root.parent.resolve()==root.parent and not root.exists() and not root.is_symlink() and not Path(str(root)+'.preflight-git').exists(),'fresh distinct roots')
    b,d=T.validate_binding(plan,plan_raw,binding_raw,delta_raw,transport_pins,h(str(root).encode()))
    e=identity(plan,b,d,marker,marker_tree,pub_tree);snapshot={};fetched={}
    def source_ci(x):
        lock=plan['source_lock'];v=verify_ci(lock['ci_run'],lock['ci_head'],lock['source_commit'],lock['ci_tree'])
        return {'status':'READ_ONLY_EXACT_SOURCE_CI','commit':lock['source_commit'],'tree':v}
    def publication_ci(x):
        v=verify_ci(b['ci_run'],b['ci_head'],b['prereg_commit'],pub_tree)
        return {'status':'READ_ONLY_EXACT_PUBLICATION_CI','commit':b['prereg_commit'],'tree':v}
    def refs(x):
        raw=read_refs();r=refs_from(raw);validate_refs(r,prior_refs());need(r['refs/heads/main']==b['prereg_commit'],'publication ref differs')
        if not snapshot:snapshot.update(raw=raw,refs=r)
        else:need(snapshot['raw']==raw,'refs changed across readiness review')
        return {'status':'READ_ONLY_EXACT_REFS_OBSERVED','snapshot_sha256':h(canon(r)),'claim_absent':CLAIM_REF not in r,'originals_absent':ORIGINALS_REF not in r}
    def git_review(x):
        path=fetch_preclaim(claim/'PRECLAIM_GIT_REVIEW',marker,b['prereg_commit'],snapshot['refs'])
        mt=T.git(path,'rev-parse',marker+'^{tree}').decode().strip()
        need(mt==marker_tree,'unreferenced marker tree')
        T.verify_fetched(path,plan,plan_raw,binding_raw,delta_raw,marker_raw,marker,b['prereg_commit'],pub_tree,snapshot['refs'],b,d,transport_pins)
        fetched['path']=path
        return {'status':'READ_ONLY_EXACT_PRECLAIM_GIT_REVIEW','marker_commit':marker,'marker_tree':mt,'publication_commit':b['prereg_commit'],'publication_tree':pub_tree,'plan_sha256':h(plan_raw),'reserved':False,'native_root_created':root.exists()}
    def prior_review(x):
        T.verify_prior(fetched['path'],plan)
        return {'status':'READ_ONLY_EXACT_PRIOR_CORPUS_REVIEW','prior_registry_sha256':h(REPORT_RAW),'coordinate_set_sha256':d['coordinate_set_sha256'],'conflicts':[],'unresolved_claims':[]}
    def quota(x):return {'status':'READ_ONLY_QUOTA_OBSERVED','remaining':read_quota()}
    r=F.check(e,{'source_ci':source_ci,'publication_ci':publication_ci,'refs_before':refs,'git_fetch_review':git_review,'prior_corpus_review':prior_review,'refs_after':refs,'quota':quota})
    verify_readiness(r,e)
    return r,ci_receipt(plan,b,pub_tree,r)
