"""F1O atomic scientific claim. Standard library only, fail closed; no engine."""
from __future__ import annotations

import argparse
import base64
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from tools import stage8f1o_prereg_static_guard as F

REPO = "josselin-orta-lab/individual-zero"
REF = "refs/heads/i3-stage8-f1o-heldout-consumed-once"
BRANCH = REF.removeprefix("refs/heads/")
MARKER = "docs/research/studies/stage8f1-paid-microdecision/F1O_T24_CONSUMED_BEFORE_EXPOSURE.json"
PREREG = "78aaca1a5307470e0149cb9c984b1bcc6ada0142"
RAW_TAG = "i3-stage8f1o-t24-raw-heldout-once"
COLD_TAG = "i3-stage8f1o-t24-cold-heldout-once"
ACK = "CONSUME_F1O_48_ROOTS_NO_SCIENTIFIC_RETRY"
DEV_WORKFLOW = ".github/workflows/i3-stage8f1o-dev-native-cold.yml"
SCIENCE_WORKFLOW = ".github/workflows/i3-stage8f1o-heldout-science-manual-once.yml"
DEV_BRANCHES = {"feat/i3-stage8-f1o-one-shot-science-20261130",
                "audit/i3-stage8-f1o-one-shot-second-dev-20261130",
                "feat/i3-f1o-admin-visibility-20261201",
                "audit/i3-f1o-admin-visibility-second-20261201"}
JOBS = {"static","native (A)","native (B)","cold (A)","cold (B)","verdict"}
ROOT_IDS = list(F.ROOT_IDS)
SEEDS = list(F.SEEDS)
ORDERS = [["masked","corrected"],["corrected","masked"]]

# Source-reviewed historical dynamic allocation bounds, not a grep-only claim.
# Inclusive bounds. F1I/J have 4 ecologies x 4, K rehearsal 4x4.
HISTORICAL = (
    ("tools/stage8f1_matched_native_funding.py","29f253440dc328830ee98feb3f84448bdab17ad9",[(20261120,20261120)]),
    ("tools/stage8f1c_paid_postaction_learning.py","c3d00fe078cac0ad9487ac39c2c8c7e081f32313",[]),
    ("tools/stage8f1d_next_decision_retention.py","19f10a02b73759b52856e177ac3731f5826281c6",[]),
    ("tools/stage8f1e_equal_cost_content_readout.py","c4e32f6feb65991fe29c87f5d8ec533696a055ae",[]),
    ("tools/stage8f1f_ecological_mean_readout.py","f068770053358f41e854ca154bc59ef1822d038f",[]),
    ("tools/stage8f1f_native_ecological_contexts.py","517c90e095f76a48e6f399c36ffa8bbc71bc5b77",[]),
    ("tools/stage8f1g_separate_td_buffer_readouts.py","5631bcf055377688262bdcc7c6d00c318c4fbdc7",[]),
    ("tools/stage8f1h_prospective_native_body_value.py","02c5ece502729e3fa341f17cfa9cdc03e8c50bf4",[]),
    ("tools/stage8f1i_independent_lived_resources.py","a7fce09707233830d017d4a4c8a57af2699ded17",[(202611210101,202611210116)]),
    ("tools/stage8f1j_native_equal_cost_prospective.py","5baee68750b9ebf7e9121a479e30c2115934b25a",[(202611219001,202611219016)]),
    ("tools/stage8f1k_policy_cost_value_prospective.py","4c5f0dc07c908c402cdf1409d0a16c086037138f",[(202611219101,202611219116),(202611219201,202611219202),(202611219301,202611219316)]),
    ("tools/stage8f1l_paid_content_body_value_dev.py","27844d31de5da3dd7ccc22f4c80c27be76f1a0e0",[(202611229501,202611229532),(202611229601,202611229608)]),
    ("tools/stage8f1m_dev_residual_mediation.py","5e1da0b922b55bd8c9f917141e8a83dfd80e3283",[(202611239601,202611239608),(202611239611,202611239618),(202611239701,202611239732)]),
    ("tools/stage8f1n_dev_native_transport.py","8a1f94ebce505449cb6014c4fc5900e71c04678f",[(202611269101,202611269108),(202611269121,202611269128),(202611259801,202611259848)]),
    ("src/i3/lab/stage2_survival_b1_sampling.py","62fe10662173352c29afca1d466924a1240c1d56",[(3<<60,(4<<60)-1)]),
    ("src/i3/lab/stage6_light_native_g0_transport.py","7a63dd66b5993daf4bb603371bce9ac9ceb3a48f",[(3<<60,(4<<60)-1)]),
    ("src/i3/lab/stage8e2_native_preflight.py","08aebb31167ae4cc11cf2991ddafd0193931b998",[(3<<60,(4<<60)-1)]),
)
SOURCE_PATHS = (
    "tools/stage8f1o_prereg_static_guard.py","tools/stage8f1o_dev_native.py",
    "tools/stage8f1o_dev_cold.py","tools/stage8f1o_one_shot_reservation.py",
    "tools/stage8f1o_scientific_native.py","tools/stage8f1o_one_shot_evidence.py",
    "tools/stage8f1o_independent_scientific_cold.py",
    "tools/stage8f1c_independent_postaction_audit.py",
    "tools/stage8f1j_independent_fixed_round_cold_audit.py",
    "tools/stage8f1k_independent_policy_value_cold_audit.py",
    "tests/test_stage8f1o_dev.py","tests/test_stage8f1o_one_shot.py",
    DEV_WORKFLOW,SCIENCE_WORKFLOW,
)

