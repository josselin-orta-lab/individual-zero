"""Prospective internal DEV transport, actual one-shot claim required before life.

Fetch exact Git refs into a fresh private preflight repository rather than
spending one API request per pinned blob. Public read-only network access only;
the independent operator must create the exact remote marker first.
"""
import gzip
import json
import os
import subprocess
import sys
from pathlib import Path
from .ref_read import read_remote_refs
from .contract import *
from .plan import validate_plan_shape,spec_from_unit
from .prepare_claim import canonical_read,verify_reports,compare_ref_delta,prior_refs,HISTORY_REFS,candidate_bytes
from .scan_history import refs_from
from .pins import pins
from tools.i3_hydration_load_v2_dev.stopped_prior import STOP,OLD_STUDY,verify as verify_stopped
from tools.i3_origin_arrival_v2_dev.stopped_prior import ARRIVAL_STOP,ARRIVAL_STUDY,verify_arrival
from tools.i3_origin_personal_perceptual_local_paid_skill_dev.stops import THIRD,THIRD_STUDY,verify_third
from .stops import FOURTH,FOURTH_STUDY,verify_fourth
from .pair_cold import verify_pair
from .native_cold import verify_original
from tools.i3_private_transition_dev.verify import record as read_record
# These unchanged helpers authenticate actual CI and API origin. No runtime life import.
from tools.i3_private_transition_dev.transport import get,verify_ci,fsync_dir,write

REPO='josselin-orta-lab/individual-zero';URL='https://github.com/'+REPO+'.git'
MARKER=STUDY+'/CONSUMED_ONCE.json';PLAN_PATH=STUDY+'/PLAN.json';BINDING=STUDY+'/BINDING.json';DELTA=STUDY+'/EXCLUSION_DELTA.json'
HISTORY=STUDY+'/HISTORY_CANDIDATE_SCAN.json';PAYLOAD=STUDY+'/RESTORED_PAYLOAD_SCAN.json';CANDIDATE=STUDY+'/COORDINATE_CANDIDATE.json'


def current_refs(marker):
    raw=read_remote_refs()
    need(0<len(raw)<=1000000,'live ref byte bound')
    refs=refs_from(raw)
    need(refs.get(CLAIM_REF)==marker and ORIGINALS_REF not in refs and all(refs.get(k)==v for k,v in prior_refs().items()),'actual/prior refs changed')
    refs.pop(CLAIM_REF);return refs


def git(repo,*args):
    return subprocess.check_output(['git','--git-dir='+str(repo),*args],timeout=120)


def read_tree_blob(repo,commit,path,limit=4*1024*1024):
    need(hx(commit,H40) and not Path(path).is_absolute() and '..' not in Path(path).parts,'unsafe Git object request')
    obj=commit+':'+path
    need(git(repo,'cat-file','-t',obj).strip()==b'blob','not a Git blob')
    size=int(git(repo,'cat-file','-s',obj).strip());need(0<=size<=limit,'Git blob byte bound')
    raw=git(repo,'show',obj);need(len(raw)==size,'Git blob size differs');return raw


def fetch_exact(root,commit,publication,refs):
    preflight=root.parent/(root.name+'.preflight-git')
    need(preflight.parent.resolve()==preflight.parent and not preflight.exists() and not preflight.is_symlink(),'fresh preflight repository required')
    preflight.mkdir(mode=0o700)
    fsync_dir(preflight.parent)
    subprocess.check_call(['git','init','--bare',str(preflight)],stdout=subprocess.DEVNULL,timeout=30)
    expected=prior_refs()|{'refs/heads/main':publication,CLAIM_REF:commit}
    need(all((refs|get_marker(commit)).get(k)==v for k,v in expected.items()),'fetch expected refs do not match review')
    local=lambda ref:'refs/check/'+ref.removeprefix('refs/')
    spec=[ref+':'+local(ref) for ref in sorted(expected)]
    subprocess.check_call(['git','--git-dir='+str(preflight),'fetch','--no-tags','--depth=2',URL,*spec],timeout=240)
    for ref,sha in expected.items():
        need(git(preflight,'rev-parse',local(ref)+'^{commit}').decode().strip()==sha,'fetched exact reference differs '+ref)
    return preflight


