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
from tools import i3_internal_twenty_five_dev_ledger as K
from tools import i3_internal_twenty_six_dev_ledger as N26
from tools import i3_internal_twenty_seven_dev_ledger as N27
from tools.i3_exact_coordinate_match import CoordinateMatcher
from .parallel_cold import qualify
from .parallel_chain import audit as verify_intermediate
from .parallel_coordinate import ParallelCoordinateScanner
from .prior import PRIOR
from tools.i3_hydration_load_v2_dev.stopped_prior import STOP,verify as verify_stopped,local_read
from tools.i3_origin_arrival_v2_dev.stopped_prior import ARRIVAL_STOP,verify_arrival,local_arrival
from .stops import THIRD,verify_third,local_third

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


def scan(repo, registry_path, candidates_raw, old_roots, new_roots, selection_root, truth_root, stopped_root, load_root, stock_root, arrival_stop_root, arrival_root, temporal_root, marginal_root, prevalence_root,regime_switch_root,recent_early_root,recent_four_root,lag_three_root,lag_agreement_root,early_lag_agreement_root,switch_only_stop_root):
    repo=Path(repo)
    reg_raw=L.read(Path(registry_path))
    L.need(L.h(reg_raw)==N27.REGISTRY_SHA,'unknown twenty-seven-study registry')
    reg=L.strict(reg_raw)
    numbers=candidate(candidates_raw)
    # Full per-study cold recomputation, all intermediate frozen reports and
    # two previously consumed stops plus the separately verified third stop, not a cached report. Worker count fixed and bounded.
    mapping=L.strict(L.read(Path(old_roots)))|L.strict(L.read(Path(new_roots)))|{F.STUDY:str(selection_root),Q.STUDY:str(truth_root),S.STUDY:str(load_root),N.STUDY:str(stock_root),E.STUDY:str(arrival_root),M.STUDY:str(temporal_root),Z.STUDY:str(marginal_root),W.STUDY:str(prevalence_root),U.STUDY:str(regime_switch_root),V3.STUDY:str(recent_early_root),J.STUDY:str(recent_four_root),K.STUDY:str(lag_three_root),N26.STUDY:str(lag_agreement_root),N27.STUDY:str(early_lag_agreement_root)}
    L.need(len(mapping)==len(set(mapping.values()))==27,'root mapping mismatch')
    cold_raw,_=qualify(repo,mapping,str(stopped_root),str(arrival_stop_root),3)
    chain=verify_intermediate(repo,mapping,cold_raw)
    L.need(len(chain['intermediate_and_final_checks'])==18 and chain['full_report_sha256']==L.h(cold_raw),'intermediate chain failed')
    cold=L.strict(cold_raw);original_rows=[r for k in N27.CATEGORIES+('marginal_early_lag_agreement_studies',) for r in cold[k]]
    L.need(set(mapping)=={r['study'] for r in original_rows} and len(original_rows)==27,'root mapping mismatch')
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
            keys=('index','world_seed','genome_seed','life_seed') if name in (T.PRIVATE,F.STUDY,Q.STUDY,S.STUDY,N.STUDY,E.STUDY,M.STUDY,Z.STUDY,W.STUDY,U.STUDY,V3.STUDY,J.STUDY,K.STUDY,N26.STUDY,N27.STUDY) else ('index','seed')
            coords={u[k] for u in plan['units'] for k in keys}
            L.need(len(coords)==row['numeric_coordinates'] and not known&coords,'prior coordinate overlap')
            known|=coords
            for k,v in local.items():totals[k]+=v
            receipts.append({'study':name,'inventory_sha256':L.h(inv_raw),'original_commit':row['original_commit'],**local})
    L.need(len(known)==3824 and totals=={'stored_files':8472,'stored_bytes':216948419,'decoded_originals':1600,'decoded_original_bytes':1236919593},'fixed corpus totals differ')
    stop_summary,stop_payload=verify_stopped(local_read(stopped_root),known)
    for rel,raw in stop_payload.items():find(raw,STOP['study'],rel)
    arrival_summary,arrival_payload=verify_arrival(local_arrival(arrival_stop_root),known)
    for rel,raw in arrival_payload.items():find(raw,ARRIVAL_STOP['study'],rel)
    L.need(len(known)==4144,'prior completed plus two stopped coordinates differ')
    third_summary,third_payload=verify_third(local_third(switch_only_stop_root),known)
    for rel,raw in third_payload.items():find(raw,THIRD['study'],rel)
    L.need(len(known)==4464,'prior completed plus three stopped coordinates differ')
    conflicts=sorted(set(numbers)&known)
    return {'schema':'i3-internal-dev-twenty-seven-plus-three-stopped-payload-exclusion-review/v1','status':'MATCH_STOP' if conflicts or matches else 'NO_MATCH_REVIEWED_RESTORED_PAYLOADS_ONLY',
            'scope':'EXACT_TWENTY_SEVEN_RESTORED_NATIVE_CORPORA_PLUS_THREE_CONSUMED_STOPS_NOT_LIVE_GIT_OR_GLOBAL_FRESHNESS','global_freshness':'NOT_ESTABLISHED',
            'candidate_sha256':L.h(candidates_raw),'coordinate_set_sha256':L.h(L.canon(numbers)),
            'candidate_numbers':len(numbers),'prior_coordinates':len(known),'coordinate_conflicts':[str(c) for c in conflicts],
            'matches':matches,'totals':totals,'receipts':receipts,'stopped_reservations':[stop_summary,arrival_summary,third_summary]}

if __name__=='__main__':
    repo,registry,candidates,old_roots,new_roots,selection_root,truth_root,stopped_root,load_root,stock_root,arrival_stop_root,arrival_root,temporal_root,marginal_root,prevalence_root,regime_switch_root,recent_early_root,recent_four_root,lag_three_root,lag_agreement_root,early_lag_agreement_root,switch_only_stop_root=sys.argv[1:]
    print(L.canon(scan(repo,registry,L.read(Path(candidates)),old_roots,new_roots,selection_root,truth_root,stopped_root,load_root,stock_root,arrival_stop_root,arrival_root,temporal_root,marginal_root,prevalence_root,regime_switch_root,recent_early_root,recent_four_root,lag_three_root,lag_agreement_root,early_lag_agreement_root,switch_only_stop_root)).decode(),end='')
