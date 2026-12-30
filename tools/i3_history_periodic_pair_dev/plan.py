"""Fresh periodic-origin paired native DEV, no life."""
import hashlib,json
from i3.modules.genome import midpoint,canonical as genome_canonical
from i3.modules.world import WorldSpec,WaterSource,FoodPatch
from i3.runtime.provenance import source_snapshot,world_snapshot
DOMAIN='i3-native-history-periodic-pair-dev-20261230/v1';SOURCE='839c72ebbd00feb923dafb48949b3c6720f9d167';ENGINE_SHA='6c9c8e3b368eed2002adb85893955378fdbe866f081117c9f85681dee2064e69'
BLOCKS=('primary','technical-repeat');ECOLOGIES=(('rect9x3',9,3,(4,1),4),('rect6x4',6,4,(3,1),6));PHASES=('initial-wet','initial-dry');REPLICATES=2;HORIZON=32
PRIOR_PROBE_COMMIT='ec4dc4d25f61f41134152d93abdac4684742bdb0';PRIOR_EIGHTH_COLD='8b6a8a87e9948cec6286166d5fe5b263f9775271e44f845c96f9a31d5710b632';PRIOR_SHADOW='467eeb78f34288651c4fe67193ef9461757c37eeda24fd2a74d52483eb5cb293'
from .roster import ARMS,check_plan_pairs
PRIOR=[
 {'schema':'i3-native-phase-settlement-dev-20261230/v1','consumed_commit':'4c75fd224304d1db53d8ea4793b0eb2e9acbc5db','original_commit':'3bbf264a4e28a3f57f14203bce3e98ef73c7c290','plan_sha256':'5e01cf46b0ce9b07b3489a3d1afd64a9a73b6bea20504938122ba30cb4443c29','units':8},
 {'schema':'i3-native-funding-boundary-dev-20261230/v1','consumed_commit':'60279576f3f95376c65b27fb727bae5b06a72d5e','original_commit':'16b786fed9470e62decf7b6c2f9370e5baf7ad01','plan_sha256':'c46f0f390542338680f5ab37e936fdfc267f809d2e1e1a45834312c39c7e7420','units':16},
 {'schema':'i3-native-decision-boundary-dev-20261230/v1','consumed_commit':'efd02592d6be64d56e52e86cc070811d6f72cf69','original_commit':'75adebf0d252c7de2dfeba23e5dea535ada3ad0d','plan_sha256':'713d28ce02ab70b09f3062e9c1131def2d878418eee847e290889544816ef7fb','units':16},
 {'schema':'i3-native-funded-prefix-dev-20261230/v1','consumed_commit':'f89fa8fa219be170a8d9e753377c2bc7c0f5b7b0','original_commit':'1f958f755cf2f554f65025fa4327735b8de7caca','plan_sha256':'b0fbbe354c6de2f62b4471aff1fba45d3f539d33bb7d67b584a27043aaad3540','units':32},
 {'schema':'i3-native-learning-transition-dev-20261230/v1','consumed_commit':'683053b972dd4a15124bddc3de7cb165783aedff','original_commit':'68203e1ebe1dc2622320ce9509fcc463bc9ffe1c','plan_sha256':'9fac5c2102f3c1d850062b087bed3b8e3c4f61518c15adc0ee473b7fb1bbbcb0','units':24},
 {'schema':'i3-native-birth-site-return-dev-20261230/v1','consumed_commit':'64a9b56a7a3fe0b699ce0fea1c1f6f5f9835f535','original_commit':'344d010e333f860d6938f4ae8b19a5e35aa30ec7','plan_sha256':'5de058123bb1f47aed23b72999755e9acbe88f6444d6420739b790f5588f64db','units':32},
 {'schema':'i3-native-history-score-dev-20261230/v1','consumed_commit':'3d66a19986771a01b407a1fdda68dd2040a27f9a','original_commit':'e84cd64ef2a166257cb978c97785d9b8694fafce','plan_sha256':'a2b12a9dd0d2bf21cd6de69abcaac567518c6d860f1832ff118068b8ee6a31fe','units':32},
 {'schema':'i3-native-history-profile-pair-dev-20261230/v1','consumed_commit':'bbd0c6b030d9644e124f31e7de3a0cf695bf923d','original_commit':'a270ef1f80409033ca42cad6fa41cf370adc8a8c','plan_sha256':'312da7eb36a39e9e6720345ec4810ac85f7c7fdd0f8426ea1a7ed0350d4ab209','units':16,'paired':True,'distinct_numeric_coordinates':24}]
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def h(b):return hashlib.sha256(b).hexdigest()
def coordinate(label,domain):return (1<<255)|int.from_bytes(hashlib.sha256(f'{DOMAIN}/{domain}/{label}'.encode()).digest(),'big')
def stock(tick,period,phase):return int(phase=='initial-wet')^(tick//period%2)
def spec(condition):
    ecology,phase=condition.split('/');need=next(x for x in ECOLOGIES if x[0]==ecology);_,w,he,spawn,period=need
    if phase not in PHASES:raise ValueError('unknown phase')
    water={spawn:WaterSource(25.,stock(0,period,phase),1,0),(0,0):WaterSource(18.)};food={(w-1,he-1):FoodPatch('nutrient-a',4,4,0)}
    return WorldSpec(name=DOMAIN+'/'+condition,width=w,height=he,spawn=spawn,body=(80.,65.,30.,95.,100.),water=water,food=food,token_effects={'nutrient-a':(16.,0.)},changes=tuple((tick,'water_stock',spawn,stock(tick,period,phase)) for tick in range(1,HORIZON+1)))
def design():
    genome=json.loads(genome_canonical(midpoint()));rows=[]
    for bi,block in enumerate(BLOCKS):
        for ei,(eco,w,he,sp,period) in enumerate(ECOLOGIES):
            for rep in range(REPLICATES):
                pair=f'{block}/{eco}/r{rep}';phase=PHASES[rep];condition=eco+'/'+phase;world=world_snapshot(spec(condition));seed=coordinate(pair,'paired_seed');order=ARMS if (rep+bi+ei)%2==0 else ARMS[::-1]
                for arm in order:
                    label=pair+'/'+arm;rows.append({'unit':label,'pair':pair,'arm':arm,'observer_enabled':arm=='profiled','block':block,'condition':condition,'root':eco,'replicate':rep,'origin_world':list(sp),'origin_personal':[0,0],'period':period,'phase':phase,'index':coordinate(label,'index'),'seed':seed,'world':world,'world_sha256':h(canonical(world))})
    result={'schema':DOMAIN,'engine_source_commit':SOURCE,'engine_source_sha256':ENGINE_SHA,'engine_files':274,'policy':'reference','learning_mode':'normal','trace':True,'observer_decision_diagnostics':True,'observer_full_competition':True,'observer_resource_acquisition':True,'observer_mind_digest':True,'python':{'implementation':'CPython','version':'3.12.16'},'horizon':HORIZON,'genome':genome,'genome_sha256':h(canonical(genome)), 'max_original_bytes_per_unit':8388608,'max_gzip_bytes_per_unit':1048576,'max_profile_bytes_per_unit':2097152,'units':rows,'maximum_lives':16,'maximum_motor_ticks':512,'paired_seed_count':8,'distinct_numeric_coordinates':24,'prior_completed_studies':PRIOR,'prior_probe_commit':PRIOR_PROBE_COMMIT,'prior_eighth_cold_sha256':PRIOR_EIGHTH_COLD,'prior_detached_shadow_sha256':PRIOR_SHADOW,
     'question':'Can an intact native reference life, while the origin is physically dry by a fixed periodically reset stock schedule and geometrically nonvisible, pay a historical fractional target score with both last directly retained bits (wet and dry) in each block? Does the detached profiler preserve native parity on every matched pair?',
     'pair_contract':'Eight new matched engineering pairs, two new geometry roots and two blocks, two opposite preassigned initial water phases per cell, alternating arm order. Each pair intentionally shares a single fresh native seed, same protocol/world/genome/horizon, and built-in observer flags. Distinct indices for all 16 arms. Every seed/index unique across pairs and all prior studies; same seed only within exact preassigned pair, no replacement or rerun. Off/on differ only passive external profiler and separate profile envelope. Raw native output unchanged, except normalization excludes exactly mean_step_ms and run_elapsed_ms (finite nonnegative timing only). No statistical independence or causal effect.',
     'primary_gate':'All eight pairs, sixteen complete sealed arms. Exact canonical native output equality within each pair after dropping only the two declared timing fields, including manifest id, trace and evidence heads, raw trace/motor/funding/learning, built-in resource/competition witnesses and postmortem learned/spatial digests. Both arms native funding/motor checked with unfunded processing still explicit; profiled arm independently links detached before/after state and actual paid score through full trace; control envelope has no profile rows. Any paired divergence stops remaining arms, marks adverse, preserves both originals; no retry or later pair selection.',
     'secondary':'Separate coverage gate: at least one same root with both observed last wet and last dry bits, target nonvisible and defined dry at capture t−1, 0<p<1, both paid branches complete with unequal return values, in each block separately. All assigned arms preserved. No selection by return or admission, all chronological ticks considered; insufficient if no exact root covers both. Report all dry-nonvisible funded opportunities, no score, nonfractional or equal branches, score/admission separately. A scheduled wet target may be missed by native perception; direct here capture is checked against the stock, neighbor perception is not replaced by world truth. Last observation count/age, no causal utility, isolated recall cost, global independence or consciousness claim.',
     'custody':{'claim_ref':'refs/heads/i3-dev-history-periodic-pair-20261230-consumed-once','originals_ref':'refs/heads/i3-dev-history-periodic-pair-20261230-originals','rule':'Atomic create-only marker before exposure. All eight paired seeds and sixteen birth indices consumed together. Preserve exact compressed native originals, separate bound profile envelope (control explicitly absent), input/claim/receipt/dispositions and separate cold report including partial/adverse. No update, deletion or replacement.','independent_external_custody':False},
     'stop':'Exact source, strict paired namespace, fresh-index/seed exclusion including eight earlier native run_life lots (344 distinct coordinates, 320 ordinary and 24 matched), prior restored evidence, atomic remote claim, complete dispositions, no rerun or reselection.',
     'qualification':'DEV_INTERNAL_PROSPECTIVE_PAIRED_OBSERVER_NEUTRALITY_NOT_EXTERNALLY_ATTESTED', 'limits':'Separate matched periodic-origin engineering coverage and method control; not frozen Return V2 or M11; no scientific verdict. Does not prove arbitrary observer neutrality, exact RNG postmortem state beyond observed native outputs, or external independence.'}
    check_plan_pairs(result);return result
def plan():
    import platform
    src=source_snapshot()
    if src['sha256']!=ENGINE_SHA or len(src['files'])!=274 or src['git_head']!=SOURCE or src['working_tree_dirty'] is not False or platform.python_implementation()!='CPython' or platform.python_version()!='3.12.16':raise PermissionError('locked engine checkout and interpreter required')
    return design()
if __name__=='__main__':print(canonical(plan()).decode())