def get_marker(commit):return {CLAIM_REF:commit}


def verify_prior(repo,plan):
    old=set()
    for p in PRIOR:
        raw=read_tree_blob(repo,p['original_commit'],p['plan_path'])
        need(h(raw)==p['plan_sha256'],'prior exact plan differs '+p['study']);q=canonical_read(raw)
        need(q['schema']==p['schema'] and len(q['units'])==p['units'],'prior plan identity')
        coords={u[k] for u in q['units'] for k in p['coordinate_fields']}
        need(len(coords)==p['distinct_numeric_coordinates'] and not old&coords and all(n256(v) for v in coords),'prior coordinate collision')
        old|=coords
    need(len(old)==6544,'completed prior coordinate count')
    # The stopped allocation is not a native corpus. Its exact remote marker and
    # stopped receipt remain one separately consumed coordinate namespace.
    for stopped,study,check in ((STOP,OLD_STUDY,verify_stopped),(ARRIVAL_STOP,ARRIVAL_STUDY,verify_arrival),(THIRD,THIRD_STUDY,verify_third),(FOURTH,FOURTH_STUDY,verify_fourth)):
        mark=stopped['claim_commit'];stop=stopped['stop_commit']
        need(git(repo,'rev-parse',mark+'^{tree}').decode().strip()==stopped['claim_tree'] and git(repo,'rev-parse',stop+'^{tree}').decode().strip()==stopped['stop_tree'],'stopped tree identities differ')
        hdr=git(repo,'cat-file','-p',stop).split(b'\n\n',1)[0].splitlines()
        need([v.split()[1].decode() for v in hdr if v.startswith(b'parent ')]==[mark],'stopped parent differs')
        changes=git(repo,'diff','--name-status','--no-renames',mark,stop).decode().splitlines()
        expected={'A\t'+study+'/'+p for p in stopped['files'] if p.startswith('stopped-before-native/')}
        need(set(changes)==expected and len(changes)==len(expected),'stopped added roster differs')
        need(not git(repo,'ls-tree','-r',stop,'--',study+'/originals'),'stopped allocation unexpectedly has originals')
        _,files=check(lambda rel:read_tree_blob(repo,stop,study+'/'+rel),old)
        for rel in stopped['files']:
            if not rel.startswith('stopped-before-native/'):
                need(read_tree_blob(repo,mark,study+'/'+rel)==files[rel],'consumed marker source bytes differ')
    new=coordinate_set(plan['units'])
    need(len(old)==8784 and len(new)==COORD_COUNT and not old&new,'prior/new coordinate collision')


def verify_remote_marker(plan,plan_raw,binding_raw,delta_raw,marker_raw,commit,root,transport_pins):
    need(hx(commit,H40),'marker commit')
    b,d=validate_binding(plan,plan_raw,binding_raw,delta_raw,transport_pins,h(str(root).encode()))
    need(marker_raw==canon(marker_payload(plan,plan_raw,binding_raw,delta_raw,transport_pins,b['work_root_sha256']))+b'\n','marker payload differs')
    ref=get('/git/ref/heads/'+CLAIM_REF.removeprefix('refs/heads/'))
    need(ref['ref']==CLAIM_REF and ref['object']['sha']==commit and ref['object']['type']=='commit','actual remote claim differs')
    publication=b['prereg_commit']
    pr=get('/pulls/'+str(b['prereg_pr']))
    need(pr.get('number')==b['prereg_pr'] and pr.get('state')=='closed' and pr.get('merged') is True
         and pr.get('merge_commit_sha')==publication and pr.get('head',{}).get('sha')==b['ci_head']
         and pr.get('head',{}).get('ref')==PREREG_REF.removeprefix('refs/heads/')
         and pr.get('base',{}).get('ref')=='main' and pr.get('base',{}).get('repo',{}).get('full_name')==REPO,'prereg merged PR identity differs')
    # Source engine commit is independent of the later prereg publication base.
    lock=plan['source_lock']
    verify_ci(lock['ci_run'],lock['ci_head'],lock['source_commit'],lock['ci_tree'])
    pub_tree=verify_ci(b['ci_run'],b['ci_head'],publication)
    current=current_refs(commit)
    need(h(canon(current))==d['live_ref_snapshot_sha256'] and current['refs/heads/main']==publication,'live refs changed after review')
    repo=fetch_exact(root,commit,publication,current)
    verify_fetched(repo,plan,plan_raw,binding_raw,delta_raw,marker_raw,commit,publication,pub_tree,current,b,d,transport_pins)
    verify_prior(repo,plan)
    need(exact(current_refs(commit),current),'live refs changed during Git preflight')
    return pub_tree,git(repo,'rev-parse',commit+'^{tree}').decode().strip()

