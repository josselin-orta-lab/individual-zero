"""Subset readback of seven old F1 grids and five consumption documents.

No execution, marker creation, reservation, global exclusion delta, or new
admission. The caller supplies exact archived JSON bytes, not a new grid.
"""
import json
from pathlib import Path
import sys
from tools import i3_return_v2_archived_dev_coordinate_crosscheck as R

STUDY = "docs/research/studies/i3-return-v2-forensic-marker-grid-crosscheck-20270102"
ROSTER_PIN = "3b567862dd51d637877e31ed70cf8bfd615524c1657db43889d4d86e2d6df9ca"
FORENSIC_ZIP = "0e5dca92b03d20440f4f4e1e18d9258ba34e1c8b856a10a47f75d556d17bba52"
BASELINE = "fd36dafbea288913eb7383e086c051809ed1200d"


def explicit_seeds(v):
    if type(v) is dict:
        for k,x in v.items():
            if k in ("seed","life_seed"):
                R.need(type(x) is int and x>0,"exact explicit seed")
                yield x
            else:
                yield from explicit_seeds(x)
    elif type(v) is list:
        for x in v:
            yield from explicit_seeds(x)


def read_exact(raw, rec):
    R.need(type(raw) is bytes and len(raw)==rec["bytes"] and R.digest(raw)==rec["sha256"],
           "archived raw object differs")
    v=json.loads(raw)
    R.need(type(v) is dict,"exact JSON object")
    return v


def review(manifest_raw, roster_raw, supplied):
    m=R.strict(manifest_raw,R.MANIFEST_PIN)
    roster=R.strict(roster_raw,ROSTER_PIN)
    R.need(len(roster)==12 and len({r["file"] for r in roster})==12,"exact marker/grid roster")
    grids={}
    markers={}
    all_grid=set()
    all_origin=set()
    all_marker=set()
    grid_rows=[]
    marker_rows=[]
    for r in roster:
        v=read_exact(supplied(r["file"]),r)
        stage=r["stage"]
        if r["kind"]=="grid":
            R.need(r["commit"]==BASELINE and stage not in grids,"grid source identity")
            seeds=set(explicit_seeds(v))
            origins=[x["seed"] for x in v["origins"]]
            R.need(len(origins)==len(set(origins)) and set(origins)<=seeds and not all_grid&seeds,
                   "grid seed roster")
            grids[stage]=(r,v)
            all_grid.update(seeds)
            all_origin.update(origins)
            grid_rows.append({"stage":stage,"origin_seeds":len(origins),"explicit_seeds":len(seeds)})
        elif r["kind"]=="marker":
            R.need(stage not in markers and v["repository"]=="josselin-orta-lab/individual-zero"
                   and v.get("ref",v.get("reservation_ref"))==r["ref"].replace("refs/remotes/origin/","refs/heads/")
                   and v.get("no_retry",v.get("no_retry_even_after_failure")) is True
                   and "CONSUMED_BEFORE_ANY" in v["state"],"archived marker identity/no retry")
            seeds=v["seeds"]
            R.need(type(seeds) is list and all(type(x) is int and x>0 for x in seeds)
                   and len(seeds)==len(set(seeds))==r["seed_count"] and not all_marker&set(seeds),
                   "marker seed roster")
            markers[stage]=(r,v)
            all_marker.update(seeds)
            marker_rows.append({"stage":stage,"seed_count":len(seeds)})
        else:
            raise ValueError("unexpected evidence kind")
    R.need(set(grids)==set("IJKLMNO") and set(markers)==set("KLMNO"),"exact F1 subset")
    for stage,(r,v) in markers.items():
        gr,g=grids[stage]
        R.need(v.get("grid_blob",v.get("frozen_grid_blob"))==gr["blob"]
               and v["seeds"]==[x["seed"] for x in g["origins"]]
               and v["root_ids"]==[x["id"] for x in g["origins"]],"marker/grid exact origin order")
    ex=m["reviewed_exclusions"]
    R.need(len(all_grid)==ex["f1_grid_seeds"]==224 and len(all_origin)==208
           and len(all_marker)==ex["operational_git_marker_seeds"]==176
           and len(markers)==ex["operational_git_markers"]==5 and all_marker<=all_origin<=all_grid,
           "frozen subset counts")
    candidates=[u[2] for u in m["allocation"]["units"]]
    hits=R.compare(candidates,all_grid|all_marker)
    return {"scope":"ARCHIVED_F1_MARKER_GRID_SUBSET_ONLY_NOT_GLOBAL_EXCLUSION_OR_ADMISSION",
            "source_forensic_zip_sha256":FORENSIC_ZIP,"archived_main_baseline":BASELINE,
            "manifest_sha256":R.MANIFEST_PIN,"roster_sha256":ROSTER_PIN,
            "markers":marker_rows,"grids":grid_rows,"marker_seeds":len(all_marker),
            "grid_explicit_seeds":len(all_grid),"grid_origin_seeds":len(all_origin),
            "grid_non_origin_explicit_seeds":len(all_grid-all_origin),
            "marker_seed_subset_of_grids":all_marker<=all_grid,
            "unique_subset_seeds":len(all_grid|all_marker),
            "marker_seed_sha256":R.digest(R.canonical(sorted(all_marker))[:-1]),
            "grid_seed_sha256":R.digest(R.canonical(sorted(all_grid))[:-1]),
            "candidate_life_seeds":len(candidates),"numeric_intersection":hits,
            "historical_full_exclusion_set_rechecked":False,"current_global_history_reviewed":False,
            "package_restored":False,"scientific_verdict":"NOT_ISSUED","activation":"NOT_AUTHORIZED"}


if __name__=="__main__":
    supplied=Path(sys.argv[1])
    out=review((R.ROOT/R.MANIFEST).read_bytes(),(R.ROOT/STUDY/"SOURCE_ROSTER.json").read_bytes(),
               lambda f:(supplied/f).read_bytes())
    print(json.dumps(out,sort_keys=True,separators=(",",":")))
