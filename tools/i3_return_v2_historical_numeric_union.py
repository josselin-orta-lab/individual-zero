"""Reproduce the historical numeric union in memory; no operational package."""
import argparse
from collections import Counter
import io
from pathlib import Path
import subprocess
import tarfile
import zipfile

from tools import i3_return_v2_tracked_json_crosscheck as R
from tools import i3_return_v2_preexposure_plan_crosscheck as P

TRACKED_PIN = "ac58f25aa6e2c5ded06eb920838ca4636e43d68f31448dfc0fee2feb73498ae0"
F1_ROSTER_PIN = "3b567862dd51d637877e31ed70cf8bfd615524c1657db43889d4d86e2d6df9ca"
HISTORICAL_PIN = "05ecec1322cb9d5168b1922533e7d5f01f3b57bd6030c52ba2175e0a3ae17f1d"
PHASES = {"G0":9216, "G1":18432, "G2":36864}
BASE = Path(__file__).resolve().parents[1]


def seed_hash(seeds):
    return R.digest(R.canonical(sorted(seeds)))


def need(ok, message):
    if not ok:
        raise ValueError(message)


def e2_manifest(raw, phase, expected):
    v = R.strict(raw)
    need(v["schema"]=="i3-two-phase-panel/v1" and v["status"]=="GENERATED"
         and v["failure"] is None and v["planned"]==v["generated"]==expected==len(v["files"]),
         "manifest count/status")
    need(all(type(row["identity"]["generation"]) is int and
             row["identity"]["generation"]==int(phase[1:]) for row in v["files"]),
         "manifest generation")
    values = [row["identity"]["life_seed"] for row in v["files"]]
    need(all(type(x) is int and x>0 for x in values) and len(set(values))==expected
         and Counter(values)==Counter(R.explicit_life_seeds(v)), "manifest explicit seed roster")
    return set(values)


def e2_archive(raw, record):
    need(type(raw) is bytes and len(raw)==record["size_in_bytes"]
         and "sha256:"+R.digest(raw)==record["digest"], "E2 ZIP differs")
    science = record["id"] == P.E2[-1]
    tar_name = "METADATA.tar" if science else "metadata.tar"
    receipt_name = "SCIENCE_CORE.json" if science else "RUN_RECEIPT.json"
    prefix = "./native-originals/" if science else "./"
    expected_members = {prefix+"PHYSICAL_"+phase+"/"+phase+"/MANIFEST."+ext:(phase,ext)
                        for phase in PHASES for ext in ("json","sha256")}
    seals = {}
    per_phase = {}
    seeds=set()
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        need(len(z.namelist())==2 and set(z.namelist())=={tar_name,receipt_name}
             and z.testzip() is None, "E2 ZIP entries/CRC")
        seen=set()
        with z.open(tar_name) as stream,tarfile.open(fileobj=stream,mode="r|*") as archive:
            for member in archive:
                need(member.name not in seen, "duplicate TAR entry")
                seen.add(member.name)
                if member.name not in expected_members:
                    continue
                need(member.isfile(), "nonregular manifest")
                phase,ext=expected_members[member.name]
                exact=archive.extractfile(member).read()
                if ext=="sha256":
                    seals[phase]=exact
                else:
                    values=e2_manifest(exact,phase,PHASES[phase])
                    need(not seeds.intersection(values),"phase seed overlap")
                    seeds.update(values)
                    per_phase[phase]={"manifest_path":member.name,"manifest_sha256":R.digest(exact),
                                     "manifest_bytes":len(exact),"declared_identity_count":PHASES[phase],
                                     "distinct_life_seeds":len(values),"sorted_seed_sha256":seed_hash(values)}
    need(set(per_phase)==set(seals)==set(PHASES),"all three manifests and sidecars")
    for phase in PHASES:
        need(seals[phase]==(per_phase[phase]["manifest_sha256"]+"\n").encode(),"manifest seal differs")
    return seeds,{"id":record["id"],"phases":per_phase}


def f1_seeds(roster_raw, read):
    need(R.digest(roster_raw)==F1_ROSTER_PIN,"F1 roster differs")
    rows=R.strict(roster_raw)
    need(len(rows)==12 and len({r["file"] for r in rows})==12,"F1 sources")
    grid=set()
    marker=set()
    for r in rows:
        raw=read(r["file"])
        need(len(raw)==r["bytes"] and R.digest(raw)==r["sha256"],"F1 raw object differs")
        v=R.strict(raw)
        if r["kind"]=="grid":
            def scan(x):
                if type(x) is dict:
                    for k,y in x.items():
                        if k in ("seed","life_seed"):
                            need(type(y) is int and y>0,"invalid explicit seed")
                            yield y
                        else:
                            yield from scan(y)
                elif type(x) is list:
                    for y in x:
                        yield from scan(y)
            grid.update(scan(v))
        elif r["kind"]=="marker":
            need(all(type(x) is int and x>0 for x in v["seeds"]),"invalid marker seed")
            marker.update(v["seeds"])
        else:
            raise ValueError("unexpected F1 source")
    need(len(grid)==224 and len(marker)==176 and marker<=grid
         and seed_hash(grid)=="1b52920c35c24e99b53377c14de12f8aeaac061a93abdc16db8bb6e00b31051e"
         and seed_hash(marker)=="e8b973b9831b15358712111c69638ddeea24573824d9079c0f41e1e5d079ecdf",
         "F1 historical subset differs")
    return grid, marker


