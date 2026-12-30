"""New native run_life engineering plan; pure WorldSpec construction, no life."""
import hashlib,json
from i3.modules.genome import midpoint,canonical as genome_canonical
from i3.modules.world import WorldSpec,WaterSource,FoodPatch
from i3.runtime.provenance import source_snapshot,world_snapshot
DOMAIN="i3-native-phase-settlement-dev-20261230/v1"
HORIZON=16
BLOCKS=("primary","technical-repeat")
CONDITIONS=("near/ample","near/constrained","sparse/ample","sparse/constrained")
SOURCE="839c72ebbd00feb923dafb48949b3c6720f9d167"
ENGINE_SHA="6c9c8e3b368eed2002adb85893955378fdbe866f081117c9f85681dee2064e69"

def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
def h(b):return hashlib.sha256(b).hexdigest()
def coordinate(label,domain):
    # Disjoint width versus the prior reviewed inventory's uint128 contract.
    # This study is ordinary native run_life, not the signed-64-bit
    # NativeEngineeringSession/Return V2 reservation domain.
    return (1<<255)|int.from_bytes(hashlib.sha256(f"{DOMAIN}/{domain}/{label}".encode()).digest(),"big")
def spec(condition):
    shape,state=condition.split("/")
    body=(80.,65.,55.,95.,80.) if state=="ample" else (.2,65.,55.,95.,.06)
    if shape=="near":
        w,hgt,spawn=5,5,(2,2);water={(2,2):WaterSource(20.),(3,2):WaterSource(20.)}
        food={(2,3):FoodPatch("nutrient-a",5,5,4)}
    elif shape=="sparse":
        w,hgt,spawn=7,3,(3,1);water={(0,0):WaterSource(20.),(6,2):WaterSource(20.)}
        food={(0,2):FoodPatch("nutrient-a",5,5,4),(6,0):FoodPatch("nutrient-a",5,5,4)}
    else:raise ValueError("foreign condition")
    return WorldSpec(name=DOMAIN+"/"+condition,width=w,height=hgt,spawn=spawn,body=body,
                     water=water,food=food,token_effects={"nutrient-a":(16.,0.)})
def design():
    """Pure fixed design. This does not certify the currently loaded source."""
    genome=json.loads(genome_canonical(midpoint()))
    rows=[]
    for block in BLOCKS:
        for condition in CONDITIONS:
            label=f"{block}/{condition}"
            world=world_snapshot(spec(condition))
            rows.append({"unit":label,"block":block,"condition":condition,"index":coordinate(label,"index"),
                         "seed":coordinate(label,"seed"),"world":world,"world_sha256":h(canonical(world))})
    coordinates=[r[k] for r in rows for k in ("seed","index")]
    if len(set(coordinates))!=16 or any(n.bit_length()!=256 for n in coordinates):
        raise PermissionError("fixed coordinate uniqueness/width")
    return {"schema":DOMAIN,"engine_source_commit":SOURCE,"engine_source_sha256":ENGINE_SHA,"engine_files":274,
            "policy":"reference","learning_mode":"normal","trace":True,"horizon":HORIZON,"genome":genome,
            "python":{"implementation":"CPython","version":"3.12.16"},"max_original_bytes_per_unit":8388608,"max_gzip_bytes_per_unit":1048576,
            "custody":{"claim_ref":"refs/heads/i3-dev-phase-settlement-20261230-consumed-once",
                       "originals_ref":"refs/heads/i3-dev-phase-settlement-20261230-originals",
                       "rule":"Create-only Git marker before exposure. All eight coordinates consumed together. Preserve exact compressed native originals, input/binding/marker/receipts/dispositions and separate cold report in content-addressed Git commit, even if incomplete. No update, deletion or replacement.",
                       "independent_external_custody":False},
            "genome_sha256":h(canonical(genome)),"units":rows,"maximum_lives":8,"maximum_motor_ticks":128,
            "qualification":"DEV_INTERNAL_PROSPECTIVE_NOT_EXTERNALLY_ATTESTED",
            "question":"Can separate decision and learning funding of native autonomous reference lives be accounted from detached complete traces?",
            "falsifier":"Any manifest, contiguous trace, evidence-chain, cost, phase body, phase-total or terminal discrepancy.",
            "coverage":"Each block separately includes at least one positive learning work phase and one zero learning work phase; otherwise INSUFFICIENT_COVERAGE, never assume refusal.",
            "controls":"Fixed 2x2 ecology/funding boundary; technical repeat uses new coordinates, no paired-life identity or effect claim.",
            "stop":"One assigned attempt per unit, no reselection or rerun; stop entire batch at missing/invalid original or failed custody. Preserve adverse/dead/incomplete statuses.",
            "bounds":"No hidden-world oracle, motor forcing, candidate information or learning ablation. No scientific verdict or M11 production claim.",
            "exclusion_basis":"Candidate 256-bit namespace disjoint by width from historical reviewed 128-bit inventory contract; explicit live claims and source review still required before reservation; no global freshness assertion."}
def plan():
    import platform
    source=source_snapshot()
    if (source["sha256"]!=ENGINE_SHA or len(source["files"])!=274 or source["git_head"]!=SOURCE
            or source["working_tree_dirty"] is not False
            or platform.python_implementation()!="CPython" or platform.python_version()!="3.12.16"):
        raise PermissionError("locked engine checkout and interpreter required")
    return design()

if __name__=="__main__":
    print(canonical(plan()).decode())
