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
from tools import i3_internal_thirteen_dev_ledger as T
from tools import i3_internal_fourteen_dev_ledger as F
from tools import i3_internal_fifteen_dev_ledger as Q
from tools import i3_internal_sixteen_dev_ledger as S
from tools import i3_internal_seventeen_dev_ledger as N
from tools import i3_internal_eighteen_dev_ledger as E
from tools import i3_internal_nineteen_dev_ledger as M
from tools import i3_internal_twenty_dev_ledger as Z
from tools import i3_internal_twenty_one_dev_ledger as W
from tools import i3_internal_twenty_two_dev_ledger as U
from tools import i3_internal_twenty_three_dev_ledger as V3
from tools import i3_internal_twenty_four_dev_ledger as J
from tools.i3_exact_coordinate_match import CoordinateMatcher
from tools.i3_hydration_load_v2_dev.stopped_prior import STOP,verify as verify_stopped,local_read
from tools.i3_origin_arrival_v2_dev.stopped_prior import ARRIVAL_STOP,verify_arrival,local_arrival

MAX_ORIGINAL=16*1024*1024
MAX_CANDIDATES=320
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


def scan(repo, registry_path, candidates_raw, old_roots, new_roots, selection_root, truth_root, stopped_root, load_root, stock_root, arrival_stop_root, arrival_root, temporal_root, marginal_root, prevalence_root,regime_switch_root,recent_early_root,recent_four_root):
    repo=Path(repo)
    reg_raw=L.read(Path(registry_path))
    L.need(L.h(reg_raw)==J.REGISTRY_SHA,'unknown twenty-four-study registry')
    reg=L.strict(reg_raw)
    numbers=candidate(candidates_raw)
    # First exact cold reproduction of all twenty-four, before scanning.
    cold=J.audit(repo,registry_path,old_roots,new_roots,selection_root,truth_root,stopped_root,load_root,stock_root,arrival_stop_root,arrival_root,temporal_root,marginal_root,prevalence_root,regime_switch_root,recent_early_root,recent_four_root)
    original_rows=cold['ordinary_studies']+cold['matched_observer_controls']+cold['paid_content_studies']+cold['selection_boundary_studies']+cold['origin_truth_observer_studies']+cold['hydration_load_studies']+cold['stock_predictability_studies']+cold['arrival_parity_studies']+cold['temporal_masked_studies']+cold['marginal_masked_studies']+cold['marginal_prevalence_studies']+cold['marginal_regime_switch_studies']+cold['marginal_early_regime_switch_studies']+cold['marginal_recent_four_studies']
    mapping=L.strict(L.read(Path(old_roots)))|L.strict(L.read(Path(new_roots)))|{F.STUDY:str(selection_root),Q.STUDY:str(truth_root),S.STUDY:str(load_root),N.STUDY:str(stock_root),E.STUDY:str(arrival_root),M.STUDY:str(temporal_root),Z.STUDY:str(marginal_root),W.STUDY:str(prevalence_root),U.STUDY:str(regime_switch_root),V3.STUDY:str(recent_early_root),J.STUDY:str(recent_four_root)}
    L.need(set(mapping)=={r['study'] for r in original_rows} and len(set(mapping.values()))==24,'root mapping mismatch')
    matcher=CoordinateMatcher(numbers)
    # Search by number rather than regex finditer: patterns can overlap,
    # including raw encodings embedded inside another representation.
    matches=[];known=set();totals=dict(stored_files=0,stored_bytes=0,decoded_originals=0,decoded_original_bytes=0);receipts=[]
    def find(raw,study,rel):
        for n,present in matcher.matches(raw).items():
            if present:matches.append({'study':study,'path':rel,'coordinate':str(n),'representations_hex':present})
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
        for f in files:
            rel=f['path']; path=root/rel
            L.need(not Path(rel).is_absolute() and path.is_relative_to(root) and path.resolve()==path,'unsafe relative member')
            raw=L.read(path)
            L.need(len(raw)==f['bytes'] and L.h(raw)==f['sha256'] and L.blob(raw)==f['git_blob_sha1'],'original bytes mismatch')
            local['stored_bytes']+=len(raw);find(raw,name,rel)
            if rel.endswith('/ORIGINAL.json.gz'):
                decoded=read_decoded_gzip(raw);find(decoded,name,rel+':decoded')
                local['decoded_originals']+=1;local['decoded_original_bytes']+=len(decoded)
        L.need(local['stored_bytes']==row['custody']['bytes'] and local['stored_files']==row['custody']['files']
               and local['decoded_originals']==row['assigned'],'original totals mismatch')
        pb=L.read(root/'PLAN.json');L.need(L.h(pb)==row['plan_sha256'],'plan identity mismatch')
        plan=L.strict(pb)
        keys=('index','world_seed','genome_seed','life_seed') if name in (T.PRIVATE,F.STUDY,Q.STUDY,S.STUDY,N.STUDY,E.STUDY,M.STUDY,Z.STUDY,W.STUDY,U.STUDY,V3.STUDY,J.STUDY) else ('index','seed')
        coords={u[k] for u in plan['units'] for k in keys}
        L.need(len(coords)==row['numeric_coordinates'] and not known&coords,'prior coordinate overlap')
        known|=coords
        for k,v in local.items():totals[k]+=v
        receipts.append({'study':name,'inventory_sha256':L.h(inv_raw),'original_commit':row['original_commit'],**local})
    L.need(len(known)==2864 and totals=={'stored_files':6336,'stored_bytes':158706301,'decoded_originals':1216,'decoded_original_bytes':910801247},'fixed corpus totals differ')
    stop_summary,stop_payload=verify_stopped(local_read(stopped_root),known)
    for rel,raw in stop_payload.items():find(raw,STOP['study'],rel)
    arrival_summary,arrival_payload=verify_arrival(local_arrival(arrival_stop_root),known)
    for rel,raw in arrival_payload.items():find(raw,ARRIVAL_STOP['study'],rel)
    L.need(len(known)==3184,'prior completed plus two stopped coordinates differ')
    conflicts=sorted(set(numbers)&known)
    return {'schema':'i3-internal-dev-twenty-four-plus-two-stopped-payload-exclusion-review/v1','status':'MATCH_STOP' if conflicts or matches else 'NO_MATCH_REVIEWED_RESTORED_PAYLOADS_ONLY',
            'scope':'EXACT_TWENTY_FOUR_RESTORED_NATIVE_CORPORA_PLUS_TWO_CONSUMED_STOPS_NOT_LIVE_GIT_OR_GLOBAL_FRESHNESS','global_freshness':'NOT_ESTABLISHED',
            'candidate_sha256':L.h(candidates_raw),'coordinate_set_sha256':L.h(L.canon(numbers)),
            'candidate_numbers':len(numbers),'prior_coordinates':len(known),'coordinate_conflicts':[str(c) for c in conflicts],
            'matches':matches,'totals':totals,'receipts':receipts,'stopped_reservations':[stop_summary,arrival_summary]}

if __name__=='__main__':
    repo,registry,candidates,old_roots,new_roots,selection_root,truth_root,stopped_root,load_root,stock_root,arrival_stop_root,arrival_root,temporal_root,marginal_root,prevalence_root,regime_switch_root,recent_early_root,recent_four_root=sys.argv[1:]
    print(L.canon(scan(repo,registry,L.read(Path(candidates)),old_roots,new_roots,selection_root,truth_root,stopped_root,load_root,stock_root,arrival_stop_root,arrival_root,temporal_root,marginal_root,prevalence_root,regime_switch_root,recent_early_root,recent_four_root)).decode(),end='')
