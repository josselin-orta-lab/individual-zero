"""One shared local preclaim/runner byte gate; no network, claim or native life."""
from pathlib import Path
import subprocess
from .contract import STUDY,canon,h,validate_binding,marker_payload,need
from .prepare_claim import canonical_read
from tools.i3_hydration_load_v2_dev.marker_handoff import verify_inputs
from .plan import validate_plan_shape
from .pins import pins

def review_bytes(handoff,marker,root,plan_raw,binding_raw,delta_raw,marker_raw,transport_pins):
    expected=verify_inputs(handoff,marker,plan_raw,binding_raw,delta_raw,marker_raw)
    plan=canonical_read(plan_raw)
    b,d=validate_binding(plan,plan_raw,binding_raw,delta_raw,transport_pins,h(str(root).encode()))
    need(marker_raw==canon(marker_payload(plan,plan_raw,binding_raw,delta_raw,transport_pins,b['work_root_sha256']))+b'\n','marker payload differs')
    return expected,plan,b,d

def local_review(repo,claim,marker,root):
    repo=Path(repo);claim=Path(claim);root=Path(root)
    need(repo.is_absolute() and repo.resolve()==repo and Path.cwd().resolve()==repo and claim.is_absolute() and claim.resolve()==claim
         and root.is_absolute() and root.parent.resolve()==root.parent and not root.exists() and not root.is_symlink()
         and not Path(str(root)+'.preflight-git').exists() and not Path(str(root)+'.preflight-git').is_symlink(),'fresh paths required')
    d=claim/'claim-prep'
    inputs=((repo/STUDY/'PLAN.json').read_bytes(),(d/'BINDING.json').read_bytes(),(d/'EXCLUSION_DELTA.json').read_bytes(),(d/'CONSUMED_ONCE.json').read_bytes())
    expected,plan,b,delta=review_bytes(claim/'EXPECTED_MARKER.json',marker,root,*inputs,pins())
    validate_plan_shape(plan)
    need(subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,timeout=10).decode().strip()==b['prereg_commit']
         and not subprocess.check_output(['git','status','--porcelain'],cwd=repo,timeout=10).strip(),'unclean publication checkout')
    return expected,b,delta
