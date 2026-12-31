"""Pure binding preparation, no remote write and no native exposure."""
import json
from pathlib import Path
from .contract import *
from .scan_history import refs_from,validate_refs,BUNDLE_SHA
from .scan_payload import patterns
from tools.i3_hydration_load_v2_dev.stopped_prior import STOP,refs as stopped_refs

HISTORY_REFS=STUDY+'/HISTORY_REFS.json'

def prior_refs():
    return {k:v for p in PRIOR for k,v in ((p['claim_ref'],p['consumed_commit']),(p['originals_ref'],p['original_commit']))}|stopped_refs()

def compare_ref_delta(before,after,base,publication,head):
    expected=prior_refs()
    validate_refs(before,expected);validate_refs(after,expected)
    need(all(hx(x,H40) for x in (base,publication,head)) and before['refs/heads/main']==base
         and after['refs/heads/main']==publication and PREREG_REF not in before and after.get(PREREG_REF) in (None,head),'prereg publication ref delta')
    got=[{'ref':k,'before':before.get(k),'after':after.get(k)} for k in sorted(set(before)|set(after)) if before.get(k)!=after.get(k)]
    want=[{'ref':'refs/heads/main','before':base,'after':publication}]
    if PREREG_REF in after:want.append({'ref':PREREG_REF,'before':None,'after':head})
    need(exact(got,sorted(want,key=lambda x:x['ref'])),'unreviewed live ref change')
    return got

def canonical_read(raw):
    obj=json.loads(raw);need(raw==canon(obj)+b'\n','noncanonical input');return obj

def verify_reports(plan,history_raw,payload_raw,history_refs_raw):
    a=canonical_read(history_raw);b=canonical_read(payload_raw);refs=canonical_read(history_refs_raw)
    candidate=candidate_bytes(plan);cs=h(candidate);ns=h(canon(sorted(coordinate_set(plan['units'])))+b'\n')
    need(a['schema']=='i3-internal-dev-seventeen-plus-stopped-history-review/v1' and a['status']=='NO_MATCH_REVIEWED_HISTORY_ONLY'
         and a['candidate_sha256']==cs and a['coordinate_set_sha256']==ns and a['candidate_numbers']==COORD_COUNT
         and a['matching_blob_ids']==[] and a['global_freshness']=='NOT_ESTABLISHED' and a['historical_bundle_sha256']==BUNDLE_SHA
         and a['reviewed_live_ref_snapshot_sha256']==h(canon(refs)) and a['reviewed_live_refs']==len(refs)
         and a['reviewed_prior_internal_refs']==36 and a['reviewed_stopped_reservations']==1 and a['scope']=='FORENSIC_PLUS_VERIFIED_CURRENT_REFS_REACHABLE_GIT_ONLY_NOT_GLOBAL_OR_UNTRACKED_PAYLOAD'
         and a['patterns']==len({p for n in coordinate_set(plan['units']) for p in patterns(n)}) and all(type(a[k]) is int and a[k]>0 for k in
              ('forensic_bundle_heads','reachable_objects','blob_count','blob_bytes','patterns')),'history candidate scan differs')
    need(b['schema']=='i3-internal-dev-seventeen-plus-stopped-payload-exclusion-review/v1' and b['status']=='NO_MATCH_REVIEWED_RESTORED_PAYLOADS_ONLY'
         and b['candidate_sha256']==cs and b['coordinate_set_sha256']==ns and b['candidate_numbers']==COORD_COUNT
         and b['prior_coordinates']==1344 and exact(b['totals'],{'stored_files':2584,'stored_bytes':56107995,'decoded_originals':544,'decoded_original_bytes':338225574})
         and b['coordinate_conflicts']==b['matches']==[] and b['global_freshness']=='NOT_ESTABLISHED'
         and b['scope']=='EXACT_SEVENTEEN_RESTORED_NATIVE_CORPORA_PLUS_ONE_CONSUMED_STOP_NOT_LIVE_GIT_OR_GLOBAL_FRESHNESS','restored payload candidate scan differs')
    prior={p['study']:p for p in PRIOR};receipts=b['receipts']
    need(type(receipts) is list and len(receipts)==17 and {r['study'] for r in receipts}==set(prior)
         and all(r['original_commit']==prior[r['study']]['original_commit'] and r['inventory_sha256']==prior[r['study']]['inventory_sha256']
                 and r['decoded_originals']==prior[r['study']]['units'] and all(r[k]==prior[r['study']][k] for k in ('stored_files','stored_bytes','decoded_original_bytes')) for r in receipts),'prior inventory receipt roster')
    need(all(sum(r[k] for r in receipts)==b['totals'][k] for k in ('stored_files','stored_bytes','decoded_originals','decoded_original_bytes')),
         'prior inventory totals')
    stopped={'status':STOP['status'],'claim_commit':STOP['claim_commit'],'stop_commit':STOP['stop_commit'],
             'consumed_coordinates':160,'native_lives':0,'motor_ticks':0,'files':7,'stored_bytes':470437,
             'stop_receipt_sha256':STOP['files']['stopped-before-native/STOP_RECEIPT.json']['sha256']}
    need(exact(b['stopped_reservations'],[stopped]),'stopped reservation payload differs')
    validate_refs(refs,prior_refs())
    return refs,cs,ns

