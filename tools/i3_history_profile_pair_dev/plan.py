"""Fresh prospective paired native profiler-neutrality DEV, no life."""
import hashlib,json
from i3.modules.genome import midpoint,canonical as genome_canonical
from i3.modules.world import WorldSpec,WaterSource,FoodPatch
from i3.runtime.provenance import source_snapshot,world_snapshot
DOMAIN='i3-native-history-profile-pair-dev-20261230/v1';SOURCE='839c72ebbd00feb923dafb48949b3c6720f9d167';ENGINE_SHA='6c9c8e3b368eed2002adb85893955378fdbe866f081117c9f85681dee2064e69'
BLOCKS=('primary','technical-repeat');ECOLOGIES=(('rect8',8,3,(3,1)),('rect5x4',5,4,(2,1)));PHASES=('wet-then-dry',);REPLICATES=2;HORIZON=32
PRIOR_PROBE_COMMIT='9925e61747e18220ea13faa4f02d8f1ef2037414';PRIOR_SEVENTH_COLD='95e4eba2947947351121377b4f6e006c9180c52097ac3154baa976bf15f194c1'
from .roster import ARMS,check_plan_pairs
PRIOR=[
 {'schema':'i3-native-phase-settlement-dev-20261230/v1','consumed_commit':'4c75fd224304d1db53d8ea4793b0eb2e9acbc5db','original_commit':'3bbf264a4e28a3f57f14203bce3e98ef73c7c290','plan_sha256':'5e01cf46b0ce9b07b3489a3d1afd64a9a73b6bea20504938122ba30cb4443c29','units':8},
 {'schema':'i3-native-funding-boundary-dev-20261230/v1','consumed_commit':'60279576f3f95376c65b27fb727bae5b06a72d5e','original_commit':'16b786fed9470e62decf7b6c2f9370e5baf7ad01','plan_sha256':'c46f0f390542338680f5ab37e936fdfc267f809d2e1e1a45834312c39c7e7420','units':16},
 {'schema':'i3-native-decision-boundary-dev-20261230/v1','consumed_commit':'efd02592d6be64d56e52e86cc070811d6f72cf69','original_commit':'75adebf0d252c7de2dfeba23e5dea535ada3ad0d','plan_sha256':'713d28ce02ab70b09f3062e9c1131def2d878418eee847e290889544816ef7fb','units':16},
 {'schema':'i3-native-funded-prefix-dev-20261230/v1','consumed_commit':'f89fa8fa219be170a8d9e753377c2bc7c0f5b7b0','original_commit':'1f958f755cf2f554f65025fa4327735b8de7caca','plan_sha256':'b0fbbe354c6de2f62b4471aff1fba45d3f539d33bb7d67b584a27043aaad3540','units':32},
 {'schema':'i3-native-learning-transition-dev-20261230/v1','consumed_commit':'683053b972dd4a15124bddc3de7cb165783aedff','original_commit':'68203e1ebe1dc2622320ce9509fcc463bc9ffe1c','plan_sha256':'9fac5c2102f3c1d850062b087bed3b8e3c4f61518c15adc0ee473b7fb1bbbcb0','units':24},
 {'schema':'i3-native-birth-site-return-dev-20261230/v1','consumed_commit':'64a9b56a7a3fe0b699ce0fea1c1f6f5f9835f535','original_commit':'344d010e333f860d6938f4ae8b19a5e35aa30ec7','plan_sha256':'5de058123bb1f47aed23b72999755e9acbe88f6444d6420739b790f5588f64db','units':32},
 {'schema':'i3-native-history-score-dev-20261230/v1','consumed_commit':'3d66a19986771a01b407a1fdda68dd2040a27f9a','original_commit':'e84cd64ef2a166257cb978c97785d9b8694fafce','plan_sha256':'a2b12a9dd0d2bf21cd6de69abcaac567518c6d860f1832ff118068b8ee6a31fe','units':32}]
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def h(b):return hashlib.sha256(b).hexdigest()
def coordinate(label,domain):return (1<<255)|int.from_bytes(hashlib.sha256(f'{DOMAIN}/{domain}/{label}'.encode()).digest(),'big')
def stock(tick,phase):return int(tick==0 and phase=='wet-then-dry')
def spec(condition):
    ecology,phase=condition.split('/');need=next(x for x in ECOLOGIES if x[0]==ecology);_,w,he,spawn=need
    if phase not in PHASES:raise ValueError('unknown phase')
    water={spawn:WaterSource(25.,stock(0,phase),1,0),(0,0):WaterSource(18.)};food={(w-1,he-1):FoodPatch('nutrient-a',4,4,0)}
    return WorldSpec(name=DOMAIN+'/'+condition,width=w,height=he,spawn=spawn,body=(80.,65.,30.,95.,100.),water=water,food=food,token_effects={'nutrient-a':(16.,0.)},changes=((1,'water_stock',spawn,0),))
