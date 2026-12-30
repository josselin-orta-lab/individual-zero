"""One-shot ordinary native DEV transport, only after exact real remote claim.

Importing this module never births or steps a life. Actual execution verifies
the entire review with public read-only GitHub, then one create-only local root
and one runtime ticket per predeclared arm. No retry or native continuation
after a fault. This program does not create remote refs.
"""
import base64,gzip,json,os,stat,subprocess,sys
from pathlib import Path
from urllib.request import build_opener,Request,HTTPRedirectHandler
from .contract import *
from .plan import validate_plan_shape,spec_from_unit
from .native_cold import verify_original
from .pair_cold import verify_pair
from .prepare_claim import HISTORY_REFS,PREREG_REF,compare_ref_delta
REPO='josselin-orta-lab/individual-zero'
MARKER=STUDY+'/CONSUMED_ONCE.json';PLAN_PATH=STUDY+'/PLAN.json';BINDING=STUDY+'/BINDING.json';DELTA=STUDY+'/EXCLUSION_DELTA.json';HISTORY=STUDY+'/HISTORY_CANDIDATE_SCAN.json';PAYLOAD=STUDY+'/RESTORED_PAYLOAD_SCAN.json'
PINS=tuple('tools/i3_private_transition_dev/'+n for n in ('__init__.py','design.py','prior.py','contract.py','plan.py','transport.py','native_cold.py','pair_cold.py','verify.py','scan_history.py','scan_prior_payload.py','prepare_claim.py','inventory.py'))+('tools/i3_optional_acquisition_dev/verify_native_transition_consumer.py','tools/i3_optional_acquisition_dev/verify_gate.py','tools/i3_optional_acquisition_dev/verify_settlement_chain.py','tools/i3_history_nonperiodic_support_dev/phase_contract.py')
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*a,**k):return None
def get(path):
    url='https://api.github.com/repos/'+REPO+path
    with build_opener(NoRedirect()).open(Request(url,headers={'Accept':'application/vnd.github+json','User-Agent':'i3-private-transition-dev'}),timeout=30) as r:
        need(r.status==200 and r.geturl()==url,'foreign or failed readback');raw=r.read(1000001);need(len(raw)<=1000000,'readback bound');return json.loads(raw)
def read_remote(path,commit):
    r=get('/contents/'+path+'?ref='+commit);need(r.get('encoding')=='base64' and r.get('path')==path,'remote content mismatch')
    return base64.b64decode(r['content'])
def canonical_read(b):
    obj=json.loads(b);need(b==canon(obj)+b'\n','noncanonical input');return obj
def pins():
    root=Path(__file__).resolve().parents[2];return {p:h((root/p).read_bytes()) for p in PINS}
def verify_ci(run,head,commit,expected_tree=None):
    ci=get('/actions/runs/'+str(run));need(ci['id']==run and ci['head_sha']==head and ci['event']=='pull_request' and ci['status']=='completed' and ci['conclusion']=='success' and ci['name']=='I3 proposal software checks' and ci['run_attempt']==1 and ci['repository']['full_name']==REPO,'CI receipt')
    jobs=get('/actions/runs/'+str(run)+'/jobs?per_page=100');need(type(jobs['jobs']) is list and jobs['total_count']==len(jobs['jobs'])<100,'incomplete CI')
    active=[j for j in jobs['jobs'] if j['conclusion']!='skipped'];need(len(active)==2 and {j['name'] for j in active}=={'I3 software (Python 3.11)','I3 software (Python 3.12)'} and all(j['status']=='completed' and j['conclusion']=='success' for j in active),'matrix not fully passed')
    a=get('/git/commits/'+head);b=get('/git/commits/'+commit)
    need(a['sha']==head and b['sha']==commit and hx(a['tree']['sha'],H40) and a['tree']['sha']==b['tree']['sha'] and (expected_tree is None or a['tree']['sha']==expected_tree),'tested/merged tree differs')
    return a['tree']['sha']
def live_refs(commit,prior_refs):
    raw=subprocess.check_output(['git','ls-remote','--heads','--tags','https://github.com/'+REPO+'.git'],timeout=30);need(0<len(raw)<=1000000,'ref bound');refs={}
    for line in raw.decode('ascii').splitlines():
        sha,ref=line.split('\t');need(hx(sha,H40) and ref.startswith(('refs/heads/','refs/tags/')) and ref not in refs,'invalid refs');refs[ref]=sha
    need(refs.pop(CLAIM_REF,None)==commit and ORIGINALS_REF not in refs and all(refs.get(k)==v for k,v in prior_refs.items()),'claim/original/prior refs changed')
    return refs
def check_prior(plan):
    old=set();refs={}
    for p in PRIOR:
        raw=read_remote(p['plan_path'],p['original_commit']);need(h(raw)==p['plan_sha256'],'prior plan raw differs');q=canonical_read(raw)
        need(q['schema']==p['schema'] and len(q['units'])==p['units'],'prior plan identity')
        coords={u[k] for u in q['units'] for k in ('index','seed')};need(len(coords)==p['distinct_numeric_coordinates'] and not old&coords and all(n256(v) for v in coords),'prior coordinate collision');old|=coords
        refs[p['claim_ref']]=p['consumed_commit'];refs[p['originals_ref']]=p['original_commit']
    new=coordinate_set(plan['units']);need(len(old)==464 and len(new)==80 and not old&new,'prior/new coordinate collision')
    return refs