def prepare(plan_raw,history_raw,payload_raw,history_refs_raw,current_refs_raw,publication,ci_head,ci_run,prereg_pr,pins,root):
    p=canonical_read(plan_raw);check_plan(p)
    before,cs,ns=verify_reports(p,history_raw,payload_raw,history_refs_raw)
    current=refs_from(current_refs_raw)
    changes=compare_ref_delta(before,current,p['prereg_base_commit'],publication,ci_head)
    root=Path(root);need(root.is_absolute() and root.parent.resolve()==root.parent and not root.exists() and not root.is_symlink(),'fresh private root')
    need(type(ci_run) is int and ci_run>0 and type(prereg_pr) is int and prereg_pr>0 and type(pins) is dict and pins and all(hx(x) for x in pins.values()),'CI or pin identity')
    d={'schema':'i3-origin-arrival-parity-exclusions/v1','status':'NO_CONFLICT_IN_REVIEWED_SCOPE','global_freshness':'NOT_ESTABLISHED',
       'assigned':assigned(p['units']),'unresolved_operational_claims':[],'matching_blob_ids':[],'live_claim_ref_absent':True,'live_originals_ref_absent':True,
       'prior_completed_studies':PRIOR,'prior_stopped_reservations':[STOP],'live_ref_snapshot_sha256':h(canon(current)),
       'history_scan_sha256':h(history_raw),'history_ref_snapshot_sha256':h(canon(before)),
       'history_refs_file_sha256':h(history_refs_raw),'reviewed_ref_changes':changes,'restored_payload_scan_sha256':h(payload_raw),
       'candidate_sha256':cs,'coordinate_set_sha256':ns}
    dr=canon(d)+b'\n';root_sha=h(str(root).encode())
    b={'schema':'i3-origin-arrival-parity-binding/v1','scope':'INTERNAL_DEV_ONLY','prereg_commit':publication,'prereg_pr':prereg_pr,'ci_head':ci_head,
       'ci_run':ci_run,'run_attempt':1,'source_commit':SOURCE_LOCK['source_commit'],'prereg_base_commit':p['prereg_base_commit'],
       'manifest_sha256':h(plan_raw),'transport_pins':pins,'exclusion_delta_sha256':h(dr),'work_root_sha256':root_sha}
    br=canon(b)+b'\n';mr=canon(marker_payload(p,plan_raw,br,dr,pins,root_sha))+b'\n'
    validate_binding(p,plan_raw,br,dr,pins,root_sha)
    return br,dr,mr

if __name__=='__main__':
    import sys
    from .pins import pins
    plan,history,payload,oldrefs,newrefs,publication,head,run,pr,root,out=sys.argv[1:]
    args=[Path(x).read_bytes() for x in (plan,history,payload,oldrefs,newrefs)]
    br,dr,mr=prepare(*args,publication,head,int(run),int(pr),pins(),root)
    d=Path(out);need(d.is_absolute() and d.parent.resolve()==d.parent and not d.exists(),'fresh claim-prep directory')
    d.mkdir(mode=0o700)
    for n,b in [('BINDING.json',br),('EXCLUSION_DELTA.json',dr),('CONSUMED_ONCE.json',mr)]:
        with (d/n).open('xb') as f:f.write(b)
    print(canon({'status':'PREPARED_NOT_CONSUMED','binding_sha256':h(br),'delta_sha256':h(dr),'marker_sha256':h(mr)}).decode())
