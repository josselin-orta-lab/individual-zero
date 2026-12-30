"""Pure prospective claim preparation; never writes a remote ref or runs life.

Exact reviewed historical ref snapshot and final pre-claim snapshot are both
mandatory. Only the known prereg PR branch creation and main squash may
change between snapshots; any other change needs new exclusion review.
"""
import json,re,sys
from pathlib import Path
from .contract import *
PREREG_REF='refs/heads/i3/private-transition-prereg-dev-20261231'
HISTORY_REFS=STUDY+'/HISTORY_REFS.json'

def parse_refs(raw):
    refs={}
    for line in raw.decode('ascii').splitlines():
        sha,ref=line.split('\t');need(hx(sha,H40) and ref.startswith(('refs/heads/','refs/tags/')) and ref not in refs,'invalid/duplicate ref')
        refs[ref]=sha
    need(bool(refs),'empty ref inventory');return refs
def validate_refs(refs):
    need(type(refs) is dict and bool(refs) and all(type(k) is str and k.startswith(('refs/heads/','refs/tags/')) and hx(v,H40) for k,v in refs.items()),'invalid ref inventory')
    need(CLAIM_REF not in refs and ORIGINALS_REF not in refs,'candidate claim or originals already exists')
    expected={p['claim_ref']:p['consumed_commit'] for p in PRIOR}
    expected.update({p['originals_ref']:p['original_commit'] for p in PRIOR})
    need(all(refs.get(k)==v for k,v in expected.items()),'prior original/claim ref differs')
    unresolved={k for k in refs if k.startswith('refs/heads/i3-dev-') and k.endswith(('-consumed-once','-originals')) and k not in expected}
    need(not unresolved,'unreviewed internal DEV operational claim')
def compare_ref_delta(before,after,source_commit,prereg_commit,ci_head):
    validate_refs(before);validate_refs(after)
    need(all(hx(x,H40) for x in (source_commit,prereg_commit,ci_head)) and before['refs/heads/main']==source_commit and after['refs/heads/main']==prereg_commit and PREREG_REF not in before and after.get(PREREG_REF) in (None,ci_head),'own prereg publication delta differs')
    got=[{'ref':k,'before':before.get(k),'after':after.get(k)} for k in sorted(set(before)|set(after)) if before.get(k)!=after.get(k)]
    want=[{'ref':'refs/heads/main','before':source_commit,'after':prereg_commit}]
    if PREREG_REF in after:want.append({'ref':PREREG_REF,'before':None,'after':ci_head})
    want=sorted(want,key=lambda x:x['ref'])
    need(exact(got,want),'unreviewed ref change since history scan; rescan required')
    return got
def prepare(plan_raw,history_raw,payload_raw,history_refs_raw,current_refs_raw,publication,ci_head,ci_run,prereg_pr,pins,root):
    p=json.loads(plan_raw);check_plan(p);need(plan_raw==canon(p)+b'\n','plan bytes')
    a=json.loads(history_raw);b=json.loads(payload_raw)
    need(history_raw==canon(a)+b'\n' and payload_raw==canon(b)+b'\n','scan bytes')
    n=digest(sorted(coordinate_set(p['units'])))
    need(a['status']=='NO_MATCH_REVIEWED_HISTORY' and b['status']=='NO_MATCH_IN_EXACT_RESTORED_PREVIOUS_TWELVE' and a['candidate_plan_sha256']==b['candidate_plan_sha256']==h(plan_raw) and a['candidate_numbers_sha256']==b['candidate_numbers_sha256']==n and a['candidate_numbers']==b['candidate_numbers']==80 and a['matching_blob_ids']==b['matches']==[],'actual scan reports not matching exact plan')
    old=json.loads(history_refs_raw);need(history_refs_raw==canon(old)+b'\n' and a['reviewed_live_ref_snapshot_sha256']==h(canon(old)) and a['reviewed_live_refs']==len(old),'historical ref snapshot differs')
    current=parse_refs(current_refs_raw);changes=compare_ref_delta(old,current,p['source_lock']['source_commit'],publication,ci_head)
    root=Path(root);need(root.is_absolute() and root.parent.resolve()==root.parent and not root.exists() and not root.is_symlink(),'fresh private root required')
    need(type(ci_run) is int and ci_run>0 and type(prereg_pr) is int and prereg_pr>0 and type(pins) is dict and bool(pins) and all(hx(x) for x in pins.values()),'CI run/pin identity')
    d={'schema':'i3-private-transition-exclusions/v1','status':'NO_CONFLICT_IN_REVIEWED_SCOPE','global_freshness':'NOT_ESTABLISHED','assigned':assigned(p['units']),'unresolved_operational_claims':[],'matching_blob_ids':[],'live_claim_ref_absent':True,'live_originals_ref_absent':True,'prior_completed_studies':PRIOR,'live_ref_snapshot_sha256':h(canon(current)),'history_scan_sha256':h(history_raw),'history_ref_snapshot_sha256':h(canon(old)),'history_refs_file_sha256':h(history_refs_raw),'reviewed_ref_changes':changes,'restored_payload_scan_sha256':h(payload_raw)}
    dr=canon(d)+b'\n'
    bind={'schema':'i3-private-transition-binding/v1','scope':'INTERNAL_DEV_ONLY','prereg_commit':publication,'prereg_pr':prereg_pr,'ci_head':ci_head,'ci_run':ci_run,'run_attempt':1,'source_commit':p['source_lock']['source_commit'],'manifest_sha256':h(plan_raw),'transport_pins':pins,'exclusion_delta_sha256':h(dr),'work_root_sha256':h(str(root).encode())}
    br=canon(bind)+b'\n';mr=canon(marker_payload(p,plan_raw,br,dr,pins,root))+b'\n';validate_binding(p,plan_raw,br,dr,pins,root)
    return br,dr,mr
if __name__=='__main__':
    from .transport import pins
    plan,history,payload,oldrefs,newrefs,publication,head,run,pr,root,out=sys.argv[1:]
    args=[Path(x).read_bytes() for x in (plan,history,payload,oldrefs,newrefs)]
    br,dr,mr=prepare(*args,publication,head,int(run),int(pr),pins(),root)
    d=Path(out);need(d.is_absolute() and d.parent.resolve()==d.parent and not d.exists(),'fresh local claim-preparation directory')
    d.mkdir(mode=0o700)
    for n,b in [('BINDING.json',br),('EXCLUSION_DELTA.json',dr),('CONSUMED_ONCE.json',mr)]:
        with (d/n).open('xb') as f:f.write(b)
    print(canon({'status':'PREPARED_NOT_CONSUMED','binding_sha256':h(br),'delta_sha256':h(dr),'marker_sha256':h(mr)}).decode())
