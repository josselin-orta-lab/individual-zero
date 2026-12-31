"""Reconstruct prior intermediate frozen reports from independently cold-verified rows.
Companion engineering-only check; does not launch or replace active gates.
"""
import json,sys,hashlib
from pathlib import Path
from .parallel_cold import registry_chain,folder,STAGES
from tools import i3_internal_dev_ledger as L
from tools import i3_internal_seven_dev_ledger as SEVEN
from tools import i3_internal_twenty_seven_dev_ledger as J
from .prior import PRIOR
def need(ok,msg):
    if not ok:raise ValueError(msg)
def audit(repo,roots,raw):
    repo=Path(repo);need(L.h(raw)=='66d0d73ac4de1071d6c06b95415b572d59ac7dfaaef79b85c35f5cc9e54b3b4c','verified full cold output required')
    v=L.strict(raw);regs,reports=registry_chain(repo);prior={x['study']:x for x in PRIOR}
    rows={x['study']:x for k in J.CATEGORIES+('marginal_early_lag_agreement_studies',) for x in v[k]};need(len(rows)==27 and set(rows)==set(roots)==set(prior),'full row roster')
    coords={}
    for name,row in rows.items():
        b=L.read(Path(roots[name])/'PLAN.json');need(L.h(b)==row['plan_sha256']==prior[name]['plan_sha256'],'plan pin');p=L.strict(b);coords[name]={u[k] for u in p['units'] for k in prior[name]['coordinate_fields']};need(len(coords[name])==row['numeric_coordinates'],'coordinate roster')
    checks=[]
    for stage in ('six',)+STAGES:
        reg=regs[stage][0] if stage!='six' else L.strict(L.read(repo/'docs/research/studies/i3-internal-six-cohort-ledger-20261230/REGISTRY.json'))
        serial,pin=reports[stage] if stage!='six' else (L.strict(L.read(repo/'docs/research/studies/i3-internal-six-cohort-ledger-20261230/COHORT_LEDGER.json')),reg and regs['seven'][0]['previous_fixed_report_sha256'])
        out=dict(serial);selected=[]
        for k,r in serial.items():
            if k=='stopped_reservations':continue
            if type(r) is list:
                need(all(type(x) is dict and x.get('study') in rows for x in r),'unexpected earlier record list')
                new=[rows[x['study']] for x in r];need(L.canon(new)==L.canon(r),'intermediate row differs '+stage+'/'+k);out[k]=new;selected.extend(new)
        names=[z['study'] for z in selected];need(len(names)==len(set(names)),'earlier duplicates')
        seen=set()
        for n in names:need(not seen&coords[n],'intermediate overlap');seen|=coords[n]
        t={'studies':len(selected),'assigned':sum(x['assigned'] for x in selected),'motor_ticks':sum(x['motor_ticks'] for x in selected),'numeric_study_coordinates':len(seen),'original_files':sum(x['custody']['files'] for x in selected),'original_bytes':sum(x['custody']['bytes'] for x in selected)}
        if 'paired_seed_count' in serial['totals']:t['paired_seed_count']=sum(x.get('paired_seeds',0) for x in selected)
        special=[k for k in serial['totals'] if k.startswith('decoded_')]
        if special:
            need(len(special)==1 and reg['additional_study']['study'] in names,'decoded root context')
            t[special[0]]=rows[reg['additional_study']['study']]['decoded_original_bytes']
        need(t==serial['totals']==reg['expected_totals'],'intermediate recomputed totals '+stage)
        out['totals']=t
        if 'stopped_reservations' in serial:
            n=len(serial['stopped_reservations']);newstops=v['stopped_reservations'][:n];need(newstops==serial['stopped_reservations'],'intermediate stop roster');out['stopped_reservations']=newstops
            known=len(seen)+sum(x['consumed_coordinates'] for x in newstops);need(known==serial['known_consumed_coordinates']==reg['known_consumed_coords'],'intermediate known count');out['known_consumed_coordinates']=known
        if stage=='seven':
            cold=L.strict(L.read(Path(roots['history-score'])/'COLD_REPORT.json'));detail=SEVEN.history_detail(cold);need(detail==serial['history_score_per_life'],'history-score detail');out['history_score_per_life']=detail
        b=L.canon(out);need(L.h(b)==pin,'intermediate report bytes differ '+stage)
        checks.append({'stage':stage,'report_sha256':pin,'studies':len(selected),'assigned':t['assigned'],'coordinates':len(seen)})
    return {'scope':'ENGINEERING_INTERMEDIATE_FROZEN_REPORTS_EXACT_FROM_PARALLEL_COLD_ROWS_NOT_ACTIVE_GATE','full_report_sha256':L.h(raw),'intermediate_and_final_checks':checks}
