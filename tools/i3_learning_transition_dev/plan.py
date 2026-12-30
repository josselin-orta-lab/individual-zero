"""Pre-exposure same-life learning transition DEV; pure WorldSpec only."""
import hashlib,json
from i3.modules.genome import midpoint,canonical as genome_canonical
from i3.modules.world import WorldSpec,WaterSource,FoodPatch
from i3.runtime.provenance import source_snapshot,world_snapshot
DOMAIN='i3-native-learning-transition-dev-20261230/v1'
SOURCE='839c72ebbd00feb923dafb48949b3c6720f9d167';ENGINE_SHA='6c9c8e3b368eed2002adb85893955378fdbe866f081117c9f85681dee2064e69'
BLOCKS=('primary','technical-repeat');ECOLOGIES=('nearby','distant');LEVELS=(('reserve-low',1.1),('reserve-mid',2.2),('reserve-control',8.0));REPLICATES=2;HORIZON=16
POSTHOC='4bfc25cbb66f5fcc29a1dcfc356ef4d5929173592480bd3e262a335ebda1a7c3'
PRIOR=[
 {'schema':'i3-native-phase-settlement-dev-20261230/v1','consumed_commit':'4c75fd224304d1db53d8ea4793b0eb2e9acbc5db','original_commit':'3bbf264a4e28a3f57f14203bce3e98ef73c7c290','plan_sha256':'5e01cf46b0ce9b07b3489a3d1afd64a9a73b6bea20504938122ba30cb4443c29','units':8},
 {'schema':'i3-native-funding-boundary-dev-20261230/v1','consumed_commit':'60279576f3f95376c65b27fb727bae5b06a72d5e','original_commit':'16b786fed9470e62decf7b6c2f9370e5baf7ad01','plan_sha256':'c46f0f390542338680f5ab37e936fdfc267f809d2e1e1a45834312c39c7e7420','units':16},
 {'schema':'i3-native-decision-boundary-dev-20261230/v1','consumed_commit':'efd02592d6be64d56e52e86cc070811d6f72cf69','original_commit':'75adebf0d252c7de2dfeba23e5dea535ada3ad0d','plan_sha256':'713d28ce02ab70b09f3062e9c1131def2d878418eee847e290889544816ef7fb','units':16},
 {'schema':'i3-native-funded-prefix-dev-20261230/v1','consumed_commit':'f89fa8fa219be170a8d9e753377c2bc7c0f5b7b0','original_commit':'1f958f755cf2f554f65025fa4327735b8de7caca','plan_sha256':'b0fbbe354c6de2f62b4471aff1fba45d3f539d33bb7d67b584a27043aaad3540','units':32}]
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def h(b):return hashlib.sha256(b).hexdigest()
def coordinate(label,domain):return (1<<255)|int.from_bytes(hashlib.sha256(f'{DOMAIN}/{domain}/{label}'.encode()).digest(),'big')
def spec(condition):
    ecology,level=condition.split('/');v=dict(LEVELS)[level]
    if ecology=='nearby':
        width,height,spawn=5,7,(2,3);water={(2,3):WaterSource(20.),(3,3):WaterSource(20.)};food={(2,2):FoodPatch('nutrient-a',4,4,0)}
    elif ecology=='distant':
        width,height,spawn=9,5,(4,2);water={(0,0):WaterSource(20.),(8,4):WaterSource(20.)};food={(0,4):FoodPatch('nutrient-a',4,4,0),(8,0):FoodPatch('nutrient-a',4,4,0)}
    else:raise ValueError('foreign condition')
    return WorldSpec(name=DOMAIN+'/'+condition,width=width,height=height,spawn=spawn,body=(80.,65.,55.,95.,v),water=water,food=food,token_effects={'nutrient-a':(16.,0.)})
