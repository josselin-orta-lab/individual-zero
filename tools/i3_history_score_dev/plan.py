"""New prospective ordinary-native nonvisible historical water-score DEV, no life."""
import hashlib,json
from i3.modules.genome import midpoint,canonical as genome_canonical
from i3.modules.world import WorldSpec,WaterSource,FoodPatch
from i3.runtime.provenance import source_snapshot,world_snapshot
DOMAIN='i3-native-history-score-dev-20261230/v1';SOURCE='839c72ebbd00feb923dafb48949b3c6720f9d167';ENGINE_SHA='6c9c8e3b368eed2002adb85893955378fdbe866f081117c9f85681dee2064e69'
BLOCKS=('primary','technical-repeat');ECOLOGIES=(('rect6',6,3,(2,1)),('rect7',7,3,(3,1)));PHASES=('never-wet','wet-then-dry');REPLICATES=4;HORIZON=32
POSTHOC='35aa2d38b93c9528215e5b2d84be115483aa1b3b474317376c3fcfa2ee3423f1'
PRIOR=[
 {'schema':'i3-native-phase-settlement-dev-20261230/v1','consumed_commit':'4c75fd224304d1db53d8ea4793b0eb2e9acbc5db','original_commit':'3bbf264a4e28a3f57f14203bce3e98ef73c7c290','plan_sha256':'5e01cf46b0ce9b07b3489a3d1afd64a9a73b6bea20504938122ba30cb4443c29','units':8},
 {'schema':'i3-native-funding-boundary-dev-20261230/v1','consumed_commit':'60279576f3f95376c65b27fb727bae5b06a72d5e','original_commit':'16b786fed9470e62decf7b6c2f9370e5baf7ad01','plan_sha256':'c46f0f390542338680f5ab37e936fdfc267f809d2e1e1a45834312c39c7e7420','units':16},
 {'schema':'i3-native-decision-boundary-dev-20261230/v1','consumed_commit':'efd02592d6be64d56e52e86cc070811d6f72cf69','original_commit':'75adebf0d252c7de2dfeba23e5dea535ada3ad0d','plan_sha256':'713d28ce02ab70b09f3062e9c1131def2d878418eee847e290889544816ef7fb','units':16},
 {'schema':'i3-native-funded-prefix-dev-20261230/v1','consumed_commit':'f89fa8fa219be170a8d9e753377c2bc7c0f5b7b0','original_commit':'1f958f755cf2f554f65025fa4327735b8de7caca','plan_sha256':'b0fbbe354c6de2f62b4471aff1fba45d3f539d33bb7d67b584a27043aaad3540','units':32},
 {'schema':'i3-native-learning-transition-dev-20261230/v1','consumed_commit':'683053b972dd4a15124bddc3de7cb165783aedff','original_commit':'68203e1ebe1dc2622320ce9509fcc463bc9ffe1c','plan_sha256':'9fac5c2102f3c1d850062b087bed3b8e3c4f61518c15adc0ee473b7fb1bbbcb0','units':24},
 {'schema':'i3-native-birth-site-return-dev-20261230/v1','consumed_commit':'64a9b56a7a3fe0b699ce0fea1c1f6f5f9835f535','original_commit':'344d010e333f860d6938f4ae8b19a5e35aa30ec7','plan_sha256':'5de058123bb1f47aed23b72999755e9acbe88f6444d6420739b790f5588f64db','units':32}]
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def h(b):return hashlib.sha256(b).hexdigest()
def coordinate(label,domain):return (1<<255)|int.from_bytes(hashlib.sha256(f'{DOMAIN}/{domain}/{label}'.encode()).digest(),'big')
def stock(tick,phase):return int(tick==0 and phase=='wet-then-dry')
def spec(condition):
    ecology,phase=condition.split('/');need=next(x for x in ECOLOGIES if x[0]==ecology);_,w,he,spawn=need
    if phase not in PHASES:raise ValueError('unknown phase')
    water={spawn:WaterSource(25.,stock(0,phase),1,0),(0,0):WaterSource(18.)};food={(w-1,2):FoodPatch('nutrient-a',4,4,0)}
    return WorldSpec(name=DOMAIN+'/'+condition,width=w,height=he,spawn=spawn,body=(80.,65.,45.,95.,100.),water=water,food=food,token_effects={'nutrient-a':(16.,0.)},changes=((1,'water_stock',spawn,0),))