def verify_fetched(repo,plan,plan_raw,binding_raw,delta_raw,marker_raw,commit,publication,pub_tree,current,b,d,transport_pins):
    """Common local byte/parent/tree/exclusion/pin review before or after claim."""
    need(git(repo,'rev-parse',publication+'^{tree}').decode().strip()==pub_tree,'fetched published tree differs from CI')
    # Use commit object parent headers even for shallow objects.
    def parents(c):
        raw=git(repo,'cat-file','-p',c);head=raw.split(b'\n\n',1)[0].splitlines()
        return [line.split()[1].decode() for line in head if line.startswith(b'parent ')]
    need(parents(commit)==[publication] and parents(publication)==[plan['prereg_base_commit']],'marker/prereg parent differs')
    changes=git(repo,'diff','--name-status','--no-renames',publication,commit).decode().splitlines()
    need(len(changes)==3 and set(changes)=={'A\t'+p for p in (MARKER,BINDING,DELTA)},'marker commit roster differs')
    for path,raw in ((MARKER,marker_raw),(BINDING,binding_raw),(DELTA,delta_raw),(PLAN_PATH,plan_raw)):
        need(read_tree_blob(repo,commit,path)==raw,'exact remote claim bytes differ '+path)
    need(read_tree_blob(repo,publication,PLAN_PATH)==plan_raw and read_tree_blob(repo,publication,CANDIDATE)==candidate_bytes(plan),'published plan/candidate differs')
    hist=read_tree_blob(repo,publication,HISTORY);pay=read_tree_blob(repo,publication,PAYLOAD)
    old_refs=read_tree_blob(repo,publication,HISTORY_REFS)
    need(h(hist)==d['history_scan_sha256'] and h(pay)==d['restored_payload_scan_sha256'] and h(old_refs)==d['history_refs_file_sha256'],'published scan byte pin')
    before,cs,ns=verify_reports(plan,hist,pay,old_refs)
    need(h(canon(before))==d['history_ref_snapshot_sha256'] and cs==d['candidate_sha256'] and ns==d['coordinate_set_sha256'],'scan scope differs')
    for p,digest_wanted in transport_pins.items():
        need(h(read_tree_blob(repo,publication,p))==digest_wanted,'published transport pin differs '+p)
    need(exact(compare_ref_delta(before,current,plan['prereg_base_commit'],publication,b['ci_head']),d['reviewed_ref_changes']),'reviewed publication delta differs')