def design():
    genome=json.loads(genome_canonical(midpoint()));rows=[]
    for bi,block in enumerate(BLOCKS):
        for ei,(eco,w,he,sp) in enumerate(ECOLOGIES):
            for rep in range(REPLICATES):
                pair=f'{block}/{eco}/r{rep}';condition=eco+'/wet-then-dry';world=world_snapshot(spec(condition));seed=coordinate(pair,'paired_seed');order=ARMS if (rep+bi+ei)%2==0 else ARMS[::-1]
                for arm in order:
                    label=pair+'/'+arm;rows.append({'unit':label,'pair':pair,'arm':arm,'observer_enabled':arm=='profiled','block':block,'condition':condition,'root':eco,'replicate':rep,'origin_world':list(sp),'origin_personal':[0,0],'dry_after_tick':1,'phase':'wet-then-dry','index':coordinate(label,'index'),'seed':seed,'world':world,'world_sha256':h(canonical(world))})
    result={'schema':DOMAIN,'engine_source_commit':SOURCE,'engine_source_sha256':ENGINE_SHA,'engine_files':274,'policy':'reference','learning_mode':'normal','trace':True,'observer_decision_diagnostics':True,'observer_full_competition':True,'observer_resource_acquisition':True,'observer_mind_digest':True,'python':{'implementation':'CPython','version':'3.12.16'},'horizon':HORIZON,'genome':genome,'genome_sha256':h(canonical(genome)), 'max_original_bytes_per_unit':8388608,'max_gzip_bytes_per_unit':1048576,'max_profile_bytes_per_unit':2097152,'units':rows,'maximum_lives':16,'maximum_motor_ticks':512,'paired_seed_count':8,'distinct_numeric_coordinates':24,'prior_completed_studies':PRIOR,'prior_probe_commit':PRIOR_PROBE_COMMIT,'prior_seventh_cold_sha256':PRIOR_SEVENTH_COLD,
     'question':'Does the new passive profile witness preserve the exact ordinary native reference trace, decisions, funding, learning/spatial postmortem digests, and terminal state on every preassigned identical-input observer-off/on pair?',
     'pair_contract':'Eight new matched engineering pairs, two geometry roots and two blocks, two pairs per cell, alternating arm order. Each pair intentionally shares a single fresh native seed, same protocol/world/genome/horizon, and built-in observer flags. Distinct indices for all 16 arms. Every seed/index unique across pairs and all prior studies; same seed only within exact preassigned pair, no replacement or rerun. Off/on differ only passive external profiler and separate profile envelope. Raw native output unchanged, except normalization excludes exactly mean_step_ms and run_elapsed_ms (finite nonnegative timing only). No statistical independence or causal effect.',
     'primary_gate':'All eight pairs, sixteen complete sealed arms. Exact canonical native output equality within each pair after dropping only the two declared timing fields, including manifest id, trace and evidence heads, raw trace/motor/funding/learning, built-in resource/competition witnesses and postmortem learned/spatial digests. Both arms native funding/motor checked with unfunded processing still explicit; profiled arm independently links detached before/after state and actual paid score through full trace; control envelope has no profile rows. Any paired divergence stops remaining arms, marks adverse, preserves both originals; no retry or later pair selection.',
     'secondary':'Report complete actual before/after retained belief and observation age ticks, target geometry visibility, options vs sources actual presence read, exact paid simulation branch returns and work, numeric weighted mixture, score/admission separately. Count fractional nonvisible scores and unequal branch returns, no required coverage for primary neutrality. Any additional history-coverage labels descriptive only. No causal utility, isolated recall cost, global independence or consciousness claim.',
     'custody':{'claim_ref':'refs/heads/i3-dev-history-profile-pair-20261230-consumed-once','originals_ref':'refs/heads/i3-dev-history-profile-pair-20261230-originals','rule':'Atomic create-only marker before exposure. All eight paired seeds and sixteen birth indices consumed together. Preserve exact compressed native originals, separate bound profile envelope (control explicitly absent), input/claim/receipt/dispositions and separate cold report including partial/adverse. No update, deletion or replacement.','independent_external_custody':False},
     'stop':'Exact source, strict paired namespace, fresh-index/seed exclusion including seven earlier native run_life lots (320 distinct coordinates), prior restored evidence, atomic remote claim, complete dispositions, no rerun or reselection.',
     'qualification':'DEV_INTERNAL_PROSPECTIVE_PAIRED_OBSERVER_NEUTRALITY_NOT_EXTERNALLY_ATTESTED', 'limits':'Separate matched engineering method control; not frozen Return V2 or M11; no scientific verdict. Does not prove arbitrary observer neutrality, exact RNG postmortem state beyond observed native outputs, or external independence.'}
    check_plan_pairs(result);return result
def plan():
    import platform
    src=source_snapshot()
    if src['sha256']!=ENGINE_SHA or len(src['files'])!=274 or src['git_head']!=SOURCE or src['working_tree_dirty'] is not False or platform.python_implementation()!='CPython' or platform.python_version()!='3.12.16':raise PermissionError('locked engine checkout and interpreter required')
    return design()
if __name__=='__main__':print(canonical(plan()).decode())