def design():
    genome=json.loads(genome_canonical(midpoint()));rows=[]
    for block in BLOCKS:
        for eco,w,he,sp in ECOLOGIES:
            for phase in PHASES:
                for rep in range(REPLICATES):
                    condition=eco+'/'+phase;label=f'{block}/{condition}/r{rep}';world=world_snapshot(spec(condition));rows.append({'unit':label,'block':block,'condition':condition,'root':eco,'replicate':rep,'origin_world':list(sp),'origin_personal':[0,0],'dry_after_tick':1,'phase':phase,'index':coordinate(label,'index'),'seed':coordinate(label,'seed'),'world':world,'world_sha256':h(canonical(world))})
    coords=[r[k] for r in rows for k in ('index','seed')]
    if len(coords)!=64 or len(set(coords))!=64 or any(n.bit_length()!=256 for n in coords):raise PermissionError('coordinate collision')
    return {'schema':DOMAIN,'engine_source_commit':SOURCE,'engine_source_sha256':ENGINE_SHA,'engine_files':274,'policy':'reference','learning_mode':'normal','trace':True,'observer_decision_diagnostics':True,'observer_full_competition':True,'observer_resource_acquisition':True,'python':{'implementation':'CPython','version':'3.12.16'},'horizon':HORIZON,'genome':genome,'genome_sha256':h(canonical(genome)), 'max_original_bytes_per_unit':8388608,'max_gzip_bytes_per_unit':1048576,'units':rows,'maximum_lives':32,'maximum_motor_ticks':1024,'prior_completed_studies':PRIOR,'prior_posthoc_history_scope_sha256':POSTHOC,
     'question':'Can an intact ordinary native life produce a paid historical goto-boire:0,0 score for its fixed birth site, while that site is geometrically nonvisible and permanently dry after a direct paid wet index, with a never-wet control that actually reaches nonvisible funded scoring?',
     'source_observation_basis':'At t1 the fixed birth origin has either water stock 1 or 0. Both arms have max_stock=1 and restock_every=0; the declared world change at the end of tick 1 sets origin stock 0 forever. Native perception never invents wet from dry. ResourceObserver records capture_here_water, personal preposition, full native paid scores and phase receipts before physics; base 3 cycles precede Mind.perceive. Manhattan distance >=2 from fixed origin excludes current cell and cardinal neighbors; Mind.presence uses hist for nonvisible targets. Mind.options emits goto-boire only with positive historical presence, and Mind.decide scores the success/failure simulated branches only when both funded. This is coverage of a history-supported paid score under unavailable stock, not exact belief age/value, isolated cost, memory efficacy or causal impact.',
     'primary_gate':'All 32 originals seal. Same fixed ecology root must contain at least one wet-then-dry life with first paid direct wet index and first paid nonvisible goto-boire:0,0 score strictly before or at first physical return motor tick, and at least one never-wet control with paid direct dry index and actual nonvisible paid scoring (at least one unrelated funded option and positive simulated work) in same prefix, separately in both blocks. ZERO target scores anywhere in any never-wet control, including visible scores. No selection by motor admission, later revisit, replacement or pooled-only success. Absence of control exposure is insufficient, not a negative observation. If gate not satisfied preserve outcome.',
     'secondary':'First score tick, preposition, paid work, admitted target movement separately, prefix paid processing versus funded scoring exposure, first departure and first motor return, no-score/never-exposed/index-unfunded, all control target scores, termination, costs. No memory age, numeric belief, causal inference or adaptive gain.',
     'custody':{'claim_ref':'refs/heads/i3-dev-history-score-20261230-consumed-once','originals_ref':'refs/heads/i3-dev-history-score-20261230-originals','rule':'Atomic create-only marker before exposure. All 32 assigned coordinates consumed together. Preserve exact compressed native originals including raw ResourceObserver sidecar and exact paid scores, input/binding/marker/receipts/dispositions and separate cold report, even insufficient or partial. No update, deletion or replacement.','independent_external_custody':False},
     'stop':'Exact source, new-index/seed exclusion including six earlier native run_life lots (256 distinct coordinates), prior restored evidence, atomic remote claim and originals, complete 32 dispositions, no rerun or reselection.',
     'qualification':'DEV_INTERNAL_PROSPECTIVE_NOT_EXTERNALLY_ATTESTED', 'limits':'Separate ordinary-native unavailable historical score study, distinct ecologies/allocation and fixed origin. NOT the frozen Return V2 protocol, no replacement of the missing OPERATIONAL_EVIDENCE.zip, no native engineering receipt or independent M11. No policy/physics changes, no oracle fed to Mind, no motor or RNG coercion, no science.'}
def plan():
    import platform
    src=source_snapshot()
    if src['sha256']!=ENGINE_SHA or len(src['files'])!=274 or src['git_head']!=SOURCE or src['working_tree_dirty'] is not False or platform.python_implementation()!='CPython' or platform.python_version()!='3.12.16':raise PermissionError('locked engine checkout and interpreter required')
    return design()
if __name__=='__main__':print(canonical(plan()).decode())
