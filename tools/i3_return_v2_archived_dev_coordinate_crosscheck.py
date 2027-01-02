"""Read-only Return V2 comparison against the archived 34+5 DEV plan roster.

This intentionally cannot produce a launcher exclusion-delta receipt. The
older 16-identity operational package remains frozen; this narrow comparison
does not review old fixture collisions, all branches, or current authority.
"""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
STUDY = "docs/research/studies/i3-return-v2-dev-ledger-coordinate-crosscheck-20270102"
MANIFEST = "docs/research/studies/i3-return-geometry-dev-v2/OPERATIONAL_MANIFEST_V1.json"
LEDGER = "docs/research/studies/i3-internal-thirty-four-cohort-five-stops-ledger-20270101/COHORT_LEDGER.json"
MANIFEST_PIN = "5d0ba3605ed6c3e801cbcf3dadfcac181793eaf465fa46ed2b5f93cc02b02085"
LEDGER_PIN = "63473f078ca216ac023e66269f65e63938535133520189b50f9dc6a16397e1c1"
ROSTER_PIN = "21131e1d9f9aff680e19d1ed3ca5bc952e455980aed86aeb735ae438b71a4bc3"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(v):
    return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()+b"\n"


def strict(raw, pin):
    need(type(raw) is bytes and digest(raw)==pin,"source pin")
    def unique(rows):
        v={}
        for k,x in rows:
            need(k not in v,"duplicate JSON key")
            v[k]=x
        return v
    j=json.loads(raw,object_pairs_hook=unique)
    need(canonical(j)==raw,"exact canonical source")
    return j


def coordinates(raw, record):
    plan=strict(raw,record["plan_sha256"])
    need(type(plan["units"]) is list and type(record["coordinate_fields"]) is list,
         "plan roster")
    values=[u[k] for u in plan["units"] for k in record["coordinate_fields"]]
    need(all(type(v) is int and v>0 for v in values),"exact numeric coordinate")
    coords=set(values)
    need(len(coords)==record["distinct_numeric_coordinates"],"distinct plan count")
    return coords


def compare(candidates, seen):
    need(type(candidates) is list and all(type(x) is int and x>0 for x in candidates)
         and len(candidates)==len(set(candidates)),"unique exact candidate coordinates")
    need(type(seen) is set and all(type(x) is int and x>0 for x in seen),"history coordinate set")
    return sorted(set(candidates)&seen)


def review(manifest_raw,ledger_raw,roster_raw,read_plan):
    m=strict(manifest_raw,MANIFEST_PIN)
    l=strict(ledger_raw,LEDGER_PIN)
    roster=strict(roster_raw,ROSTER_PIN)
    need(len(roster)==39 and len({r["study"] for r in roster})==39,"exact archive roster")
    seen=set()
    count=0
    byte_count=0
    for i,r in enumerate(roster):
        raw=read_plan(i)
        coords=coordinates(raw,r)
        need(not seen&coords,"history allocation overlap")
        seen.update(coords)
        byte_count+=len(raw)
        if i==33:
            count=len(seen)
    need(count==l["totals"]["numeric_study_coordinates"]==6544 and
         len(seen)-count==l["stopped_coordinates"]==3840 and
         len(seen)==l["known_consumed_coordinates"]==10384 and
         digest(canonical(sorted(seen)))==l["known_coordinate_set_sha256"],
         "archived union does not match ledger")
    units=m["allocation"]["units"]
    need(len(units)==16 and len({u[0] for u in units})==16 and
         all(type(u) is list and len(u)==3 for u in units),"frozen candidate roster")
    candidate=[v for u in units for v in u[1:]]
    hits=compare(candidate,seen)
    return {"scope":"ARCHIVED_DEV_PLAN_COORDINATE_COMPARISON_ONLY_NOT_EXCLUSION_DELTA_OR_ADMISSION",
            "manifest_sha256":MANIFEST_PIN,"ledger_sha256":LEDGER_PIN,"roster_sha256":ROSTER_PIN,
            "verified_plans":len(roster),"verified_plan_bytes":byte_count,
            "completed_coordinates":count,"stopped_coordinates":len(seen)-count,
            "known_coordinate_set_sha256":l["known_coordinate_set_sha256"],
            "known_coordinates":len(seen),"frozen_candidate_units":len(units),
            "frozen_candidate_coordinates":len(candidate),"numeric_intersection":hits,
            "archive_coordinate_bit_length_range":[min(v.bit_length() for v in seen),max(v.bit_length() for v in seen)],
            "candidate_coordinate_bit_length_range":[min(v.bit_length() for v in candidate),max(v.bit_length() for v in candidate)],
            "current_global_history_reviewed":False,"package_restored":False,
            "scientific_verdict":"NOT_ISSUED","activation":"NOT_AUTHORIZED"}


if __name__=="__main__":
    plans=Path(sys.argv[1])
    print(json.dumps(review((ROOT/MANIFEST).read_bytes(),(ROOT/LEDGER).read_bytes(),
                            (ROOT/STUDY/"PLAN_ROSTER.json").read_bytes(),
                            lambda i:(plans/f"{i}.json").read_bytes()),sort_keys=True,separators=(",",":")))