class ReservationError(RuntimeError):
    pass


def require(ok, message):
    if not ok:
        raise ReservationError("F1O ONE SHOT: "+message)


def canonical(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=False,
                      allow_nan=False).encode("utf-8")


def git(*args):
    return subprocess.check_output(["git",*args],cwd=F.ROOT,text=True).strip()


def hexsha(value):
    return isinstance(value,str) and re.fullmatch(r"[a-f0-9]{40}",value) is not None


def source_blobs():
    grid,n = F.check_files()
    fresh=set(SEEDS)|{x["seed"] for rows in grid["dev_allocations"].values() for x in rows}
    for path,blob,bounds in HISTORICAL:
        F.exact(F.ROOT/path,blob)
        require(not any(lo<=seed<=hi for lo,hi in bounds for seed in fresh),
                "historical dynamic seed collision "+path)
    paths=set(SOURCE_PATHS)|set(grid["pins"])|set(grid["prior_grids"])|{p for p,_,_ in HISTORICAL}
    paths|={str(F.GRID.relative_to(F.ROOT)),str(F.PROTOCOL.relative_to(F.ROOT))}
    pins={p:F.blob((F.ROOT/p).read_bytes()) for p in sorted(paths)}
    require(not git("status","--porcelain","--untracked-files=no"),"tracked source changed")
    return pins


def api(method,path,payload=None,*,admin=False):
    token=os.environ.get("F1L_PROTECTION_AUDIT_TOKEN" if admin else "GITHUB_TOKEN")
    require(bool(token) and (not admin or method=="GET"),"missing read authority or admin write")
    req=Request("https://api.github.com/repos/"+REPO+path,method=method,
        data=canonical(payload) if payload is not None else None,
        headers={"Authorization":"Bearer "+token,"Accept":"application/vnd.github+json",
                 "X-GitHub-Api-Version":"2026-03-10" if admin else "2022-11-28",
                 "Content-Type":"application/json","User-Agent":"i3-f1o-one-shot"})
    try:
        with urlopen(req,timeout=40) as response:
            return json.loads(response.read())
    except HTTPError as exc:
        raise ReservationError(f"GitHub {method} {path} HTTP {exc.code}") from exc
    except (URLError,TimeoutError) as exc:
        raise ReservationError("GitHub ambiguous/unreachable: NO native retry") from exc


def absent(path):
    try:
        api("GET",path)
    except ReservationError as exc:
        require(str(exc).endswith("HTTP 404"),"absence not established: "+path)
    else:
        raise ReservationError("already exists, NO RETRY: "+path)


def protection():
    rules=api("GET","/rulesets?per_page=100")
    require(type(rules) is list and len(rules)<100,"incomplete ruleset enumeration")
    matches=[]
    for summary in rules:
        if summary.get("target")!="branch" or summary.get("enforcement")!="active":
            continue
        # GitHub omits bypass_actors for the default Actions token.
        # Read details through the same GET-only audit credential used for immutability.
        d=api("GET","/rulesets/"+str(summary["id"]),admin=True)
        names=d.get("conditions",{}).get("ref_name",{})
        kinds={x.get("type") for x in d.get("rules",[])}
        if (d.get("source_type")=="Repository" and d.get("target")=="branch"
            and d.get("enforcement")=="active" and names.get("include")==[REF]
            and names.get("exclude")==[] and d.get("bypass_actors")==[]
            and {"update","deletion","non_fast_forward"}<=kinds and "creation" not in kinds):
            matches.append({"id":d["id"],"exact_ref":REF,"bypass_actors":[],
                            "rules":["deletion","non_fast_forward","update"]})
    require(len(matches)==1,"one active exact-ref no-bypass F1O ruleset required")
    require(api("GET","/immutable-releases",admin=True).get("enabled") is True,
            "immutable Releases policy not proven")
    return matches[0]


