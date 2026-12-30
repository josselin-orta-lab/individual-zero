"""Separate seven-study immutable snapshot; no native execution or pooled gate."""
import collections, os, sys
from pathlib import Path
from tools import i3_internal_dev_ledger as L
REGISTRY_SHA='35003cdd96d795b81320e5f0c9360bd88d55d2d8ceaca49e22a5e82e0a0feb1f'
BASE_CHECKER_SHA='43416526e679c3fc9713d7616ee8f4ff825318e3b4a36a03aa88b94164584b73'
OLD='docs/research/studies/i3-internal-six-cohort-ledger-20261230'

def history_detail(cold):
    L.need(cold['status']=='DEV_HISTORY_SCORE_COVERAGE_PASS' and cold['assigned']==cold['sealed']==32,'history disposition')
    labels=set();groups={k:[] for k in ('wet-then-dry','never-wet')}
    for r in cold['receipts']:
        L.need(r['unit'] not in labels and r['condition'].split('/')[-1] in groups,'unit roster')
        labels.add(r['unit']);groups[r['condition'].split('/')[-1]].append(r['history_score'])
    L.need(all(len(rows)==16 for rows in groups.values()),'history arm roster')
    out={}
    for arm,rows in groups.items():
        score=admit=return_count=score_lives=admit_lives=0;returns=[];first=collections.Counter()
        for r in rows:
            s,a,t,f=(r[k] for k in ('prefix_nonvisible_target_scores','prefix_nonvisible_target_admissions','return_motor_tick','first_nonvisible_funded_score_tick'))
            L.need(type(s) is int and type(a) is int and 0<=a<=s<=32 and type(f) is int and 1<=f<=32 and (t is None or (type(t) is int and 1<=t<=32)),'invalid event or timing')
            score+=s;admit+=a;score_lives+=s>0;admit_lives+=a>0;first[str(f)]+=1
            if t is not None:return_count+=1;returns.append(t)
        out[arm]={'assigned':len(rows),'target_score_lives':score_lives,'target_admission_lives':admit_lives,'prefix_target_score_events':score,'prefix_target_admission_events':admit,'physical_return_lives':return_count,'physical_return_ticks':sorted(returns),'first_nonvisible_funded_score_tick_counts':dict(first)}
    return {'arms':out,'authority':'DESCRIPTIVE_POSTHOC_PER_LIFE_ONLY','exposure_matched':False,'causal_effect':'NOT_ESTABLISHED','memory_age':'NOT_ESTABLISHED','interpretation':'Target scores, admitted commands, and physical returns are distinct; first physical return bounds the prefix. Neither arrival nor event count proves use or efficacy of memory.'}

def audit(repo,registry,roots):
    repo=Path(repo);L.need(repo.is_absolute() and repo.resolve()==repo,'invalid repository')
    L.need(Path(L.__file__).resolve()==repo/'tools/i3_internal_dev_ledger.py' and L.h(L.read(repo/'tools/i3_internal_dev_ledger.py'))==BASE_CHECKER_SHA,'base verifier SHA differs')
    raw=L.read(Path(registry));L.need(L.h(raw)==REGISTRY_SHA,'unknown seven-study registry');r=L.strict(raw)
    old=L.read(repo/OLD/'REGISTRY.json');report=L.read(repo/OLD/'COHORT_LEDGER.json');L.need(L.h(old)==r['previous_fixed_registry_sha256']==L.REGISTRY_SHA and L.h(report)==r['previous_fixed_report_sha256'],'prior fixed snapshot differs')
    studies=r['expected_studies'];L.need(len(studies)==7 and studies[:6]==L.strict(old)['expected_studies'] and studies[6]['study']=='history-score','prior roster modified')
    rootmap=L.strict(L.read(Path(roots)));L.need(set(rootmap)=={x['study'] for x in studies} and len(set(rootmap.values()))==7,'root map differs')
    seen=set();rows=[];sys.path.insert(0,str(repo));L.need(not any(m in sys.modules for m in ('i3.runtime.life','i3.modules.world')),'native module already loaded')
    for s in studies: rows.append(L.audit_study(repo,rootmap[s['study']],s,seen))
    L.need(rows[:6]==L.strict(report)['studies'],'prior report rows differ')
    detail=history_detail(L.strict(L.read(Path(rootmap['history-score'])/'COLD_REPORT.json')))
    L.need(not any(m in sys.modules for m in ('i3.runtime.life','i3.modules.world')),'native module loaded in cold process')
    totals={'studies':len(rows),'assigned':sum(x['assigned'] for x in rows),'motor_ticks':sum(x['motor_ticks'] for x in rows),'numeric_study_coordinates':len(seen),'original_files':sum(x['custody']['files'] for x in rows),'original_bytes':sum(x['custody']['bytes'] for x in rows)}
    L.need(totals==r['expected_totals'],'corpus totals differ')
    return {'schema':'i3-internal-seven-cohort-ledger/v1','registry_sha256':L.h(raw),'previous_fixed_report_sha256':L.h(report),'status':'SEVEN_DISTINCT_INTERNAL_DEV_COLD_REPORTS_BYTE_IDENTICAL','totals':totals,'studies':rows,'history_score_per_life':detail,'scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED','combined_gate':'NONE','scope':'Readback of previously independently Git-restored originals. Not a new remote attestation, native execution, pooled effect, or scientific admission.'}

def main(argv):
    repo,registry,roots,out=argv;out=Path(out);L.need(out.is_absolute() and out.parent.resolve()==out.parent and not out.exists(),'fresh output required');raw=L.canon(audit(repo,registry,roots))
    with out.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    print(L.h(raw),len(raw))
if __name__=='__main__':main(sys.argv[1:])
