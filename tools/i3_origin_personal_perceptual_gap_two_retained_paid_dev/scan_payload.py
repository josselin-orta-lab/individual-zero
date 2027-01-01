"""Read-only exact inventoried payload exclusion scan. Not a launch gate.

Inputs are reviewed coordinate candidates, not an allocation. A future plan
must independently bind the same set and content digest and verify live refs,
other operational claims, and forensic history. No native engine imported.
"""
import gzip
import json
import re
import sys
from pathlib import Path
from tools import i3_internal_dev_ledger as L
from tools import i3_internal_thirty_three_dev_ledger as N33
from tools.i3_exact_coordinate_match import CoordinateMatcher
from tools.i3_origin_marginal_fresh_switch_agreement_dev.parallel_coordinate import ParallelCoordinateScanner
from .prior import PRIOR
from tools.i3_hydration_load_v2_dev.stopped_prior import STOP,verify as verify_stopped,local_read
from tools.i3_origin_arrival_v2_dev.stopped_prior import ARRIVAL_STOP,verify_arrival,local_arrival
from .stops import THIRD,verify_third,local_third

MAX_ORIGINAL=16*1024*1024
MAX_CANDIDATES=800
SCHEMA='i3-internal-dev-coordinate-candidate-review/v1'


def candidate(raw):
    obj=L.strict(raw)
    L.need(set(obj)=={'schema','purpose','coordinates','design_sha256'} and obj['schema']==SCHEMA
           and obj['purpose']=='REVIEW_ONLY_NOT_RESERVATION' and re.fullmatch('[a-f0-9]{64}',obj['design_sha256']),
           'candidate context malformed')
    n=obj['coordinates']
    L.need(type(n) is list and 1<=len(n)<=MAX_CANDIDATES and all(type(x) is int and x>0 and x.bit_length()==256 for x in n)
           and n==sorted(set(n)), 'coordinate set must be sorted unique positive 256-bit integers')
    return n


def patterns(n):
    return {str(n).encode(),format(n,'064x').encode(),format(n,'064X').encode(),n.to_bytes(32,'big'),n.to_bytes(32,'little')}


def read_decoded_gzip(raw):
    from io import BytesIO
    with gzip.GzipFile(fileobj=BytesIO(raw),mode='rb') as f:
        out=f.read(MAX_ORIGINAL+1)
        L.need(len(out)<=MAX_ORIGINAL and not f.read(1),'decoded original exceeds bound')
        return out