def context():
    e=os.environ
    head=e.get("GITHUB_SHA","")
    ids=e.get("F1O_REHEARSAL_RUN_IDS","").split(",")
    require(e.get("GITHUB_REPOSITORY")==REPO and e.get("GITHUB_REF")=="refs/heads/main"
            and e.get("GITHUB_EVENT_NAME")=="workflow_dispatch" and e.get("GITHUB_RUN_ATTEMPT")=="1"
            and e.get("GITHUB_WORKFLOW_REF")==REPO+"/"+SCIENCE_WORKFLOW+"@refs/heads/main"
            and e.get("GITHUB_RUN_ID","").isdigit() and hexsha(head)
            and head==git("rev-parse","HEAD")
            and e.get("F1O_APPROVED_SOURCE_SHA")==head and e.get("F1O_CONSUME_ACK")==ACK
            and len(ids)==2 and len(set(ids))==2 and all(x.isdigit() for x in ids)
            and e["GITHUB_RUN_ID"] not in ids, "manual exact-main first-only ACK and two run IDs required")
    return {"repository":REPO,"head_sha":head,"run_id":e["GITHUB_RUN_ID"],
            "run_attempt":1,"rehearsal_ids":ids}


def rehearsal(tree,rid):
    run=api("GET","/actions/runs/"+rid)
    head=run.get("head_sha")
    require(str(run.get("id"))==rid and run.get("status")=="completed"
            and run.get("conclusion")=="success" and run.get("run_attempt")==1
            and run.get("event")=="pull_request" and run.get("path")==DEV_WORKFLOW
            and run.get("head_branch") in DEV_BRANCHES
            and run.get("repository",{}).get("full_name")==REPO
            and run.get("head_repository",{}).get("full_name")==REPO and hexsha(head),
            "rehearsal not an authentic first successful approved DEV run")
    jobs=api("GET","/actions/runs/"+rid+"/jobs?per_page=100")
    rows=jobs.get("jobs",[])
    require(jobs.get("total_count")==len(rows)==len(JOBS)
            and {j.get("name") for j in rows}==JOBS
            and all(j.get("status")=="completed" and j.get("conclusion")=="success" for j in rows),
            "all six distinct same-tree DEV jobs must succeed")
    require(api("GET","/git/commits/"+head)["tree"]["sha"]==tree,"different rehearsal tree")
    return head


def preflight(ctx):
    pins=source_blobs()
    rule=protection()
    require(api("GET","/git/ref/heads/main")["object"]["sha"]==ctx["head_sha"],"main advanced")
    absent("/git/ref/heads/"+BRANCH)
    for tag in (RAW_TAG,COLD_TAG):
        absent("/git/ref/tags/"+tag)
        absent("/releases/tags/"+tag)
    tree=git("rev-parse","HEAD^{tree}")
    require(api("GET","/git/commits/"+ctx["head_sha"])["tree"]["sha"]==tree,"remote source tree differs")
    heads=[rehearsal(tree,rid) for rid in ctx["rehearsal_ids"]]
    return {"source_blobs":pins,"ruleset":rule,"immutable_releases":True,
            "tree":tree,"rehearsal_heads":heads}


def write_once(path,data):
    with Path(path).open("xb") as fp:
        fp.write(data)
        fp.flush()
        os.fsync(fp.fileno())


def reserve(path):
    ctx=context()
    path=Path(path)
    require(not path.exists(),"local receipt already exists")
    proof=preflight(ctx)
    claim={"schema":"i3-f1o-atomic-claim/v1","state":"CONSUMED_BEFORE_ANY_O_BIRTH",
           "ref":REF,"prereg":PREREG,"grid_blob":F.GRID_BLOB,"protocol_blob":F.PROTOCOL_BLOB,
           "root_ids":ROOT_IDS,"seeds":SEEDS,"orders":ORDERS,"horizon":24,"expected_gzip":96,
           "no_retry":True,"calibration_only":True,"stage2":"NOT_ISSUED/HOLD_NO_VERDICT",
           "claimed_utc":datetime.now(timezone.utc).isoformat(),**ctx,**proof}
    raw=canonical(claim)+b"\n"
    blob=api("POST","/git/blobs",{"content":raw.decode(),"encoding":"utf-8"})["sha"]
    require(blob==F.blob(raw),"remote marker blob differs")
    tree=api("POST","/git/trees",{"base_tree":proof["tree"],"tree":[
        {"path":MARKER,"mode":"100644","type":"blob","sha":blob}]})["sha"]
    commit=api("POST","/git/commits",{"message":"science(i3): consume F1O once before O birth",
        "tree":tree,"parents":[ctx["head_sha"]]})["sha"]
    require(hexsha(commit),"invalid reservation commit")
    receipt={"schema":"i3-f1o-atomic-receipt/v1","reservation_commit":commit,
             "marker_blob":blob,"marker_sha256":sha256(raw).hexdigest(),"claim":claim}
    # Persist candidate before the sole ref POST. Ambiguous POST cannot authorize birth.
    write_once(path.with_suffix(".PENDING.json"),canonical(receipt)+b"\n")
    created=api("POST","/git/refs",{"ref":REF,"sha":commit})
    require(created.get("ref")==REF and created.get("object",{}).get("sha")==commit,
            "ambiguous create-only ref response, NO RETRY")
    write_once(path,canonical(receipt)+b"\n")
    return receipt


