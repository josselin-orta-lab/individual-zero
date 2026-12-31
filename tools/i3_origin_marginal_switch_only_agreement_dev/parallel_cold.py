"""Bounded cold-ledger reproduction from 27 exact prior corpora.

Each worker invokes the existing frozen single-study reducer with its own
coordinate set. The parent verifies every registry/reducer/report link,
independently checks the returned coordinate roster/disjointness and both
technical stops, and reconstructs the exact prior serial report. This is
No native execution, exposure, or remote write.
"""
import argparse,concurrent.futures,hashlib,importlib,json,multiprocessing,sys,time
from pathlib import Path
STAGES=('seven','eleven','thirteen','fourteen','fifteen','sixteen','seventeen','eighteen','nineteen','twenty','twenty-one','twenty-two','twenty-three','twenty-four','twenty-five','twenty-six','twenty-seven')
FUNCTIONS={'fourteen':'selection_audit','fifteen':'truth_audit','sixteen':'load_audit','seventeen':'stock_audit','eighteen':'arrival_audit','nineteen':'temporal_audit','twenty':'marginal_audit','twenty-one':'prevalence_audit','twenty-two':'regime_switch_audit','twenty-three':'early_regime_switch_audit','twenty-four':'recent_four_audit','twenty-five':'lag_three_audit','twenty-six':'lag_agreement_audit','twenty-seven':'early_lag_agreement_audit'}
FORBIDDEN={'i3.runtime.life','i3.modules.world'}
def need(x,msg):
    if not x:raise ValueError(msg)
def module_name(stage):
    return 'tools.i3_internal_'+stage.replace('-','_')+'_dev_ledger'
def folder(repo,stage):
    date='20261230' if stage in ('seven','eleven') else '20261231'
    return repo/'docs/research/studies'/f'i3-internal-{stage}-cohort-ledger-{date}'
def read_path(path):
    return path.read_bytes()
def sha(b):return hashlib.sha256(b).hexdigest()
def cold_task(args):
    repo,root,stage,func,spec,extra=args;repo=Path(repo);root=Path(root)
    need(not FORBIDDEN&set(sys.modules),'native module imported in worker')
    mn='tools.i3_internal_dev_ledger' if stage=='seven' else module_name(stage);m=importlib.import_module(mn);p=repo/(mn.replace('.','/')+'.py');need(Path(m.__file__).resolve()==p,'foreign module')
    if extra:
        t=importlib.import_module(module_name('thirteen'));need(Path(t.__file__).resolve()==repo/'tools/i3_internal_thirteen_dev_ledger.py','foreign supplemental reducer')
        t.source_pins(repo,extra)
    seen=set();row=getattr(m,func)(repo,root,spec,seen)
    if extra:
        t.source_pins(repo,extra);need(row['secondary_coverage']['return_support_coverage']=='DEV_NONPERIODIC_MIXED_RETURN_CONTRAST_COVERAGE_PASS','supplemental coverage')
    need(not FORBIDDEN&set(sys.modules),'native module imported during worker')
    need(row['study']==spec['study'] and len(seen)==row['numeric_coordinates'],'worker coordinate roster')
    return row,sorted(seen)
def registry_chain(repo):
    from tools import i3_internal_dev_ledger as L
    regs={};reports={};mods={}
    for stage in STAGES:
        m=importlib.import_module(module_name(stage));need(Path(m.__file__).resolve()==repo/(module_name(stage).replace('.','/')+'.py'),'foreign reducer '+stage)
        modraw=L.read(Path(m.__file__).resolve());r=L.read(folder(repo,stage)/'REGISTRY.json');q=L.read(folder(repo,stage)/'COHORT_LEDGER.json')
        need(L.h(r)==m.REGISTRY_SHA,'unknown registry '+stage)
        regs[stage]=(L.strict(r),L.h(r));reports[stage]=(L.strict(q),L.h(q));mods[stage]=L.h(modraw)
        if stage=='seven':
            base=L.read(repo/'tools/i3_internal_dev_ledger.py');need(Path(L.__file__).resolve()==repo/'tools/i3_internal_dev_ledger.py' and L.h(base)==m.BASE_CHECKER_SHA,'base ordinary verifier differs');mods[stage]=L.h(base)
    need(reports['twenty-seven'][1]=='66d0d73ac4de1071d6c06b95415b572d59ac7dfaaef79b85c35f5cc9e54b3b4c','frozen newest report')
    for older,newer in zip(STAGES,STAGES[1:]):
        prefix='ordinary' if newer=='eleven' else older.replace('-','_')
        r,_=regs[newer]
        need(r[prefix+'_registry_sha256']==regs[older][1] and r[prefix+'_report_sha256']==reports[older][1] and r[prefix+'_verifier_sha256']==mods[older],'frozen chain link '+newer)
    # First seven contains a separate earlier six-study fixed snapshot.
    r,_=regs['seven'];six=repo/'docs/research/studies/i3-internal-six-cohort-ledger-20261230'
    need(r['previous_fixed_registry_sha256']==sha(read_path(six/'REGISTRY.json'))==L.REGISTRY_SHA and r['previous_fixed_report_sha256']==sha(read_path(six/'COHORT_LEDGER.json')),'old fixed snapshot differs')
    need(regs['seven'][0]['expected_studies'][:6]==L.strict(read_path(six/'REGISTRY.json'))['expected_studies'],'ordinary fixed roster changed')
    return regs,reports