def execute(plan_path,binding_path,delta_path,marker_path,marker_commit,root,*,readiness):
    plan_raw=Path(plan_path).read_bytes();plan=canonical_read(plan_raw);validate_plan_shape(plan)
    root=Path(root);need(root.is_absolute() and root.parent.resolve()==root.parent and not root.exists() and not root.is_symlink(),'fresh private root required')
    binding_raw=Path(binding_path).read_bytes();delta_raw=Path(delta_path).read_bytes();marker_raw=Path(marker_path).read_bytes()
    from .preclaim_full_transport import identity,verify_readiness
    local_b,local_delta=validate_binding(plan,plan_raw,binding_raw,delta_raw,pins(),h(str(root).encode()))
    need(type(readiness) is dict and type(readiness.get('identity')) is dict,'full preclaim readiness required')
    prem=readiness['identity']
    verify_readiness(readiness,identity(plan,local_b,local_delta,marker_commit,prem['unreferenced_marker_tree'],prem['publication_tree']))
    pub_tree,marker_tree=verify_remote_marker(plan,plan_raw,binding_raw,delta_raw,marker_raw,marker_commit,root,pins())
    verify_readiness(readiness,identity(plan,local_b,local_delta,marker_commit,marker_tree,pub_tree))
    root.mkdir(mode=0o700,exist_ok=False);fsync_dir(root.parent)
    for n,b in (('PLAN.json',plan_raw),('BINDING.json',binding_raw),('EXCLUSION_DELTA.json',delta_raw),('REMOTE_MARKER.json',marker_raw),('REMOTE_COMMIT.txt',(marker_commit+'\n').encode())):
        write(root/n,b)
    # First native entry import only after remote proof and durable root.
    from i3.runtime.life import run_life
    from i3.runtime.personal_perceptual_feedback_admission import Review,mint_after_transport_review
    rows=[{'unit':u['unit'],'status':'NOT_STARTED'} for u in plan['units']];previous=None
    try:
        for i,u in enumerate(plan['units']):
            d=root/f'unit-{i:02}';d.mkdir(mode=0o700);fsync_dir(root)
            write(d/'ATTEMPT_ENTERED.json',canon(u)+b'\n');rows[i]['status']='ATTEMPT_ENTERED'
            reviewed=review_for(plan,u,marker_commit,plan_raw,binding_raw,delta_raw);review=Review(**reviewed)
            ticket=mint_after_transport_review(root=d,review=review,expected_review_sha256=digest(reviewed))
            result=run_life(u['genome'],spec_from_unit(u),u['life_seed'],plan['horizon'],decision_policy=u['policy'],
                            protocol=plan['protocol'],admission=ticket,keep_trace=True,observer_decision_diagnostics=True,
                            observer_full_competition=True,observer_mind_digest=True)
            raw=canon(result)+b'\n';compressed=gzip.compress(raw,mtime=0);write(d/'ORIGINAL.json.gz',compressed)
            need(len(raw)<=plan['max_original_bytes_per_unit'] and len(compressed)<=plan['max_gzip_bytes_per_unit'],'native original exceeds bounds')
            restored=gzip.decompress((d/'ORIGINAL.json.gz').read_bytes());need(restored==raw,'original readback differs')
            local=d/review.key();claim,_=read_record(local/'CLAIM.json');entry,_=read_record(local/'ENTERED.json')
            expected=expected_for(plan,u,reviewed,claim,entry,h(raw));receipt=verify_original(restored,expected)
            receipt.update(gzip_sha256=h(compressed),raw_bytes=len(raw),gzip_bytes=len(compressed))
            write(d/'RECEIPT.json',canon(receipt)+b'\n');rows[i]['status']='SEALED_NATIVE_DEV'
            if i%2==0:previous=(restored,expected,u['arm'])
            else:
                need(previous is not None,'missing first arm')
                a,e,arm=previous
                pair=verify_pair(a,e,restored,expected) if arm==ARMS[0] else verify_pair(restored,expected,a,e)
                write(d/'PAIR.json',canon(pair)+b'\n');previous=None
    except BaseException as exc:
        write(root/'STOP.json',canon({'status':'STOP_NO_RETRY','exception_type':type(exc).__name__,'units':rows})+b'\n');raise
    finally:
        write(root/'DISPOSITIONS.json',canon(rows)+b'\n')
    return rows

if __name__=='__main__':raise SystemExit('Direct entry disabled; exact once-only operator handoff required.')