def verify_reports(plan,plan_raw,delta,publication):
    candidate=sorted(coordinate_set(plan['units']));candidate_sha=digest(candidate)
    hist=read_remote(HISTORY,publication);pay=read_remote(PAYLOAD,publication);old_refs_raw=read_remote(HISTORY_REFS,publication);old_refs=canonical_read(old_refs_raw)
    need(h(hist)==delta['history_scan_sha256'] and h(pay)==delta['restored_payload_scan_sha256'] and h(old_refs_raw)==delta['history_refs_file_sha256'] and h(canon(old_refs))==delta['history_ref_snapshot_sha256'],'published scan/ref byte pin')
    a=canonical_read(hist);b=canonical_read(pay)
    from .scan_history import BUNDLE
    from .scan_prior_payload import INVENTORY
    need(a['status']=='NO_MATCH_REVIEWED_HISTORY' and a['candidate_plan_sha256']==h(plan_raw) and a['candidate_numbers']==80 and a['candidate_numbers_sha256']==candidate_sha and a['matching_blob_ids']==[] and a['global_freshness']=='NOT_ESTABLISHED' and a['historical_bundle_sha256']==BUNDLE and a['reviewed_live_ref_snapshot_sha256']==delta['history_ref_snapshot_sha256'] and a['reviewed_live_refs']==len(old_refs) and a['patterns']==400 and all(type(a[k]) is int and a[k]>0 for k in ('reviewed_live_refs','reachable_objects','blob_count','blob_bytes')),'history candidate scan differs')
    need(b['status']=='NO_MATCH_IN_EXACT_RESTORED_PREVIOUS_TWELVE' and b['candidate_plan_sha256']==h(plan_raw) and b['candidate_numbers']==80 and b['candidate_numbers_sha256']==candidate_sha and b['prior_numeric_coordinates']==464 and b['decoded_originals']==256 and b['stored_files']==960 and b['stored_bytes']==16697206 and b['decoded_original_bytes']==97328563 and b['matches']==[] and b['global_freshness']=='NOT_ESTABLISHED','prior original payload scan differs')
    prior={p['schema'].removeprefix('i3-native-').removesuffix('-dev-20261230/v1'):p for p in PRIOR}
    receipts=b['inventory_receipts'];need(type(receipts) is list and len(receipts)==12 and {r['study'] for r in receipts}==set(prior) and all(r['original_commit']==prior[r['study']]['original_commit'] and r['inventory_sha256']==INVENTORY[r['study']] and r['decoded_originals']==prior[r['study']]['units'] for r in receipts),'prior inventory receipt roster')
    need(all(sum(r[k] for r in receipts)==b[k] for k in ('stored_files','stored_bytes','decoded_originals','decoded_original_bytes')),'prior inventory totals')
    return old_refs

def verify_remote_marker(plan,plan_raw,binding_raw,delta_raw,marker_raw,commit,root,transport_pins):
    need(hx(commit,H40),'marker commit');b,d=validate_binding(plan,plan_raw,binding_raw,delta_raw,transport_pins,root)
    need(marker_raw==canon(marker_payload(plan,plan_raw,binding_raw,delta_raw,transport_pins,root))+b'\n','marker payload differs')
    ref=get('/git/ref/heads/'+CLAIM_REF.removeprefix('refs/heads/'));need(ref['ref']==CLAIM_REF and ref['object']['sha']==commit and ref['object']['type']=='commit','actual remote claim differs')
    publication=b['prereg_commit'];marker=get('/git/commits/'+commit);need(marker['sha']==commit and [x['sha'] for x in marker['parents']]==[publication],'marker parent differs')
    comp=get('/compare/'+publication+'...'+commit);need(comp['ahead_by']==1 and comp['behind_by']==0 and len(comp['files'])==3 and {x['filename'] for x in comp['files']}=={MARKER,BINDING,DELTA} and all(x['status']=='added' for x in comp['files']),'marker commit roster differs')
    for path,raw in ((MARKER,marker_raw),(BINDING,binding_raw),(DELTA,delta_raw),(PLAN_PATH,plan_raw)):need(read_remote(path,commit)==raw,'remote claim bytes differ '+path)
    # GitHub can automatically delete the prereg branch on squash. In both
    # cases independently authenticate the merged PR's original head and the
    # exact resulting merge commit rather than trusting a missing branch.
    pr=get('/pulls/'+str(b['prereg_pr']))
    need(pr.get('number')==b['prereg_pr'] and pr.get('state')=='closed' and pr.get('merged') is True and pr.get('merge_commit_sha')==publication and pr.get('head',{}).get('sha')==b['ci_head'] and pr.get('head',{}).get('ref')==PREREG_REF.removeprefix('refs/heads/') and pr.get('base',{}).get('ref')=='main' and pr.get('base',{}).get('repo',{}).get('full_name')==REPO,'prereg merged PR identity differs')
    lock=plan['source_lock'];verify_ci(lock['ci_run'],lock['ci_head'],lock['source_commit'],lock['ci_tree']);verify_ci(b['ci_run'],b['ci_head'],publication)
    need(read_remote(PLAN_PATH,publication)==plan_raw,'published plan differs')
    reviewed_refs=verify_reports(plan,plan_raw,d,publication)
    for p,digest_wanted in transport_pins.items():need(h(read_remote(p,publication))==digest_wanted,'transport pin differs '+p)
    prior_refs=check_prior(plan);current=live_refs(commit,prior_refs);need(h(canon(current))==d['live_ref_snapshot_sha256'],'live refs changed after review')
    changes=compare_ref_delta(reviewed_refs,current,lock['source_commit'],publication,b['ci_head'])
    need(exact(changes,d['reviewed_ref_changes']),'reviewed publication delta differs')
