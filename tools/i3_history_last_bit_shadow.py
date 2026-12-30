"""Posthoc detached arithmetic, once paid factual score; not native alternative."""
import collections, gzip, hashlib, json, math, sys, os
from pathlib import Path
from tools.i3_history_profile_pair_dev.verify import verify
from tools.i3_history_profile_pair_dev.phase_contract import canon,h,need
TARGET='goto-boire:0,0'; COLD='8b6a8a87e9948cec6286166d5fe5b263f9775271e44f845c96f9a31d5710b632'; INVENTORY='5e50f68d58e183c9b6b4a118e870c033ecdb926fe0fe6f12a934ce3aa5a0f294'
WORK=('cycles','simulated_steps','memory_items','replays')
def finite(v):return type(v) in (float,int) and math.isfinite(v)
def one(row,native):
    """Fixed score roster, actual branch returns and addends; no new work."""
    if row['score'] is None or row['after_decision']['target_visible']:return None
    state=row['after_decision'];prob=row['offer']['probability'];bit=state['map_water'];branches=row['branches'];score=row['score'];need(type(bit) is bool and type(state['target_visible']) is bool and state['map_known'] is True and finite(prob) and 0<prob<=1 and len(branches)==2,'invalid detached score premise')
    s,f=branches;need(s['branch']=='success' and f['branch']=='failure' and s['complete'] is True and f['complete'] is True and s['probability']==f['probability']==prob,'paired funded branch premise differs')
    sv,fv=s['return_value'],f['return_value'];bonus=score['curiosity_bonus_applied']+score['risk_penalty_applied'];need(all(finite(v) for v in (sv,fv,bonus,score['base_return'],score['total_score'])),'nonfinite score')
    ref=prob*sv+(1.-prob)*fv;altp=float(bit);alt=altp*sv+(1.-altp)*fv;actual=ref+bonus;masked=alt+bonus;need(ref==score['base_return'] and actual==score['total_score'],'weighted arithmetic differs')
    witnesses=native['info']['observer']['score_witness'];names=[x['option'] for x in witnesses];need(len(names)==len(set(names)) and names.count(TARGET)==1 and all(finite(x['total_score']) for x in witnesses),'invalid factual score roster');need(next(x['total_score'] for x in witnesses if x['option']==TARGET)==actual,'native score link')
    other=[x['total_score'] for x in witnesses if x['option']!=TARGET];need(other,'no comparator on factual paid roster');mx=max(other);need(type(row['target_admitted']) is bool and row['target_admitted']==(native['option']==TARGET),'target admission differs')
    work={k:0 for k in WORK}
    for b in branches:
        bw=b['work_delta'];need(set(bw)==set(WORK) and all(type(v) is int and v>=0 for v in bw.values()),'branch bill differs')
        for k in WORK:work[k]+=bw[k]
    need(work['simulated_steps']>0 and all(work[k]<=row['decision_work'][k] for k in WORK),'unpaid factual branch')
    return {'tick':row['tick'],'last_direct_bit':bit,'historical_probability':prob,'last_bit_shadow_probability':altp,'success_return':sv,'failure_return':fv,'fixed_native_bonus':bonus,'factual_target_score':actual,'shadow_target_score':masked,'difference':actual-masked,'factual_other_max_score':mx,'factual_strict_top':actual>mx,'shadow_strict_top':masked>mx,'strict_top_changed':(actual>mx)!=(masked>mx),'factual_target_admitted':row['target_admitted'],'factual_branch_work':work,'age_ticks':row['previous_observation_age_ticks'],'counterfactual_paid_work':'NOT_EXECUTED','counterfactual_native_offer':'NOT_ESTABLISHED','counterfactual_winner':'NOT_RUN'}
def summarize(rows):
    c=collections.Counter(); sums=collections.Counter()
    for r in rows:
        c['rows']+=1;c['last_direct_wet']+=r['last_direct_bit'];c['last_direct_dry']+=not r['last_direct_bit'];c['factual_higher']+=r['difference']>0;c['factual_lower']+=r['difference']<0;c['equal']+=r['difference']==0;c['factual_strict_top']+=r['factual_strict_top'];c['shadow_strict_top']+=r['shadow_strict_top'];c['strict_top_changed']+=r['strict_top_changed'];c['factual_admissions']+=r['factual_target_admitted']
        for k,v in r['factual_branch_work'].items():sums[k]+=v
    return {'counts':dict(sorted(c.items())),'factual_branch_work':dict(sorted(sums.items())),'min_difference':min((r['difference'] for r in rows),default=None),'max_difference':max((r['difference'] for r in rows),default=None)}
def audit(root):
    root=Path(root);need(root.is_absolute() and root.resolve()==root and root.is_dir(),'invalid root'); raw=(root/'CUSTODY_INVENTORY.json').read_bytes();need(h(raw)==INVENTORY,'eighth original inventory differs');inv=json.loads(raw);need(raw==canon(inv)+b'\n' and len(inv['files'])==71,'inventory roster'); recs=inv['files'];expected={r['path'] for r in recs};need(len(expected)==71 and {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}==expected|{'CUSTODY_INVENTORY.json'},'original file roster differs')
    for v in recs:
        p=root/v['path'];need(p.is_file() and not p.is_symlink() and p.resolve()==p,'unsafe original');b=p.read_bytes();need(len(b)==v['bytes'] and h(b)==v['sha256'],'original bytes mismatch')
    report=verify(root);need(h(canon(report)+b'\n')==COLD and (root/'COLD_REPORT.json').read_bytes()==canon(report)+b'\n' and report['status']=='DEV_PAIRED_PROFILE_PARITY_PASS' and report['equal_pairs']==8,'pair cold report differs')
    rows=[];per=[]
    for i in range(16):
        p=root/f'unit-{i:02}';env=json.loads((p/'PROFILE.json').read_bytes());
        if env['rows'] is None:continue
        out=json.loads(gzip.decompress((p/'ORIGINAL.json.gz').read_bytes()));need(len(env['rows'])==len(out['trace']),'profile tick roster differs');rs=[]
        for row,native in zip(env['rows'],out['trace']):
            v=one(row,native)
            if v is not None:rs.append({'unit':env['unit'],'pair':env['pair'],**v})
        rows.extend(rs);per.append({'unit':env['unit'],'pair':env['pair'],**summarize(rs)})
    need(len(per)==8 and len(rows)==report['fractional_nonvisible_profile_score_rows']==93,'exact original scope differs');need('i3.runtime.life' not in sys.modules and 'i3.modules.world' not in sys.modules,'native module loaded');return {'schema':'i3-history-last-bit-shadow-posthoc/v1','source_cold_sha256':COLD,'source_inventory_sha256':INVENTORY,'summary':summarize(rows),'per_profiled_life':per,'rows':rows,'status':'POSTHOC_DETACHED_FIXED_FACTUAL_ROSTER_ARITHMETIC_ONLY','scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED','limits':['Only factual work is paid; no alternative paid computation, Competition, ActionControl, physical action, or learning was executed.','A last dry bit with probability zero would normally suppress the offer itself, so the fixed roster explicitly cannot represent the native counterfactual.','Other scores, urgency, options, addends and branch returns are held fixed only for arithmetic; no causal or efficacy claim.','All scored events have a last dry bit in this corpus; no last-wet contrast established.']}
if __name__=='__main__':
    root,out=map(Path,sys.argv[1:]); raw=canon(audit(root))+b'\n';need(out.is_absolute() and not out.exists() and out.parent.resolve()==out.parent,'fresh output');
    with out.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    print(h(raw),len(raw))