def design():
    genome=json.loads(genome_canonical(midpoint()));rows=[]
    for block in BLOCKS:
        for eco in ECOLOGIES:
            for level,v in LEVELS:
                for rep in range(REPLICATES):
                    condition=eco+'/'+level;label=f'{block}/{condition}/r{rep}';world=world_snapshot(spec(condition));rows.append({'unit':label,'block':block,'condition':condition,'replicate':rep,'index':coordinate(label,'index'),'seed':coordinate(label,'seed'),'world':world,'world_sha256':h(canonical(world))})
    coords=[r[k] for r in rows for k in ('index','seed')]
    if len(coords)!=48 or len(set(coords))!=48 or any(n.bit_length()!=256 for n in coords):raise PermissionError('coordinate collision')
    return {'schema':DOMAIN,'engine_source_commit':SOURCE,'engine_source_sha256':ENGINE_SHA,'engine_files':274,'policy':'reference','learning_mode':'normal','trace':True,'observer_decision_diagnostics':True,'observer_full_competition':True,'python':{'implementation':'CPython','version':'3.12.16'},'horizon':HORIZON,'genome':genome,'genome_sha256':h(canonical(genome)), 'max_original_bytes_per_unit':8388608,'max_gzip_bytes_per_unit':1048576,'units':rows,'maximum_lives':24,'maximum_motor_ticks':384,'prior_completed_studies':PRIOR,'prior_posthoc_transitions_sha256':POSTHOC,
     'question':'Can an intact autonomous reference life transition from a paid learning tick to a next nonterminal admitted native action with positive paid decision work but zero learning work and vigilance below the source minimum, beyond the initial tick?',
     'source_threshold_basis':'Native base decision 3 vigilance cycles = 0.15; outcome learning base requires 2 cycles and 16 simulated steps (two projections of 8 chunks), hence vigilance floor 0.132 before replay. Memory items have zero vigilance rate. The stricter cycle-only floor 0.10 is recorded separately. Fixed broad V=1.1 and 2.2 provide multiple minimum phase allotments but may deplete through actual scored/motor/learning phases. Higher reserve V=8 control gives broader learning opportunity, not guaranteed. E80 and original laws, policy, sleep recovery intact; no imposed depletion or action. No seed preview; initial brackets are not exact predictions of later depletion.',
     'primary_gate':'All 24 originals seal. In each block, >=1 low/mid-reserve life contains a native nonterminal FUNDED admitted motor with paid decision work and zero learning work at t>1, strictly following a nonterminal native admitted motor with positive paid learning at t-1; actual learning pre-debit vigilance below exact source base vigilance floor 0.132. Each block separately has >=1 higher-reserve control with at least two native paid-learning actions including one at t>1. Otherwise insufficient coverage. Record first-tick mixed, later mixed without immediate prior learning, death, sleep recovery, all zero-learning reasons separately; no inference of voluntary refusal or general causality.',
     'secondary':'Per block/reserve/ecology, actual transition opportunities, zero learning before/after, number of qualified transitions and lives, actual decision/postmotor reserves, terminal dispositions and control exposure; no pooled-only success.',
     'custody':{'claim_ref':'refs/heads/i3-dev-learning-transition-20261230-consumed-once','originals_ref':'refs/heads/i3-dev-learning-transition-20261230-originals','rule':'Atomic create-only marker before exposure. All 24 assigned coordinates consumed together. Preserve exact compressed native originals, input/binding/marker/receipts/dispositions and separate cold report, even insufficient or partial. No update, deletion or replacement.','independent_external_custody':False},
     'stop':'Exact source, new-index/seed exclusion including four prior native run_life lots (144 distinct coordinates), prior restored evidence, atomic remote claim and originals, complete 24 dispositions, no rerun or reselection.',
     'qualification':'DEV_INTERNAL_PROSPECTIVE_NOT_EXTERNALLY_ATTESTED', 'limits':'New allocation, broader reserve window, distinct same-life chronological criterion. Native policy/physics intact; no motor forcing, RNG preview, scientific verdict or external independence.'}
def plan():
    import platform
    src=source_snapshot()
    if src['sha256']!=ENGINE_SHA or len(src['files'])!=274 or src['git_head']!=SOURCE or src['working_tree_dirty'] is not False or platform.python_implementation()!='CPython' or platform.python_version()!='3.12.16':raise PermissionError('locked engine checkout and interpreter required')
    return design()
if __name__=='__main__':print(canonical(plan()).decode())