def union_receipt(hist, tracked, grid, marker, candidates, ex):
    need(marker<=grid,"marker not subset")
    full=hist|tracked|grid|marker
    result={"distinct_union":len(full),"union_sha256":seed_hash(full),
            "historical":len(hist),"tracked":len(tracked),"grids":len(grid),"markers_subset":len(marker),
            "historical_tracked_overlap":len(hist&tracked),"historical_grid_overlap":len(hist&grid),
            "tracked_grid_overlap":len(tracked&grid),"candidate_hits":sorted(candidates&full),
            "matches_frozen_combined_digest":seed_hash(full)==ex["combined_sorted_seed_sha256"],
            "matches_frozen_count":len(full)==ex["combined_distinct_life_seeds"],
            "scope":"NUMERIC_UNION_READBACK_ONLY_NOT_PACKAGE_RECONSTRUCTION_OR_ADMISSION"}
    need(result["matches_frozen_combined_digest"] and result["matches_frozen_count"],"historical union differs")
    return result


def review(manifest_raw,plan_roster_raw,tracked_roster_raw,f1_roster_raw,read_zip,read_f1,git):
    need(R.digest(manifest_raw)==R.MANIFEST_PIN and R.digest(plan_roster_raw)==P.ROSTER_PIN
         and R.digest(tracked_roster_raw)==TRACKED_PIN,"exact source pins")
    m=R.strict(manifest_raw)
    candidates=[u[2] for u in m["allocation"]["units"]]
    need(len(candidates)==len(set(candidates))==16 and
         all(type(x) is int and x>0 for x in candidates),"candidate roster")
    cand=set(candidates)
    rows=R.strict(plan_roster_raw)
    need(tuple(x["id"] for x in rows)==tuple(i for group in P.GROUPS for i in group)+P.E2,
         "exact 18 artifact IDs")
    planned=set()
    for i,r in enumerate(rows[:15]):
        values,_=P.read_plan(read_zip(r["name"]+".zip"),r,i//3)
        need(not planned.intersection(values),"inter-plan overlap")
        planned.update(values)
    need(len(planned)==6912 and seed_hash(planned)=="f5cf0ae98d80164aa281fcceacdeb7c435a85940dcd0d7b9d4ec90076b7af98f","plan subset")
    e2=set()
    receipts=[]
    for r in rows[15:]:
        values,receipt=e2_archive(read_zip(r["name"]+".zip"),r)
        need(not e2.intersection(values),"E2 inter-artifact overlap")
        e2.update(values)
        receipts.append(receipt)
    need(len(e2)==193536 and not planned.intersection(e2),"historical disjoint roster")
    hist=planned|e2
    need(len(hist)==200448 and seed_hash(hist)==HISTORICAL_PIN,"historical numeric inventory")
    # Repeat exact tree and raw object verification, then gather only explicit life_seed.
    inventory,_=R.review(git,manifest_raw)
    need(inventory==R.strict(tracked_roster_raw),"tracked roster differs")
    tracked=set()
    for r in inventory:
        raw=git("cat-file","blob",r["blob"])
        need(R.digest(raw)==r["sha256"],"tracked raw object differs")
        tracked.update(R.explicit_life_seeds(R.strict(raw)))
    need(len(tracked)==132 and seed_hash(tracked)==R.SEED_PIN,"tracked subset")
    grid,marker=f1_seeds(f1_roster_raw,read_f1)
    historical={"scope":"18_HISTORICAL_METADATA_AND_PLAN_ARTIFACTS_ONLY","e2_payloads_read":3,
                "e2_manifest_count":9,"e2_distinct_life_seeds":len(e2),"e2_seed_sha256":seed_hash(e2),
                "plan_distinct_life_seeds":len(planned),"plan_seed_sha256":seed_hash(planned),
                "historical_distinct_life_seeds":len(hist),"historical_seed_sha256":seed_hash(hist),
                "candidate_life_seeds":len(cand),"numeric_intersection":sorted(cand&hist),
                "per_artifact":receipts,"source_roster_sha256":P.ROSTER_PIN,
                "raw_life_payloads_read":False,"global_freshness_established":False,
                "package_restored":False,"activation":"NOT_AUTHORIZED","scientific_verdict":"NOT_ISSUED"}
    return historical,union_receipt(hist,tracked,grid,marker,cand,m["reviewed_exclusions"])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip_dir",type=Path)
    parser.add_argument("bare_repo",type=Path)
    parser.add_argument("f1_dir",type=Path)
    parser.add_argument("manifest",type=Path)
    args=parser.parse_args()
    def git(*cmd):
        return subprocess.check_output(["git","--no-replace-objects",
                                        "--git-dir="+str(args.bare_repo.resolve()),*cmd])
    studies=BASE/"docs/research/studies"
    def roster(study):
        return (studies/study/"SOURCE_ROSTER.json").read_bytes()
    hist,union=review(args.manifest.read_bytes(),
                      roster("i3-return-v2-preexposure-plan-crosscheck-20270102"),
                      roster("i3-return-v2-tracked-json-crosscheck-20270102"),
                      roster("i3-return-v2-forensic-marker-grid-crosscheck-20270102"),
                      lambda n:(args.zip_dir/n).read_bytes(),lambda n:(args.f1_dir/n).read_bytes(),git)
    print(R.canonical({"e2_readback":hist,"combined_readback":union}).decode())


if __name__=="__main__":
    main()
