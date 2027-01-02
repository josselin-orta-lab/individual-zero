"""Read-only DEV #35 work/geometry reconciliation at unique recorded ticks.

Projection stores only categorical status/count fields, not personal bits,
predictions, bodies, or full traces. The extractor pins all raw originals;
the reducer independently checks the derived rows and historical work bill.
No attribution of cost to hypothetical arrivals or causal benefit.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import sys

PLAN = "076ce01b5ce91b2b3bcdf7496c1cc62e568dbfe9d4ea8a3d1dcd0d8f6a1ba988"
COLD = "074ded33f7a7320c6189475bd05a550edf7413803521237ea33745878c10545c"
INVENTORY = "21b949046588ad170c9ba39c9fb3706ba47541805850e781251787cc996d644a"
GEOMETRY = "be40e46984c67b4455e6279ec4dde87933f7bbefca49022d3129accadd7e1ebb"
WORK = "5e95074b6876fc156e6f01ccd04a1ac1d3eae050a1c928b41e5b0a61261b2254"
SOURCE = "fec802a3a0149212ea5b9caa49e6a22f6b3c3586"
STORAGE = ("NO_PROCESSING_BUDGET", "NO_VISIBLE_OBSERVATION", "STAMP_STORED")
PROCESS = ("absent", "NO_DUE_DEBT_APPRAISAL_PAID",
           "PROCESS_UNFUNDED_APPRAISAL_PAID", "DEBT_PROCESSED_MASKED")
REGISTER = ("absent", "NO_MEASURED_QUERY", "PERCEPTUAL_DEBT_STORED_MASKED")
FIELDS = ("cycles", "simulated_steps", "memory_items", "replays")
COMPONENTS = ("lookup", "due", "appraisal", "write")
ROLES = ("issue_tick", "perceptual_target", "arrival_target")
BLOCKS = ("primary", "technical-repeat")
ROOTS = ("compact3x2", "compact4x2")
ALTERNATIVES = ("persistent-alternative", "intermittent-alternative")
PROFILES = ("stable-low", "balanced-lag2-neutral", "stable-high",
            "switch-low-high", "switch-high-low")


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def exact(raw, pin):
    need(type(raw) is bytes and sha(raw) == pin, "source pin")
    return json.loads(raw)


def roster():
    return {"/".join((b, r, a, p, f"r{i}"))
            for b, r, a, p, i in itertools.product(BLOCKS, ROOTS, ALTERNATIVES, PROFILES, range(4))}


def delta(receipt):
    a, b = receipt["work_before"], receipt["work_after"]
    need(set(a) == set(b) == set(FIELDS) and
         all(type(x) is int and x >= 0 for x in (*a.values(), *b.values())), "work shape")
    d = tuple(b[k] - a[k] for k in FIELDS)
    need(all(x >= 0 for x in d), "negative work")
    return d


def roles_for(geometry):
    masks = Counter()
    by_issue = {}
    by_due = defaultdict(list)
    for row in geometry["rows"]:
        pair = row["pair"]
        i, n, a = (row[k] for k in ROLES)
        need(pair in roster() and all(type(t) is int for t in (i, n, a))
             and 1 <= i < n == a - 1 and i <= 48 and row["registered"] is True,
             "registered chronology")
        key = pair, i
        need(key not in by_issue, "duplicate issue")
        by_issue[key] = row
        by_due[(pair, n)].append(row)
        for mask, t in zip((1, 2, 4), (i, n, a)):
            masks[(pair, t)] |= mask
    need(len(by_issue) == 730, "issue roster")
    return masks, by_issue, by_due


def tick_projection(tick, pair, by_issue, by_due):
    t = tick["t"]
    d = tick["info"]["dev_personal_perceptual_feedback"]
    need(d["scope"] == "INTERNAL_DEV_PERSONAL_PERCEPTUAL_FEEDBACK_DECISION"
         and d["mode"] == "masked" and d["feedback"]["content_applied"] is False,
         "masked recorded feedback")
    storage = STORAGE.index(d["storage"]["status"])
    p, r = d["feedback"]["process"], d["feedback"]["register"]
    pc = PROCESS.index(p["status"] if p else "absent")
    rc = REGISTER.index(r["status"] if r else "absent")
    count = p.get("count", 0) if p else 0
    due = by_due.get((pair, t), [])
    issue = by_issue.get((pair, t))
    settled = len(p["settled"]) if pc == 3 else 0
    missing = p["missing"] if pc == 3 else 0
    if pc == 0:
        need(p is None and storage == 0, "missing process budget")
    else:
        need(p["tick"] == t and storage != 0, "funded process chronology")
        if pc == 1:
            need(count == 0 and not due and delta(p) == (0, 0, 1, 0), "lookup-only receipt")
        else:
            need(type(count) is int and 1 <= count <= 8 and count == len(due)
                 and p["deadline"] == t, "due bucket identity")
            if pc == 2:
                need(delta(p) == (0, 0, 1, 0), "unfunded processing cost")
            else:
                need(delta(p) == (1 + 3 * count, 0, 1 + 18 * count, 0)
                     and p["expired"] == 0 and settled + missing == count
                     and {f[0] for f in p["settled"]} == {z["issue_tick"] for z in due if z["settled"]}
                     and all(f[1] == t for f in p["settled"])
                     and (settled == count if storage == 2 else missing == count), "paid due receipt")
    if issue is None:
        need(rc != 2 and (r is None or delta(r) == (0, 0, 0, 0)), "no false issue debit")
    else:
        need(rc == 2 and r["tick"] == t and r["debt"][:2] == [t, issue["perceptual_target"]]
             and r["arrival_target"] == issue["arrival_target"]
             and r["perceptual_target"] == issue["perceptual_target"]
             and delta(r) == (4, 0, 17, 0), "registered debt exact debit")
    return [storage, pc, count, rc, settled, missing]


def extract(root):
    root = Path(root)
    need(root.is_absolute() and root.resolve() == root, "root")
    plan = exact((root / "PLAN.json").read_bytes(), PLAN)
    cold = exact((root / "COLD_REPORT.json").read_bytes(), COLD)
    inv = exact((root / "CUSTODY_INVENTORY.json").read_bytes(), INVENTORY)
    geo = exact((root / "GEOMETRY.json").read_bytes(), GEOMETRY)
    need(plan["source_lock"]["source_commit"] == SOURCE and cold["complete_pairs"] == 160
         and cold["sealed"] == 320 and cold["scientific_verdict"] == "NOT_ISSUED", "historical scope")
    _, by_issue, by_due = roles_for(geo)
    files = {f["path"]: f for f in inv["files"]}
    receipts = {r["unit"]: r for r in cold["receipts"]}
    pairs = {p["pair"]: p for p in cold["pairs"]}
    out = {}
    for i, u in enumerate(plan["units"]):
        if u["arm"] != "perceptual-feedback-truth":
            continue
        rel = f"unit-{i:02}/ORIGINAL.json.gz"
        p = root / rel
        need(p.is_file() and not p.is_symlink() and p.resolve() == p, "original path")
        b = p.read_bytes()
        f, q = files[rel], receipts[u["unit"]]
        need(len(b) == f["bytes"] == q["gzip_bytes"] and sha(b) == f["sha256"] == q["gzip_sha256"]
             and hashlib.sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest() == f["git_blob_sha1"],
             "gzip identity")
        raw = gzip.decompress(b)
        need(len(raw) == q["raw_bytes"] and sha(raw) == q["raw_sha256"], "raw identity")
        x = json.loads(raw)
        pair = u["pair"]
        need(pair not in out and pair in roster() and x["manifest_id"] == q["manifest_id"]
             and x["manifest"]["world"] == u["world"]
             and x["manifest"]["experimental_policy"]["name"] == u["policy"]
             and pairs[pair]["status"] == "DEV_MATCHED_PERCEPTUAL_FEEDBACK_OBSERVER_PARITY_WITNESSED"
             and len(x["trace"]) == q["steps"] == pairs[pair]["steps"] == 48, "exact trace identity")
        need([t["t"] for t in x["trace"]] == list(range(1, 49)), "tick roster")
        out[pair] = [tick_projection(t, pair, by_issue, by_due) for t in x["trace"]]
    need(set(out) == roster(), "all 160 assigned pairs")
    return {"scope": "FROZEN_DEV_35_TICK_STATUS_PROJECTION_NO_LABEL_VALUES",
            "input_pins": {"plan": PLAN, "cold": COLD, "inventory": INVENTORY, "geometry": GEOMETRY},
            "source_commit": SOURCE, "pairs": out}


def bucket():
    return {"ticks": 0, "stamps_stored": 0, "lookups_paid": 0, "due_debts_paid": 0,
            "settled": 0, "missing": 0, "registered": 0,
            "work": {k: {"cycles": 0, "memory_items": 0} for k in COMPONENTS}}


def charge(w):
    return {"energy": str(F(w["cycles"], 50) + F(w["memory_items"], 5000)),
            "vigilance": str(F(w["cycles"], 20))}


def reduce(proj, geometry, work):
    need(proj["scope"] == "FROZEN_DEV_35_TICK_STATUS_PROJECTION_NO_LABEL_VALUES"
         and proj["input_pins"] == {"plan": PLAN, "cold": COLD, "inventory": INVENTORY, "geometry": GEOMETRY}
         and proj["source_commit"] == SOURCE and set(proj["pairs"]) == roster(), "projection scope and roster")
    masks, issues, due = roles_for(geometry)
    out = [bucket() for _ in range(8)]
    all_work = bucket()
    observed = {}
    for pair, ticks in proj["pairs"].items():
        need(len(ticks) == 48, "exact observed horizon")
        for t, item in enumerate(ticks, 1):
            need(type(item) is list and len(item) == 6 and all(type(x) is int for x in item), "tick shape")
            st, pc, count, rc, settled, missing = item
            need(0 <= st <= 2 and 0 <= pc <= 3 and 0 <= rc <= 2
                 and 0 <= count <= 8 and 0 <= settled <= count and 0 <= missing <= count, "status bounds")
            key = pair, t
            q = due.get(key, [])
            need((rc == 2) == (key in issues), "issue conservation")
            need((pc == 0) == (st == 0) and
                 (count == len(q) if pc >= 2 else count == 0) and
                 (not q if pc == 1 else True), "due status conservation")
            if pc >= 2:
                need(count > 0, "nonempty paid/unfunded bucket")
            need((settled + missing == count and settled == sum(z["settled"] for z in q)
                  and (settled == count if st == 2 else missing == count)) if pc == 3
                 else settled == missing == 0, "terminal disposition conservation")
            observed[key] = STORAGE[st]
            for o in (out[masks[key]], all_work):
                o["ticks"] += 1
                o["stamps_stored"] += st == 2
                o["lookups_paid"] += pc != 0
                o["due_debts_paid"] += count if pc == 3 else 0
                o["settled"] += settled
                o["missing"] += missing
                o["registered"] += rc == 2
                def add(k, c, m):
                    o["work"][k]["cycles"] += c
                    o["work"][k]["memory_items"] += m
                if pc:
                    add("lookup", 0, 1)
                if pc == 3:
                    add("due", 1 + 3 * count, 18 * count)
                if rc == 2:
                    add("appraisal", 2, 10)
                    add("write", 2, 7)
    for r in geometry["rows"]:
        for name, witness in (("perceptual_target", "nominal_target"), ("arrival_target", "arrival_observation_only")):
            key = r["pair"], r[name]
            need(observed.get(key, "BEYOND_NATIVE_TERMINAL") == r[witness]["storage"], "same occurrence storage")
    beyond = {k: v for k, v in masks.items() if v and k not in observed}
    need(len(beyond) == 2 and all(k[1] > 48 for k in beyond), "outside observed horizon")
    ref = work["one_arm_per_pair"]
    need(all_work["ticks"] == ref["ticks"] and all_work["registered"] == ref["registered"]
         and all_work["settled"] == ref["settled"] and all_work["missing"] == ref["missing_at_due"], "historical count margins")
    for k in COMPONENTS:
        w = all_work["work"][k]
        need(w == {f: ref["component_costs"][k][f] for f in w}
             and charge(w) == {f: ref["component_costs"][k][f] for f in ("energy", "vigilance")}, "historical charge margins")
    def finish(o):
        o["component_costs"] = {k: {**v, **charge(v)} for k, v in o.pop("work").items()}
        o["feedback_energy"] = str(sum((F(v["energy"]) for v in o["component_costs"].values()), F(0)))
        o["feedback_vigilance"] = str(sum((F(v["vigilance"]) for v in o["component_costs"].values()), F(0)))
        return o
    cells = [{"roles": [k for bit, k in zip((1, 2, 4), ROLES) if i & bit], **finish(o)} for i, o in enumerate(out)]
    return {"scope": "RECORDED_TICK_WORK_COINCIDENCE_NOT_DEBT_ATTRIBUTION_OR_CAUSAL_GAIN",
            "scientific_verdict": "NOT_ISSUED", "activation": "NOT_AUTHORIZED",
            "original_pins": proj["input_pins"], "work_pin": WORK, "all": finish(all_work),
            "role_cells": cells, "planned_ticks_beyond_observed_horizon": len(beyond),
            "outside_horizon_cost": "UNOBSERVED_NOT_ZERO", "new_candidate_cost_estimated": False}


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


if __name__ == "__main__":
    root, work_path, projection_path, output_path = sys.argv[1:]
    p = extract(root)
    g = exact((Path(root) / "GEOMETRY.json").read_bytes(), GEOMETRY)
    w = exact(Path(work_path).read_bytes(), WORK)
    r = reduce(p, g, w)
    for path, obj in ((projection_path, p), (output_path, r)):
        with Path(path).open("xb") as f:
            f.write(canonical(obj))