def tasks(repo,roots,regs):
    o=[]
    for s in regs['seven'][0]['expected_studies']:o.append((repo,roots[s['study']],'seven','audit_study',s,None))
    for s in regs['eleven'][0]['paired_studies']:o.append((repo,roots[s['study']],'eleven','audit_pair',s,None))
    s12,s13=regs['thirteen'][0]['additional_studies'];need((s12['study'],s13['study'])==('history-nonperiodic-support','personal-transition-visible-masked'),'additional roster')
    o.append((repo,roots[s12['study']],'eleven','audit_pair',s12,regs['thirteen'][0]['supplemental_source_pins']))
    o.append((repo,roots[s13['study']],'thirteen','private_audit',s13,None))
    for stage in STAGES[3:]:
        s=regs[stage][0]['additional_study'];o.append((repo,roots[s['study']],stage,FUNCTIONS[stage],s,None))
    need(len(o)==27 and {x[4]['study'] for x in o}==set(roots),'tasks roster')
    return o
def qualify(repo,roots,stop1,stop2,workers):
    from tools import i3_internal_dev_ledger as L
    from tools import i3_internal_twenty_seven_dev_ledger as J
    from .prior import PRIOR
    from tools.i3_hydration_load_v2_dev.stopped_prior import verify as first_stop,local_read
    from tools.i3_origin_arrival_v2_dev.stopped_prior import verify_arrival,local_arrival,STOPS
    repo=Path(repo);need(repo.is_absolute() and repo.resolve()==repo and repo.is_dir(),'repo identity')
    need(len(roots)==len(set(roots.values()))==27 and len({*roots.values(),stop1,stop2})==29,'distinct roots')
    need(not FORBIDDEN&set(sys.modules),'native import before audit')
    regs,reports=registry_chain(repo);ts=tasks(repo,roots,regs);expected=reports['twenty-seven'][0]
    prior={x['study']:x for x in PRIOR};need(set(prior)==set(roots),'known prior roster')
    categories=J.CATEGORIES+('marginal_early_lag_agreement_studies',);expected_by={v['study']:(k,v) for k in categories for v in expected[k]}
    need(len(expected_by)==27 and set(expected_by)==set(roots),'serial report row roster')
    start=time.perf_counter();seen=set();rows={}
    def accept(task,item):
        row,worker_coords=item;spec=task[4];name=spec['study'];need(L.canon(row)==L.canon(expected_by[name][1]),'serial row differs: '+name)
        p=Path(roots[name])/'PLAN.json';b=L.read(p);need(L.h(b)==row['plan_sha256']==prior[name]['plan_sha256'],'independent plan pin')
        d=L.strict(b);coords={u[k] for u in d['units'] for k in prior[name]['coordinate_fields']}
        need(len(coords)==row['numeric_coordinates'] and sorted(coords)==worker_coords and not seen&coords,'independent global coordinate overlap: '+name);seen.update(coords);rows[name]=row
        print('qualified cold',name,row['assigned'],file=sys.stderr,flush=True)
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('spawn')) as ex:
        # Schedule largest studies first, from exact assigned life count. Final
        # row order is reconstructed from the pinned serial category roster.
        pending={ex.submit(cold_task,a):a for a in sorted(ts,key=lambda x:x[4]['assigned'],reverse=True)}
        for f in concurrent.futures.as_completed(pending):accept(pending[f],f.result())
    need(len(rows)==27 and len(seen)==3824,'completed coordinate count')
    a,_=first_stop(local_read(stop1),seen);b,_=verify_arrival(local_arrival(stop2),seen)
    need([a,b]==expected['stopped_reservations'] and len(seen)==4144 and regs['twenty-seven'][0]['stopped_reservations']==STOPS,'stop custody or overlap differs')
    out=dict(expected)
    for k in categories:out[k]=[rows[x['study']] for x in expected[k]]
    totals={'studies':len(rows),'assigned':sum(x['assigned'] for x in rows.values()),'motor_ticks':sum(x['motor_ticks'] for x in rows.values()),'paired_seed_count':sum(x.get('paired_seeds',0) for x in rows.values()),'numeric_study_coordinates':len(seen)-a['consumed_coordinates']-b['consumed_coordinates'],'original_files':sum(x['custody']['files'] for x in rows.values()),'original_bytes':sum(x['custody']['bytes'] for x in rows.values()),'decoded_marginal_early_lag_agreement_bytes':rows[J.STUDY]['decoded_original_bytes']}
    need(totals==expected['totals']==regs['twenty-seven'][0]['expected_totals'] and expected['known_consumed_coordinates']==len(seen)==regs['twenty-seven'][0]['known_consumed_coords'],'aggregate totals')
    out['totals']=totals;out['stopped_reservations']=[a,b];out['known_consumed_coordinates']=len(seen)
    raw=L.canon(out);need(L.h(raw)==reports['twenty-seven'][1] and not FORBIDDEN&set(sys.modules),'full cold report differs or native import')
    return raw,time.perf_counter()-start
