"""Pinned cross-report margins from frozen DEV #35, not occurrence linkage.

Normalized feedback expenditure is not a per-event bill, causal cost,
a proposed skill price or a counterfactual. Only two audited summaries enter.
"""
import hashlib
import json
from fractions import Fraction as F
from pathlib import Path

WORK_PIN = "5e95074b6876fc156e6f01ccd04a1ac1d3eae050a1c928b41e5b0a61261b2254"
GEO_PIN = "385189b7b0d7e58c76f0a0ce0169fe3e0087c25323d154ddb698469d61305d5a"
WORK_PATH = "docs/research/studies/i3-dev-retained-paid-frozen-work-reconciliation-20270101/WORK_DECOMPOSITION.json"
GEO_PATH = "docs/research/studies/i3-dev-retained-paid-frozen-geometry-reconciliation-20270101/GEOMETRY_PARTITION.json"
BLOCKS = ("primary", "technical-repeat")
PROFILES = ("stable-low", "balanced-lag2-neutral", "stable-high", "switch-low-high", "switch-high-low")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def read_pinned(data, pin):
    need(type(data) is bytes and hashlib.sha256(data).hexdigest() == pin, "source pin mismatch")
    return json.loads(data)


def index(cells):
    result = {}
    for c in cells:
        key = (c["block"], c["profile"])
        need(key not in result, "duplicate cell")
        result[key] = c
    need(set(result) == {(b, p) for b in BLOCKS for p in PROFILES}, "cell roster mismatch")
    return result


def summarize(rows):
    n = sum(r["registered"] for r in rows)
    a = sum(r["paid_at_planned_tick"] for r in rows)
    nominal = sum(r["nominal_paid"] for r in rows)
    settled = sum(r["settled"] for r in rows)
    e = sum((F(r["feedback_energy"]) for r in rows), F(0))
    v = sum((F(r["feedback_vigilance"]) for r in rows), F(0))
    need(n > 0 and a > 0 and a <= n and nominal <= n and settled <= n, "invalid aggregate counts")
    return {"registered": n, "paid_at_planned_tick": a, "nominal_paid": nominal, "settled": settled,
            "feedback_energy": str(e), "feedback_vigilance": str(v),
            "coverage_paid_at_planned_tick": str(F(a, n)),
            "feedback_energy_per_registered_count": str(e/n),
            "feedback_vigilance_per_registered_count": str(v/n),
            "aggregate_feedback_energy_divided_by_planned_tick_paid_count": str(e/a),
            "aggregate_feedback_vigilance_divided_by_planned_tick_paid_count": str(v/a)}


def review(work_bytes, geometry_bytes):
    w = read_pinned(work_bytes, WORK_PIN)
    g = read_pinned(geometry_bytes, GEO_PIN)
    wi, gi = index(w["cells"]), index(g["cells"])
    cells = []
    for b in BLOCKS:
        for p in PROFILES:
            s = wi[b,p]["summary"]
            d = gi[b,p]["all"]  # all queries, NOT the separately selected primary subset
            need(s["registered"] == d["forecasts"], "registered-count margin mismatch")
            need(d["arrival_tick_paid"] == d["paid_at_origin_at_planned_tick"] + d["paid_adjacent_at_planned_tick"],
                 "planned tick partition mismatch")
            r = {"registered": s["registered"], "paid_at_planned_tick": d["arrival_tick_paid"],
                 "nominal_paid": d["nominal_paid"], "settled": s["settled"],
                 "feedback_energy": s["feedback_energy"], "feedback_vigilance": s["feedback_vigilance"]}
            cells.append({"block": b, "profile": p, **summarize([r])})
    total = summarize(cells)
    need(total["registered"] == w["one_arm_per_pair"]["registered"] == g["all"]["forecasts"] and
         total["settled"] == w["one_arm_per_pair"]["settled"] and
         total["paid_at_planned_tick"] == g["all"]["arrival_tick_paid"] and
         total["nominal_paid"] == g["all"]["nominal_paid"] and
         total["feedback_energy"] == w["one_arm_per_pair"]["feedback_energy"] and
         total["feedback_vigilance"] == w["one_arm_per_pair"]["feedback_vigilance"], "global margin mismatch")
    return {"scope": "FROZEN_DEV_35_AGGREGATE_MARGINS_ONLY", "source_sha256": {"work":WORK_PIN,"geometry":GEO_PIN},
            "cells": cells, "block_margins": {b:summarize([c for c in cells if c["block"]==b]) for b in BLOCKS},
            "all":total, "occurrence_join_established":False, "future_price_established":False,
            "scientific_verdict":"NOT_ISSUED", "activation":"NOT_AUTHORIZED"}


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    print(json.dumps(review((root/WORK_PATH).read_bytes(), (root/GEO_PATH).read_bytes()), indent=2, sort_keys=True))