def scan(repo,registry_path,candidates_raw,prior_roots,stopped_root,arrival_stop_root,switch_only_stop_root,prior34_root):
    repo=Path(repo);reg_raw=L.read(Path(registry_path));L.need(L.h(reg_raw)==N33.REGISTRY_SHA,'unknown thirty-three-study registry')
    numbers=candidate(candidates_raw)
    mapping=L.strict(L.read(Path(prior_roots)))|{N33.STUDY:str(prior34_root)}
    L.need(len(mapping)==len(set(mapping.values()))==33,'root mapping mismatch')
    cold=N33.audit(repo,registry_path,prior_roots,stopped_root,arrival_stop_root,switch_only_stop_root,prior34_root)
    L.need(L.canon(cold)==L.read(repo/N33.HERE/'COHORT_LEDGER.json'),'complete prior cold report differs')
    original_rows=[r for k in N33.CATEGORIES+('personal_perceptual_gap_two_stationary_stronger_signal_studies',) for r in cold[k]]
    L.need(set(mapping)=={r['study'] for r in original_rows} and len(original_rows)==33,'root mapping mismatch')
    prior={p['study']:p for p in PRIOR}
    matcher=CoordinateMatcher(numbers)
    # Search by number rather than regex finditer: patterns can overlap,
    # including raw encodings embedded inside another representation.
    matches=[];known=set();totals=dict(stored_files=0,stored_bytes=0,decoded_originals=0,decoded_original_bytes=0);receipts=[]
    def find(raw,study,rel):
        for n,present in matcher.matches(raw).items():
            if present:matches.append({'study':study,'path':rel,'coordinate':str(n),'representations_hex':present})
    with ParallelCoordinateScanner(numbers,3) as scanner:
        for row in original_rows:
            name=row['study'];root=Path(mapping[name]);L.need(root.is_absolute() and root.resolve()==root and root.is_dir(),'unsafe root')
            inv_raw=L.read(root/'CUSTODY_INVENTORY.json');L.need(L.h(inv_raw)==row['custody']['inventory_sha256'],'inventory SHA differs')
            inv=L.strict(inv_raw);files=inv['files'];names=[f['path'] for f in files]
            L.need(len(names)==len(set(names)),'inventory duplicate')
            actual=set()
            for p in root.rglob('*'):
                L.need(not p.is_symlink() and p.resolve()==p,'unsafe restored path')
                if p.is_file():actual.add(p.relative_to(root).as_posix())
                elif not p.is_dir():raise PermissionError('nonregular evidence')
            expected=set(names)|{'CUSTODY_INVENTORY.json'}
            if row['custody'].get('local_only_recheck'):
                expected.add('REMOTE_COLD_RECHECK.json')
                L.need(L.read(root/'REMOTE_COLD_RECHECK.json')==L.read(root/'COLD_REPORT.json'),'local cold recheck not original')
            L.need(actual==expected,'unexpected restored file')
            local=dict(stored_files=len(files)+1,stored_bytes=len(inv_raw),decoded_originals=0,decoded_original_bytes=0)
            find(inv_raw,name,'CUSTODY_INVENTORY.json')
            for f,v in zip(files,scanner.members(root,files),strict=True):
                L.need(v['path']==f['path'] and v['bytes']==f['bytes'] and v['sha256']==f['sha256'],'worker identity')
                local['stored_bytes']+=v['bytes']
                for n,present in v['matches'].items():
                    if present:matches.append({'study':name,'path':v['path'],'coordinate':str(n),'representations_hex':present})
                if v['decoded_sha256'] is not None:
                    L.need(v['path'].endswith('/ORIGINAL.json.gz'),'decoded scope');local['decoded_originals']+=1;local['decoded_original_bytes']+=v['decoded_bytes']
                    for n,present in v['decoded_matches'].items():
                        if present:matches.append({'study':name,'path':v['path']+':decoded','coordinate':str(n),'representations_hex':present})
                else:L.need(not v['path'].endswith('/ORIGINAL.json.gz'),'missing decode')
            L.need(local['stored_bytes']==row['custody']['bytes'] and local['stored_files']==row['custody']['files']
                   and local['decoded_originals']==row['assigned'],'original totals mismatch')
            pb=L.read(root/'PLAN.json');L.need(L.h(pb)==row['plan_sha256'],'plan identity mismatch')
            plan=L.strict(pb)
            keys=prior[name]['coordinate_fields']
            coords={u[k] for u in plan['units'] for k in keys}
            L.need(len(coords)==row['numeric_coordinates'] and not known&coords,'prior coordinate overlap')
            known|=coords
            for k,v in local.items():totals[k]+=v
            receipts.append({'study':name,'inventory_sha256':L.h(inv_raw),'original_commit':row['original_commit'],**local})
    L.need(len(known)==5744 and totals=={'stored_files':12744,'stored_bytes':342463075,'decoded_originals':2368,'decoded_original_bytes':1944045157},'fixed corpus totals differ')
    stop_summary,stop_payload=verify_stopped(local_read(stopped_root),known)
    for rel,raw in stop_payload.items():find(raw,STOP['study'],rel)
    arrival_summary,arrival_payload=verify_arrival(local_arrival(arrival_stop_root),known)
    for rel,raw in arrival_payload.items():find(raw,ARRIVAL_STOP['study'],rel)
    L.need(len(known)==6064,'prior completed plus two stopped coordinates differ')
    third_summary,third_payload=verify_third(local_third(switch_only_stop_root),known)
    for rel,raw in third_payload.items():find(raw,THIRD['study'],rel)
    L.need(len(known)==6384,'prior completed plus three stopped coordinates differ')
    conflicts=sorted(set(numbers)&known)
    return {'schema':'i3-internal-dev-thirty-three-plus-three-stopped-payload-exclusion-review/v1','status':'MATCH_STOP' if conflicts or matches else 'NO_MATCH_REVIEWED_RESTORED_PAYLOADS_ONLY',
            'scope':'EXACT_THIRTY_THREE_RESTORED_NATIVE_CORPORA_PLUS_THREE_CONSUMED_STOPS_NOT_LIVE_GIT_OR_GLOBAL_FRESHNESS','global_freshness':'NOT_ESTABLISHED',
            'candidate_sha256':L.h(candidates_raw),'coordinate_set_sha256':L.h(L.canon(numbers)),
            'candidate_numbers':len(numbers),'prior_coordinates':len(known),'coordinate_conflicts':[str(c) for c in conflicts],
            'matches':matches,'totals':totals,'receipts':receipts,'stopped_reservations':[stop_summary,arrival_summary,third_summary]}

if __name__=='__main__':
    repo,registry,candidates,prior_roots,stop1,stop2,stop3,prior34=sys.argv[1:]
    print(L.canon(scan(repo,registry,L.read(Path(candidates)),prior_roots,stop1,stop2,stop3,prior34)).decode(),end='')
