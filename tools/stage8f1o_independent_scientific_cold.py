"""F1O independent scientific cold, Python 3.12 stdlib; NEVER runs the engine."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from math import fsum
from pathlib import Path
import sys
import os

from tools import stage8f1o_prereg_static_guard as F
from tools import stage8f1o_one_shot_reservation as R
from tools import stage8f1o_one_shot_evidence as E
from tools import stage8f1o_dev_cold as C

REPORT="F1O_INDEPENDENT_COLD_T24.json"
STATUS="F1O_FINAL_STATUS.json"


def check(ok,why):
    if not ok: raise ValueError("F1O science cold: "+why)


def release_assets(directory,receipt):
    """Cold consumes downloaded immutable release assets, not producer aggregates."""
    directory=Path(directory)
    rel=R.api("GET","/releases/tags/"+R.RAW_TAG)
    check(rel.get("immutable") is True and rel.get("tag_name")==R.RAW_TAG
          and rel.get("target_commitish")==receipt["reservation_commit"],"RAW not immutable/claim-bound")
    ref=R.api("GET","/git/ref/tags/"+R.RAW_TAG)["object"]
    if ref["type"]=="tag":
        ref=R.api("GET","/git/tags/"+ref["sha"])["object"]
    check(ref["type"]=="commit" and ref["sha"]==receipt["reservation_commit"],
          "RAW tag does not target reservation")
    files={p.name:p for p in directory.iterdir() if p.is_file()}
    expected={E.RESERVATION,E.ARCHIVE,E.MANIFEST}
    allowed=expected|{E.START}
    check(expected<=set(files)<=allowed and len(files)==len(list(directory.iterdir())),
          "RAW asset set missing or unexpected")
    assets=rel["assets"]
    listed={a["name"]:a for a in assets}
    check(len(assets)==len(listed) and set(listed)==set(files),"RAW release asset listing differs")
    for name,p in files.items():
        check(listed[name].get("digest")=="sha256:"+E.digest(p.read_bytes())
              and listed[name].get("size")==p.stat().st_size,"immutable asset digest mismatch "+name)
    return {"tag":R.RAW_TAG,"target":receipt["reservation_commit"],"immutable":True,
            "asset_sha256_verified":len(files)}


def describe(rows):
    pairs=[p for r in rows for p in r["pairs"]]
    groups={}
    for p in pairs: groups.setdefault(p["action"],[]).append(p)
    def summary(xs):
        n=len(xs)
        masked=[fsum(abs(p["masked"][i]-p["target"][i]) for p in xs)/n for i in range(5)]
        corrected=[fsum(abs(p["corrected"][i]-p["target"][i]) for p in xs)/n for i in range(5)]
        return {"pairs":n,"masked_mae_channels":masked,"corrected_mae_channels":corrected,
                "gain_channels":[a-b for a,b in zip(masked,corrected)],
                "matched":sum(p["matched"] for p in xs),
                "clipped_channels":{m:sum(p["clipped"][m] for p in xs) for m in R.ORDERS[0]}}
    return {"channels":["energy","food","water","integrity","vigilance"],
            "all":summary(pairs),"by_action":{k:summary(v) for k,v in sorted(groups.items())}}


def audit(raw_dir,output):
    raw_dir=Path(raw_dir);output=Path(output)
    output.mkdir(parents=True,exist_ok=False)
    receipt=json.loads((raw_dir/E.RESERVATION).read_bytes())
    claim=R.verify(receipt)
    custody=release_assets(raw_dir,receipt)
    manifest=E.unpack(raw_dir,output/"decoded",receipt=receipt)
    report={"schema":"i3-f1o-independent-scientific-cold-T24/v1","phase":"F1O_HELDOUT_RELEASE",
            "run_id":claim["run_id"],"source_commit":claim["head_sha"],"source_tree":claim["tree"],
            "reservation_commit":receipt["reservation_commit"],"grid_blob":F.GRID_BLOB,
            "protocol_blob":F.PROTOCOL_BLOB,"raw_custody":custody,
            "raw_manifest_sha256":E.digest((raw_dir/E.MANIFEST).read_bytes()),
            "original_archive_sha256":manifest["archive_sha256"],
            "original_gzips_byte_verified":manifest["original_gzip_count"],
            "calibration_only":True,"no_retry":True,"stage2":"NOT_ISSUED/HOLD_NO_VERDICT"}
    rows=[]
    try:
        check(manifest["original_gzip_count"]==96 and
              json.loads((raw_dir/E.START).read_bytes())==E.start_marker(receipt),
              "missing original trajectories or prebirth start lock")
        grid,_=F.check_files()
        first=None
        for origin,order,obj in E.verified_entries(output/"decoded",grid,claim):
            pairs=[]
            C.life(obj,origin,grid,"SCIENCE",tuple(order),scientific=True,pairs=pairs)
            if order==R.ORDERS[0]:
                first=obj
                first_pairs=pairs
            else:
                check(first is not None and
                      {k:v for k,v in first.items() if k!="order"}==
                      {k:v for k,v in obj.items() if k!="order"} and first_pairs==pairs,
                      "reverse order affected native life or predictions")
                rows.append({"id":origin["id"],"ecology":origin["ecology"],"pairs":first_pairs,
                             "independent_quality_verified":True})
                first=None
        check(len(rows)==48 and first is None,"incomplete origin set")
        result=F.reference_verdict(grid,rows)
        check(result["verdict"] in (F.POSITIVE,F.NEGATIVE),"invalid primary arithmetic")
        report.update(result=result,per_root=rows,descriptive=describe(rows),
                      independent_roots_verified=48,order_shams_verified=48,
                      native_steps_verified=2304,evaluation_pairs_unique=768)
    except (ValueError,RuntimeError,AssertionError,KeyError,TypeError,IndexError,OSError,EOFError) as exc:
        # All existing bytes were verified first. A quality failure is not a
        # negative scientific effect; never substitute or repeat a native life.
        report.update(result={"verdict":F.INCONCLUSIVE,"motor_or_adaptation_claim_allowed":False},
                      quality_failure={"type":type(exc).__name__,"reason":str(exc)},
                      independent_roots_verified=len(rows))
    check(not any(x=="i3" or x.startswith("i3.") for x in sys.modules),"cold imported native engine")
    R.write_once(output/REPORT,R.canonical(report)+b"\n")
    print(json.dumps({"verdict":report["result"]["verdict"],
                      "roots":report["independent_roots_verified"],
                      "original_gzip":report["original_gzips_byte_verified"]},sort_keys=True))
    return report


def publish_status(directory,cold_job,receipt_path):
    directory=Path(directory)
    directory.mkdir(parents=True,exist_ok=True)
    receipt=json.loads(Path(receipt_path).read_bytes())
    claim=R.verify(receipt)
    p=directory/REPORT
    report=None
    if cold_job=="success" and p.is_file():
        report=json.loads(p.read_bytes())
        check(report["schema"]=="i3-f1o-independent-scientific-cold-T24/v1"
              and report["run_id"]==claim["run_id"] and report["source_commit"]==claim["head_sha"]
              and report["reservation_commit"]==receipt["reservation_commit"]
              and report["source_tree"]==claim["tree"] and report["grid_blob"]==F.GRID_BLOB
              and report["protocol_blob"]==F.PROTOCOL_BLOB
              and report["raw_custody"]["immutable"] is True
              and report["result"]["verdict"] in (F.POSITIVE,F.NEGATIVE,F.INCONCLUSIVE),
              "cold status source mismatch")
        if report["result"]["verdict"]!=F.INCONCLUSIVE:
            check(report["independent_roots_verified"]==48 and
                  report["original_gzips_byte_verified"]==96 and
                  report["evaluation_pairs_unique"]==768 and report["order_shams_verified"]==48,
                  "incomplete positive/negative report")
    status={"schema":"i3-f1o-first-only-terminal/v1","run_id":claim["run_id"],
            "reservation_commit":receipt["reservation_commit"],
            "allocation_consumed":True,"native_retry_permitted":False,
            "cold_job":cold_job,"scientific_verdict":report["result"]["verdict"] if report else F.INCONCLUSIVE,
            "cold_report_sha256":E.digest(p.read_bytes()) if report else None,
            "stage2":"NOT_ISSUED/HOLD_NO_VERDICT","motor_or_adaptation_claim_allowed":False}
    R.write_once(directory/STATUS,R.canonical(status)+b"\n")
    print(json.dumps(status,sort_keys=True))


def main():
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("audit");a.add_argument("raw");a.add_argument("output")
    a=sub.add_parser("publish-status");a.add_argument("output");a.add_argument("cold_job");a.add_argument("receipt")
    a=p.parse_args()
    if a.cmd=="audit": audit(a.raw,a.output)
    else: publish_status(a.output,a.cold_job,a.receipt)


if __name__=="__main__":
    main()
