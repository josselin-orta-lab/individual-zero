"""New prospective autonomous funding-boundary DEV design; no native execution."""
import hashlib,json
from i3.modules.genome import midpoint,canonical as genome_canonical
from i3.modules.world import WorldSpec,WaterSource,FoodPatch
from i3.runtime.provenance import source_snapshot,world_snapshot
DOMAIN="i3-native-decision-boundary-dev-20261230/v1"
SOURCE="839c72ebbd00feb923dafb48949b3c6720f9d167"
ENGINE_SHA="6c9c8e3b368eed2002adb85893955378fdbe866f081117c9f85681dee2064e69"
BLOCKS=("primary","technical-repeat")
RESERVES=(("below-processing",80.,.149),("score-floor-gap",80.,.151),("low-energy-first-score",.082,80.),("low-energy-control",.15,80.))
ECOLOGIES=("near","sparse")
HORIZON=8
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
def h(b):return hashlib.sha256(b).hexdigest()
def coordinate(label,domain):return (1<<255)|int.from_bytes(hashlib.sha256(f"{DOMAIN}/{domain}/{label}".encode()).digest(),"big")
def spec(condition):
    ecology,level=condition.split("/");e,v={k:(e,v) for k,e,v in RESERVES}[level]
    if ecology=="near":
        w,he,spawn=5,5,(2,2);water={(2,2):WaterSource(20.),(3,2):WaterSource(20.)}
        food={(2,3):FoodPatch("nutrient-a",5,5,4)}
    elif ecology=="sparse":
        w,he,spawn=7,3,(3,1);water={(0,0):WaterSource(20.),(6,2):WaterSource(20.)}
        food={(0,2):FoodPatch("nutrient-a",5,5,4),(6,0):FoodPatch("nutrient-a",5,5,4)}
    else:raise ValueError("foreign condition")
    return WorldSpec(name=DOMAIN+"/"+condition,width=w,height=he,spawn=spawn,body=(e,65.,55.,95.,v),water=water,food=food,token_effects={"nutrient-a":(16.,0.)})
def design():
    """Pure fixed design; no World, Mind, reservation or execution."""
    genome=json.loads(genome_canonical(midpoint()));rows=[]
    for block in BLOCKS:
        for ecology in ECOLOGIES:
            for level,_,_ in RESERVES:
                condition=ecology+"/"+level;label=block+"/"+condition;world=world_snapshot(spec(condition))
                rows.append({"unit":label,"block":block,"condition":condition,"index":coordinate(label,"index"),
                             "seed":coordinate(label,"seed"),"world":world,"world_sha256":h(canonical(world))})
    coords=[r[k] for r in rows for k in ("seed","index")]
    if len(coords)!=32 or len(set(coords))!=32 or any(n.bit_length()!=256 for n in coords):raise PermissionError("coordinate collision")
    return {"schema":DOMAIN,"engine_source_commit":SOURCE,"engine_source_sha256":ENGINE_SHA,"engine_files":274,
            "policy":"reference","learning_mode":"normal","trace":True,"observer_decision_diagnostics":True,"observer_full_competition":True,
            "python":{"implementation":"CPython","version":"3.12.16"},"horizon":HORIZON,"genome":genome,
            "max_original_bytes_per_unit":8388608,"max_gzip_bytes_per_unit":1048576,
            "prior_completed_studies":[
              {"schema":"i3-native-phase-settlement-dev-20261230/v1","consumed_commit":"4c75fd224304d1db53d8ea4793b0eb2e9acbc5db","original_commit":"3bbf264a4e28a3f57f14203bce3e98ef73c7c290","plan_sha256":"5e01cf46b0ce9b07b3489a3d1afd64a9a73b6bea20504938122ba30cb4443c29","units":8},
              {"schema":"i3-native-funding-boundary-dev-20261230/v1","consumed_commit":"60279576f3f95376c65b27fb727bae5b06a72d5e","original_commit":"16b786fed9470e62decf7b6c2f9370e5baf7ad01","plan_sha256":"c46f0f390542338680f5ab37e936fdfc267f809d2e1e1a45834312c39c7e7420","units":16}],
            "prior_posthoc_lower_bounds_sha256":"e6b5a21ff277bce77c7a76aa363bb0b97cc3f6ba3d806b6bfc3afb1d4a89dc0e",
            "prior_results":"256 native ticks across 24 lives. 173 no_processing rows below base floor, 7 admitted mixed rows below learning floor, zero no_funded_score and zero control_rejected rows. Source-bound posthoc only.",
            "custody":{"claim_ref":"refs/heads/i3-dev-decision-boundary-20261230-consumed-once",
                       "originals_ref":"refs/heads/i3-dev-decision-boundary-20261230-originals",
                       "rule":"Create-only Git marker before exposure. All sixteen coordinates consumed together. Preserve exact compressed native originals, input/binding/marker/receipts/dispositions and separate cold report in content-addressed Git commit, even if incomplete. No update, deletion or replacement.",
                       "independent_external_custody":False},"genome_sha256":h(canonical(genome)),
            "units":rows,"maximum_lives":16,"maximum_motor_ticks":128,
            "question":"Can intact autonomous native decisions expose paid processing without a funded score, separately from funded scores followed by all native controls rejected?",
            "source_threshold_basis":"Vigilance base processing 3 cycles ×0.05=0.15; every simulated step costs at least 0.002 vigilance. Fixed V=0.149 and 0.151 (E80) test the source-derived gap. E=0.082 and 0.15 (V80) bracket the 3-cycle energy floor 0.06 plus memory service and remain below most motor energy thresholds. Sleep is not removed or forced; may be admitted. No retuning after exposure.",
            "primary_gate":"All 16 originals seal; both blocks separately contain >=1 native NO_FUNDED_SCORE row with positive paid base and zero funded scores, and >=1 NO_FUNDED_MOTOR row with nonempty paid scores and all controls rejected. Otherwise INSUFFICIENT_COVERAGE. Do not equate rejected control with voluntary or affordable refusal.",
            "secondary":"Counts of all four funding categories, mixed learning-work rows, prior-bound floor classification and paid score counts, no global scientific claim. Observer witnesses are raw-custodied, not native evidence_head.",
            "limits":"Only reference policy autonomous action; no hidden-world oracle, motor forcing, changes of law or body after initial spawn, no science or effect claim.",
            "stop":"Exact source, new-index/seed exclusion including both previous consumed native run_life lots, atomic remote claim and originals, complete 16 dispositions, no rerun or reselection.",
            "qualification":"DEV_INTERNAL_PROSPECTIVE_NOT_EXTERNALLY_ATTESTED"}
def plan():
    import platform
    source=source_snapshot()
    if (source["sha256"]!=ENGINE_SHA or len(source["files"])!=274 or source["git_head"]!=SOURCE
            or source["working_tree_dirty"] is not False
            or platform.python_implementation()!="CPython" or platform.python_version()!="3.12.16"):
        raise PermissionError("locked engine checkout and interpreter required")
    return design()
if __name__=="__main__":print(canonical(plan()).decode())
