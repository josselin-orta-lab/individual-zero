"""Actual operator entry, only for a newly reserved exact create-only marker.
Never creates the remote reservation and never retries a consumed one.
"""
import os,json,subprocess,sys
from pathlib import Path
from .contract import STUDY,CLAIM_REF,ORIGINALS_REF,canon,h,need
from .launch_gate import local_review
from .scan_history import refs_from,validate_refs
from .prepare_claim import prior_refs
from .transport import URL,execute,write

def run(claim,root,marker):
    claim=Path(claim);root=Path(root);repo=Path.cwd().resolve()
    # Same gate already executed and verified before reservation. If a change
    # occurs meanwhile fail closed; never normalize/replace the handoff bytes.
    expected,b,delta=local_review(repo,claim,marker,root)
    refs=refs_from(subprocess.check_output(['git','ls-remote','--refs','--heads','--tags',URL],timeout=45))
    need(refs.get(CLAIM_REF)==marker and ORIGINALS_REF not in refs,'actual unique consumed ref differs')
    refs.pop(CLAIM_REF);validate_refs(refs,prior_refs())
    need(h(canon(refs))==delta['live_ref_snapshot_sha256'],'postclaim refs changed')
    # Durable create-only local intent. Any later failure consumes this attempt.
    write(claim/'RUNNER_ONCE_ENTERED.json',canon(expected|{'status':'RUNNER_ONCE_ENTERED_NO_RETRY'})+b'\n')
    d=claim/'claim-prep'
    return execute(repo/STUDY/'PLAN.json',d/'BINDING.json',d/'EXCLUSION_DELTA.json',d/'CONSUMED_ONCE.json',marker,root)
if __name__=='__main__':print(json.dumps(run(*sys.argv[1:]),sort_keys=True))
