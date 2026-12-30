"""New prospective autonomous funding-boundary DEV design; no native execution."""
import hashlib,json
from i3.modules.genome import midpoint,canonical as genome_canonical
from i3.modules.world import WorldSpec,WaterSource,FoodPatch
from i3.runtime.provenance import source_snapshot,world_snapshot
DOMAIN="i3-native-funding-boundary-dev-20261230/v1"
SOURCE="839c72ebbd00feb923dafb48949b3c6720f9d167"
ENGINE_SHA="6c9c8e3b368eed2002adb85893955378fdbe866f081117c9f85681dee2064e69"
BLOCKS=("primary","technical-repeat")
VIGILANCE=(("below-processing",.12),("near-processing",.18),("partial-budget",.35),("above-base",.70))
ECOLOGIES=("near","sparse")
HORIZON=8
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
def h(b):return hashlib.sha256(b).hexdigest()
def coordinate(label,domain):return (1<<255)|int.from_bytes(hashlib.sha256(f"{DOMAIN}/{domain}/{label}".encode()).digest(),"big")
def spec(condition):
    ecology,level=condition.split("/");v=dict(VIGILANCE)[level]
    if ecology=="near":
        w,he,spawn=5,5,(2,2);water={(2,2):WaterSource(20.),(3,2):WaterSource(20.)}
        food={(2,3):FoodPatch("nutrient-a",5,5,4)}
    elif ecology=="sparse":
        w,he,spawn=7,3,(3,1);water={(0,0):WaterSource(20.),(6,2):WaterSource(20.)}
        food={(0,2):FoodPatch("nutrient-a",5,5,4),(6,0):FoodPatch("nutrient-a",5,5,4)}
    else:raise ValueError("foreign condition")
    return WorldSpec(name=DOMAIN+"/"+condition,width=w,height=he,spawn=spawn,body=(80.,65.,55.,95.,v),water=water,food=food,token_effects={"nutrient-a":(16.,0.)})
def design():
    """Pure fixed design; no World, Mind, reservation or execution."""
    genome=json.loads(genome_canonical(midpoint()));rows=[]
    for block in BLOCKS:
        for ecology in ECOLOGIES:
            for level,_ in VIGILANCE:
                condition=ecology+"/"+level;label=block+"/"+condition;world=world_snapshot(spec(condition))
                rows.append({"unit":label,"block":block,"condition":condition,"index":coordinate(label,"index"),
                             "seed":coordinate(label,"seed"),"world":world,"world_sha256":h(canonical(world))})
    coords=[r[k] for r in rows for k in ("seed","index")]
    if len(coords)!=32 or len(set(coords))!=32 or any(n.bit_length()!=256 for n in coords):raise PermissionError("coordinate collision")
    return {"schema":DOMAIN,"engine_source_commit":SOURCE,"engine_source_sha256":ENGINE_SHA,"engine_files":274,
            "policy":"reference","learning_mode":"normal","trace":True,"observer_decision_diagnostics":True,"observer_full_competition":True,
            "python":{"implementation":"CPython","version":"3.12.16"},"horizon":HORIZON,"genome":genome,
            "max_original_bytes_per_unit":8388608,"max_gzip_bytes_per_unit":1048576,
            "prior_phase_original_commit":"3bbf264a4e28a3f57f14203bce3e98ef73c7c290",
            "prior_phase_plan_sha256":"5e01cf46b0ce9b07b3489a3d1afd64a9a73b6bea20504938122ba30cb4443c29",
            "prior_phase_consumed_commit":"4c75fd224304d1db53d8ea4793b0eb2e9acbc5db",
            "prior_phase_result":"64 FUNDED decision+learning work rows; 64 NO_PROCESSING_BUDGET zero both. All eight horizon-censored, zero mixed admitted paid-decision/zero-learning rows.",
            "custody":{"claim_ref":"refs/heads/i3-dev-funding-boundary-20261230-consumed-once",
                       "originals_ref":"refs/heads/i3-dev-funding-boundary-20261230-originals",
                       "rule":"Create-only Git marker before exposure. All sixteen coordinates consumed together. Preserve exact compressed native originals, input/binding/marker/receipts/dispositions and separate cold report in content-addressed Git commit, even if incomplete. No update, deletion or replacement.",
                       "independent_external_custody":False},"genome_sha256":h(canonical(genome)),
            "units":rows,"maximum_lives":16,"maximum_motor_ticks":128,
            "question":"Does an autonomous reference life expose paid decision work with zero learning work, including native admitted motors, and separate no processing, no funded score and control rejection?",
            "source_threshold_basis":"Default vigilance per cycle 0.05, base processing 3 cycles = 0.15; outcome learning base >=2 cycles = 0.10 before simulated steps. Four predeclared broad initial vigilance levels 0.12 / 0.18 / 0.35 / 0.70, energy 80 throughout; no tuning after exposure.",
            "primary_gate":"Both distinct blocks each contain >=1 complete sealed row with positive paid decision work, admitted native motor, nonterminal state and zero learning work. Every assigned unit must seal. No processing, no score and no control are classified separately; no inference that all categories must occur. If no qualifying pair of blocks, INSUFFICIENT_COVERAGE.",
            "secondary":"Counts of native funding labels, score witness and control attempt categories per assigned unit and block. The trace info and external witness are raw-custodied observations, not part of the native evidence_head. Zero learning does not prove a voluntary refusal.",
            "limits":"Only reference policy autonomous action; no hidden-world oracle, forced motor, modified law or body after initial spawn, no science or effect claim.",
            "stop":"Exact source, new-index/seed exclusion including the phase-settlement consumed lot, atomic remote claim and originals, complete 16 dispositions, no rerun or reselection.",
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
