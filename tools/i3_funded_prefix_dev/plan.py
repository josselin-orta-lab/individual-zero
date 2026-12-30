"""Pre-exposure paid-prefix DEV protocol, no native execution or RNG preview."""
import hashlib,json
from i3.modules.genome import midpoint,canonical as genome_canonical
from i3.modules.world import WorldSpec,WaterSource,FoodPatch
from i3.runtime.provenance import source_snapshot,world_snapshot
DOMAIN='i3-native-funded-prefix-dev-20261230/v1'
SOURCE='839c72ebbd00feb923dafb48949b3c6720f9d167'
ENGINE_SHA='6c9c8e3b368eed2002adb85893955378fdbe866f081117c9f85681dee2064e69'
BLOCKS=('primary','technical-repeat')
ECOLOGIES=('rest-only','local-resource')
LEVELS=(('one-score',.169,1),('two-scores',.187,2))
REPLICATES=4
HORIZON=4
POSTHOC='b7e301635f8fdeb446098b49093e0aafc92362d91d2b2b6b912a43d8b5e566c3'
PRIOR=[
 {'schema':'i3-native-phase-settlement-dev-20261230/v1','consumed_commit':'4c75fd224304d1db53d8ea4793b0eb2e9acbc5db','original_commit':'3bbf264a4e28a3f57f14203bce3e98ef73c7c290','plan_sha256':'5e01cf46b0ce9b07b3489a3d1afd64a9a73b6bea20504938122ba30cb4443c29','units':8},
 {'schema':'i3-native-funding-boundary-dev-20261230/v1','consumed_commit':'60279576f3f95376c65b27fb727bae5b06a72d5e','original_commit':'16b786fed9470e62decf7b6c2f9370e5baf7ad01','plan_sha256':'c46f0f390542338680f5ab37e936fdfc267f809d2e1e1a45834312c39c7e7420','units':16},
 {'schema':'i3-native-decision-boundary-dev-20261230/v1','consumed_commit':'efd02592d6be64d56e52e86cc070811d6f72cf69','original_commit':'75adebf0d252c7de2dfeba23e5dea535ada3ad0d','plan_sha256':'713d28ce02ab70b09f3062e9c1131def2d878418eee847e290889544816ef7fb','units':16},
]
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def h(b):return hashlib.sha256(b).hexdigest()
def coordinate(label,domain):return (1<<255)|int.from_bytes(hashlib.sha256(f'{DOMAIN}/{domain}/{label}'.encode()).digest(),'big')
def spec(condition):
    ecology,level=condition.split('/');v,expected={a:(b,c) for a,b,c in LEVELS}[level]
    water={(0,0):WaterSource(20.)};food={(4,4):FoodPatch('nutrient-a',4,4,0)}
    if ecology=='local-resource':
        water[(2,2)]=WaterSource(20.);food[(2,2)]=FoodPatch('nutrient-a',4,4,0)
    elif ecology!='rest-only':raise ValueError('foreign ecology')
    return WorldSpec(name=DOMAIN+'/'+condition,width=5,height=5,spawn=(2,2),body=(.25,65.,55.,95.,v),water=water,food=food,token_effects={'nutrient-a':(16.,0.)})
def design():
    genome=json.loads(genome_canonical(midpoint()));rows=[]
    for block in BLOCKS:
        for eco in ECOLOGIES:
            for level,v,n in LEVELS:
                for rep in range(REPLICATES):
                    condition=eco+'/'+level;label=f'{block}/{condition}/r{rep}';world=world_snapshot(spec(condition))
                    rows.append({'unit':label,'block':block,'condition':condition,'replicate':rep,'expected_first_tick_scores':n,'index':coordinate(label,'index'),'seed':coordinate(label,'seed'),'world':world,'world_sha256':h(canonical(world))})
    coords=[r[k] for r in rows for k in ('index','seed')]
    if len(coords)!=64 or len(set(coords))!=64 or any(n.bit_length()!=256 for n in coords):raise PermissionError('coordinate collision')
    return {'schema':DOMAIN,'engine_source_commit':SOURCE,'engine_source_sha256':ENGINE_SHA,'engine_files':274,'policy':'reference','learning_mode':'normal','trace':True,'observer_decision_diagnostics':True,'observer_full_competition':True,'python':{'implementation':'CPython','version':'3.12.16'},'horizon':HORIZON,'genome':genome,'genome_sha256':h(canonical(genome)), 'max_original_bytes_per_unit':8388608,'max_gzip_bytes_per_unit':1048576,'units':rows,'maximum_lives':32,'maximum_motor_ticks':128,'prior_completed_studies':PRIOR,'prior_posthoc_control_fallback_sha256':POSTHOC,
     'question':'At fixed short paid-prefix budgets and initial energy below every non-sleep action cost, does the native shuffled evaluated prefix distinguish all-controls-rejected from a sleep admission, including partial rejection then sleep?',
     'source_threshold_basis':'Reference Mind.decide pays 3 cycles (V=0.15), then shuffles all offered options with its own budget RNG, without privileged sleep. At V=0.169 or 0.187, source capacities imply horizon=1, and each first-tick one-step forecast plus eight projection chunks costs 9 simulated steps = 0.018 vigilance. One or two full scores respectively, no funded competition cycle possible at residual <0.05. E=0.25 below cheapest non-sleep action 0.35 even before debit, so every non-sleep admission should reject; dormir exempts this floor. Both ecologies are unmodified native laws and policy; no seed ordering preview or selection. Resource-local changes options but does not force action.',
     'primary_gate':'All 32 originals seal. Every first tick has expected full score prefix size, 3 paid base cycles, exact 9 simulated steps per full score, post-decision E<0.35. When sleep scored it must be sole possible admitted option; without sleep every paid control rejects. Both blocks separately need at least one all-controls-rejected and at least one sleep admitted, including a partial rejection then sleep as additional count. Unexpected complete valid native behavior is insufficient coverage, not erased or retried.',
     'secondary':'Per fixed block, ecology and paid-prefix length count all first-tick categories, paid scores, scored sleep membership, control attempts, residual reserves, subsequent steps and mixed phase coverage. No voluntary refusal or general causality inference.',
     'custody':{'claim_ref':'refs/heads/i3-dev-funded-prefix-20261230-consumed-once','originals_ref':'refs/heads/i3-dev-funded-prefix-20261230-originals','rule':'Atomic create-only marker before exposure. All 32 assigned coordinates consumed together. Preserve exact compressed native originals, input/binding/marker/receipts/dispositions and separate cold report, even insufficient or partial. No update, deletion or replacement.','independent_external_custody':False},
     'stop':'Exact source, new-index/seed exclusion including three prior native run_life lots (80 distinct coordinates), prior restored evidence, atomic remote claim and originals, complete 32 dispositions, no rerun or reselection.',
     'qualification':'DEV_INTERNAL_PROSPECTIVE_NOT_EXTERNALLY_ATTESTED', 'limits':'New fixed allocation and narrower vigilance ceilings near source cost floor; not a replay of decision-boundary lot. Native policy/physics intact; no motor forcing, RNG preview or science claim.'}
def plan():
    import platform
    src=source_snapshot()
    if src['sha256']!=ENGINE_SHA or len(src['files'])!=274 or src['git_head']!=SOURCE or src['working_tree_dirty'] is not False or platform.python_implementation()!='CPython' or platform.python_version()!='3.12.16':raise PermissionError('locked engine checkout and interpreter required')
    return design()
if __name__=='__main__':print(canonical(plan()).decode())
