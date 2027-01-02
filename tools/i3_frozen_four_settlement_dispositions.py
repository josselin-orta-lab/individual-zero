"""Recorded disposition breakdown for old DEV #35, not causal attribution.

Read only the frozen cold receipt and #1716 occurrence projection. A visible
external label is not a paid personal capture. No probabilities or label
values are used for these counts; do not score, impute or reprice.
"""
import hashlib
import json
from collections import Counter
from pathlib import Path
import sys
from tools import i3_frozen_four_settlement_support as S
from tools.i3_frozen_four_settlement_age import SOURCE_PATH, SOURCE_PIN

STATUS_PIN = "626dcd14037e4eb5e65d3c1dbe2fdb2d94f0305dd5d5c69ee28845813f769c89"
CLASSES = {
    (S.SETTLED, "DEBT_PROCESSED_MASKED", "STAMP_STORED", True): "personal_settled",
    (S.MISSING, "DEBT_PROCESSED_MASKED", "NO_VISIBLE_OBSERVATION", True): "due_no_visible_observation",
    (S.PENDING, "PROCESS_UNFUNDED_APPRAISAL_PAID", "STAMP_STORED", True): "pending_process_unfunded_stamp_stored",
    (S.PENDING, "NOT_RUN", "NO_PROCESSING_BUDGET", True): "pending_no_processing_budget",
    (S.PENDING, "BEYOND_NATIVE_TERMINAL", "BEYOND_NATIVE_TERMINAL", False): "pending_beyond_terminal",
}
LEVELS = ("registered", "selected", "window", "supported_window")


def load_support(raw):
    S.need(type(raw) is bytes and hashlib.sha256(raw).hexdigest() == SOURCE_PIN,
           "exact support projection")
    f = json.loads(raw)
    S.need(S.review(f["projection"]) == f["report"], "support projection parity")
    return f


def extract(cold, support):
    f = load_support(support)
    S.need(S.extract(cold) == f["projection"], "exact cold/support occurrence parity")
    return [{"pair": p["pair"], "rows": [[r["issue_tick"], r["target_capture"],
             r["target_process_status"], r["target_storage_status"]]
             for r in p["personal_feedback_diagnostic"]["rows"]]}
            for p in json.loads(cold)["pairs"]]


def summarize(pairs, status):
    counts = Counter()
    for p, q in zip(pairs, status):
        S.need(p["pair"] == q["pair"] and len(p["rows"]) == len(q["rows"]),
               "status pair roster")
        chosen = []
        seen = set()
        for row, receipt in zip(p["rows"], q["rows"]):
            i, t, s, d, dt, ext = row
            S.need(receipt[:2] == [i,t] and len(receipt) == 4, "status occurrence binding")
            key = (d, receipt[2], receipt[3], ext)
            S.need(key in CLASSES, "unexpected disposition combination")
            name = CLASSES[key]
            counts[name, "registered"] += 1
            if t not in seen:
                seen.add(t)
                chosen.append((row, name))
        for (i,t,s,d,dt,ext), name in chosen:
            counts[name, "selected"] += 1
            if 13 <= s < t <= 48 and S.phase(s) == S.phase(t):
                counts[name, "window"] += 1
                if len({r[1] for r,_ in chosen if r[3] == S.SETTLED and r[4] < i}) >= 4:
                    counts[name, "supported_window"] += 1
    return {name: {level: counts[name, level] for level in LEVELS}
            for name in CLASSES.values()}


def cross_check(c, expected):
    for level, field in zip(LEVELS, ("registered", "earliest_selected_all",
                                   "window_selected", "window_support4")):
        S.need(sum(x[level] for x in c.values()) == expected[field],
               "all disposition counts conserved")
    S.need(c["personal_settled"]["window"] == expected["window_personal_settled"]
           and c["personal_settled"]["supported_window"] == expected["window_personal_support4"],
           "personal margins conserved")
    S.need(sum(x["supported_window"] for k,x in c.items() if k != "pending_beyond_terminal")
           == expected["window_external_support4"], "external margin conserved")


def review(status, support):
    f = load_support(support)
    S.need(type(status) is list and len(status) == 160
           and hashlib.sha256(json.dumps(status,separators=(",",":")).encode()).hexdigest() == STATUS_PIN,
           "exact frozen status projection")
    pairs = f["projection"]
    all_counts = summarize(pairs, status)
    cross_check(all_counts, f["report"]["all"])
    cells = []
    for b in S.BLOCKS:
        for p in S.PROFILES:
            chosen = [(x,y) for x,y in zip(pairs,status) if (x["block"],x["profile"]) == (b,p)]
            c = summarize([x for x,y in chosen], [y for x,y in chosen])
            expected = next(x for x in f["report"]["cells"] if (x["block"],x["profile"]) == (b,p))
            cross_check(c, expected)
            cells.append({"block":b, "profile":p, "counts":c})
    return {"scope":"POSTHOC_RECORDED_DISPOSITIONS_FROZEN_DEV_35_NO_CAUSAL_OR_SCORE_CLAIM",
            "source_sha256":S.SOURCE_SHA256, "support_sha256":SOURCE_PIN,
            "status_projection_sha256":STATUS_PIN, "all":all_counts, "cells":cells,
            "scientific_verdict":"NOT_ISSUED", "activation":"NOT_AUTHORIZED"}


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    support = (root / SOURCE_PATH).read_bytes()
    status = extract(Path(sys.argv[1]).read_bytes(), support)
    print(json.dumps({"status":status,"report":review(status,support)},separators=(",",":")))