def verify(receipt,*,native=False):
    claim=receipt["claim"]
    raw=canonical(claim)+b"\n"
    require(receipt.get("schema")=="i3-f1o-atomic-receipt/v1"
            and hexsha(receipt.get("reservation_commit"))
            and receipt.get("marker_blob")==F.blob(raw)
            and receipt.get("marker_sha256")==sha256(raw).hexdigest()
            and claim.get("schema")=="i3-f1o-atomic-claim/v1"
            and claim.get("state")=="CONSUMED_BEFORE_ANY_O_BIRTH"
            and claim.get("ref")==REF and claim.get("prereg")==PREREG
            and claim.get("grid_blob")==F.GRID_BLOB and claim.get("protocol_blob")==F.PROTOCOL_BLOB
            and claim.get("root_ids")==ROOT_IDS and claim.get("seeds")==SEEDS
            and claim.get("orders")==ORDERS and claim.get("horizon")==24 and claim.get("expected_gzip")==96
            and claim.get("no_retry") is True and claim.get("calibration_only") is True
            and claim.get("stage2")=="NOT_ISSUED/HOLD_NO_VERDICT"
            and claim.get("repository")==REPO and claim.get("run_attempt")==1
            and claim.get("immutable_releases") is True and claim.get("source_blobs")==source_blobs()
            and claim.get("tree")==git("rev-parse","HEAD^{tree}")
            and claim.get("head_sha")==git("rev-parse","HEAD")
            and os.environ.get("GITHUB_REPOSITORY")==REPO
            and os.environ.get("GITHUB_RUN_ATTEMPT")=="1"
            and claim.get("run_id")==os.environ.get("GITHUB_RUN_ID"),
            "invalid receipt or source/run mismatch")
    ids=claim.get("rehearsal_ids",[])
    require(type(ids) is list and len(ids)==len(set(ids))==2
            and all(type(x) is str and x.isdigit() for x in ids)
            and len(claim.get("rehearsal_heads",[]))==2
            and all(hexsha(x) for x in claim["rehearsal_heads"]),"rehearsal receipt invalid")
    if native:
        require(all(claim.get(k)==v for k,v in context().items()),"native claim is not this approved run")
    require(protection()==claim["ruleset"],"protection drift")
    ref=api("GET","/git/ref/heads/"+BRANCH)
    require(ref.get("object",{}).get("sha")==receipt["reservation_commit"],"consumed ref missing/moved")
    marker=api("GET","/contents/"+quote(MARKER)+"?ref="+quote(receipt["reservation_commit"]))
    require(marker.get("sha")==receipt["marker_blob"] and marker.get("encoding")=="base64"
            and base64.b64decode(marker["content"])==raw,"remote marker differs")
    commit=api("GET","/git/commits/"+receipt["reservation_commit"])
    require([p["sha"] for p in commit.get("parents",[])]==[claim["head_sha"]],"claim not derived from source")
    return claim


def main():
    p=argparse.ArgumentParser()
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument("--readonly-pins",action="store_true")
    g.add_argument("--readonly-admin",action="store_true")
    g.add_argument("--reserve")
    g.add_argument("--verify")
    a=p.parse_args()
    if a.readonly_pins:
        print(json.dumps({"status":"F1O_READONLY_SOURCE_PASS_NO_EXPOSURE",
                          "source_files":len(source_blobs()),"historical_dynamic_sources":len(HISTORICAL)}))
    elif a.readonly_admin:
        source_blobs()
        rule=protection()
        absent("/git/ref/heads/"+BRANCH)
        for tag in (RAW_TAG,COLD_TAG):
            absent("/git/ref/tags/"+tag)
            absent("/releases/tags/"+tag)
        print(json.dumps({"status":"F1O_ADMIN_READONLY_PASS_NO_EXPOSURE","ruleset":rule}))
    elif a.reserve:
        print(json.dumps({"reservation_commit":reserve(a.reserve)["reservation_commit"],"births":0}))
    else:
        print(json.dumps({"verified":verify(json.loads(Path(a.verify).read_bytes()),native=True)["run_id"]}))


if __name__=="__main__":
    main()
