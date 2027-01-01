"""Actual operator entry, only for a newly reserved exact create-only marker.
Never creates the remote reservation and never retries a consumed one.
"""
import os,json,subprocess,sys
from pathlib import Path
from .ref_read import read_remote_refs
from .contract import STUDY,CLAIM_REF,ORIGINALS_REF,canon,h,need
from .launch_gate import local_review
from .prepare_claim import canonical_read
from .preclaim_source_ci_gate import verify_receipt
from .preclaim_full_transport import identity,verify_readiness,ci_receipt
from .scan_history import refs_from,validate_refs
from .prepare_claim import prior_refs
from .transport import URL,execute,write

def run(claim,root,marker):
    claim=Path(claim);root=Path(root);repo=Path.cwd().resolve()
    # Same gate already executed and verified before reservation. If a change
    # occurs meanwhile fail closed; never normalize/replace the handoff bytes.
    expected,b,delta=local_review(repo,claim,marker,root)
    plan=canonical_read((repo/STUDY/'PLAN.json').read_bytes())
    pre=claim/'PRECLAIM_RESULT.json';auth=claim/'LAUNCH_AUTHORIZATION.json';hand=claim/'EXPECTED_MARKER.json'
    for f in (pre,auth,hand):
        need(f.is_file() and not f.is_symlink() and f.resolve()==f and f.stat().st_mode&0o777==0o600,'unsafe private authorization receipt')
    pre_raw=pre.read_bytes();gate=canonical_read(pre_raw)
    need(gate['expected']==expected and gate['status']=='PRECLAIM_CANONICAL_HANDOFF_AND_SHARED_LOCAL_GATE_VERIFIED_NOT_CONSUMED','pre-reservation handoff receipt differs')
    need(canonical_read(auth.read_bytes())=={'status':'REMOTE_MARKER_CREATED_ONCE_AND_REFS_VERIFIED','marker_commit':marker,'preclaim_result_sha256':h(pre_raw),'expected_marker_sha256':h(hand.read_bytes())},'local launch authorization differs')
    tree=subprocess.check_output(['git','rev-parse','HEAD^{tree}']).decode().strip()
    marker_tree=canonical_read((claim/'LOCAL_MARKER_TREE.json').read_bytes())['tree_sha']
    need(set(gate)=={'status','expected','expected_marker_file_sha256','public_core_remaining','pre_reservation_ci','full_transport_readiness'},'full readiness receipt required')
    need(gate['expected_marker_file_sha256']==h(hand.read_bytes()),'handoff digest differs')
    readiness=verify_readiness(gate['full_transport_readiness'],identity(plan,b,delta,marker,marker_tree,tree))
    need(ci_receipt(plan,b,tree,readiness)==gate['pre_reservation_ci'],'full readiness and CI receipt differ')
    verify_receipt(plan,b,tree,gate['pre_reservation_ci'])
    need(gate['public_core_remaining']==gate['pre_reservation_ci']['remaining_public_core_quota'],'quota receipt differs')
    refs=refs_from(read_remote_refs())
    need(refs.get(CLAIM_REF)==marker and ORIGINALS_REF not in refs,'actual unique consumed ref differs')
    refs.pop(CLAIM_REF);validate_refs(refs,prior_refs())
    need(h(canon(refs))==delta['live_ref_snapshot_sha256'],'postclaim refs changed')
    # Durable create-only local intent. Any later failure consumes this attempt.
    write(claim/'RUNNER_ONCE_ENTERED.json',canon(expected|{'status':'RUNNER_ONCE_ENTERED_NO_RETRY'})+b'\n')
    d=claim/'claim-prep'
    return execute(repo/STUDY/'PLAN.json',d/'BINDING.json',d/'EXCLUSION_DELTA.json',d/'CONSUMED_ONCE.json',marker,root,readiness=readiness)
if __name__=='__main__':print(json.dumps(run(*sys.argv[1:]),sort_keys=True))