def fsync_dir(p):
    fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:os.fsync(fd)
    finally:os.close(fd)
def write(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
    fsync_dir(p.parent)
def record(p):
    s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink() and 0<s.st_size<=1024*1024,'unsafe record');b=p.read_bytes();need(len(b)==s.st_size,'record changed');return canonical_read(b)
def execute(plan_path,binding_path,delta_path,marker_path,marker_commit,root):
    plan_raw=Path(plan_path).read_bytes();plan=canonical_read(plan_raw);validate_plan_shape(plan)
    root=Path(root);need(root.is_absolute() and root.parent.resolve()==root.parent and not root.exists() and not root.is_symlink(),'new private work root required')
    binding_raw=Path(binding_path).read_bytes();delta_raw=Path(delta_path).read_bytes();marker_raw=Path(marker_path).read_bytes()
    verify_remote_marker(plan,plan_raw,binding_raw,delta_raw,marker_raw,marker_commit,root,pins())
    root.mkdir(mode=0o700,exist_ok=False);fsync_dir(root.parent)
    for n,b in (('PLAN.json',plan_raw),('BINDING.json',binding_raw),('EXCLUSION_DELTA.json',delta_raw),('REMOTE_MARKER.json',marker_raw),('REMOTE_COMMIT.txt',(marker_commit+'\n').encode())):write(root/n,b)
    # First import of native entry after exact remote claim and durable root.
    from i3.runtime.life import run_life
    from i3.runtime.personal_transition_admission import Review,mint_after_transport_review
    rows=[{'unit':u['unit'],'status':'NOT_STARTED'} for u in plan['units']];previous=None
    try:
        for i,u in enumerate(plan['units']):
            d=root/f'unit-{i:02}';d.mkdir(mode=0o700);fsync_dir(root)
            write(d/'ATTEMPT_ENTERED.json',canon(u)+b'\n');rows[i]['status']='ATTEMPT_ENTERED'
            reviewed=review_for(plan,u,marker_commit,plan_raw,binding_raw,delta_raw);review=Review(**reviewed)
            # Ticket root is unit-specific and itself create-only. Local claim
            # coordinate directory is created by the native pre-World guard.
            ticket=mint_after_transport_review(root=d,review=review,expected_review_sha256=digest(reviewed))
            result=run_life(u['genome'],spec_from_unit(u),u['life_seed'],plan['horizon'],decision_policy=u['policy'],protocol=plan['protocol'],admission=ticket,keep_trace=True,observer_decision_diagnostics=True,observer_full_competition=True,observer_mind_digest=True)
            raw=canon(result)+b'\n';compressed=gzip.compress(raw,mtime=0);write(d/'ORIGINAL.json.gz',compressed)
            need(len(raw)<=plan['max_original_bytes_per_unit'] and len(compressed)<=plan['max_gzip_bytes_per_unit'],'native original exceeds bounds')
            restored=gzip.decompress((d/'ORIGINAL.json.gz').read_bytes());need(restored==raw,'original readback differs')
            local=d/review.key();claim=record(local/'CLAIM.json');entry=record(local/'ENTERED.json')
            expected=expected_for(plan,u,reviewed,claim,entry,h(raw));receipt=verify_original(restored,expected)
            receipt.update(gzip_sha256=h(compressed),raw_bytes=len(raw),gzip_bytes=len(compressed))
            write(d/'RECEIPT.json',canon(receipt)+b'\n');rows[i]['status']='SEALED_NATIVE_DEV'
            if i%2==0:previous=(restored,expected,u['arm'])
            else:
                need(previous is not None,'missing first arm')
                a,e,arm=previous;pair=verify_pair(a,e,restored,expected) if arm=='visible' else verify_pair(restored,expected,a,e)
                write(d/'PAIR.json',canon(pair)+b'\n');previous=None
    except BaseException as exc:
        write(root/'STOP.json',canon({'status':'STOP_NO_RETRY','exception_type':type(exc).__name__,'units':rows})+b'\n');raise
    finally:write(root/'DISPOSITIONS.json',canon(rows)+b'\n')
    return rows
if __name__=='__main__':print(json.dumps(execute(*sys.argv[1:]),sort_keys=True))
