"""Pair-level support funnel from frozen DEV #35, no scores or engine changes.

An unreached fourth selected settlement is an observation limitation, not
a negative score, death or estimate of future competence.
"""
import hashlib
import json
from collections import Counter
from pathlib import Path
from tools import i3_frozen_four_settlement_support as S
from tools.i3_frozen_four_settlement_age import SOURCE_PATH, SOURCE_PIN

STAGES = ("no_registration", "fewer_than_four", "four_no_later_selected",
          "four_later_outside_window", "window_no_external_or_personal",
          "external_no_personal", "personal_no_external", "both_support")


def first(rows):
    return rows[0][0] if rows else None


def pair_funnel(pair):
    seen = set()
    selected = []
    for row in pair["rows"]:
        if row[1] not in seen:
            selected.append(row)
            seen.add(row[1])
    paid = sorted({r[4] for r in selected if r[3] == S.SETTLED})
    fourth = paid[3] if len(paid) >= 4 else None
    later = [r for r in selected if fourth is not None and r[0] > fourth]
    window = [r for r in later if 13 <= r[2] < r[1] <= 48
              and S.phase(r[2]) == S.phase(r[1])]
    external = [r for r in window if r[5]]
    personal = [r for r in window if r[3] == S.SETTLED]
    if not selected:
        stage = STAGES[0]
    elif fourth is None:
        stage = STAGES[1]
    elif not later:
        stage = STAGES[2]
    elif not window:
        stage = STAGES[3]
    elif not external and not personal:
        stage = STAGES[4]
    elif external and not personal:
        stage = STAGES[5]
    elif personal and not external:
        stage = STAGES[6]
    else:
        stage = STAGES[7]
    return {"pair": pair["pair"], "block": pair["block"], "profile": pair["profile"],
            "registered": len(pair["rows"]), "selected": len(selected),
            "settled": len(paid), "fourth_tick": fourth,
            "first_later_issue": first(later), "first_window_issue": first(window),
            "first_external_issue": first(external), "first_personal_issue": first(personal),
            "stage": stage}


def describe(rows):
    stages = Counter(r["stage"] for r in rows)
    ticks = Counter(r["fourth_tick"] for r in rows if r["fourth_tick"] is not None)
    return {"assigned_pairs": len(rows),
            "stages": {s: stages[s] for s in STAGES},
            "fourth_tick_histogram": dict(sorted(ticks.items())),
            "fourth_reached_pairs": sum(ticks.values()),
            "later_window_pairs": sum(r["first_window_issue"] is not None for r in rows),
            "external_support_pairs": sum(r["first_external_issue"] is not None for r in rows),
            "personal_support_pairs": sum(r["first_personal_issue"] is not None for r in rows)}


def review(data):
    S.need(type(data) is bytes and hashlib.sha256(data).hexdigest() == SOURCE_PIN,
           "exact projection pin")
    src = json.loads(data)
    original = S.review(src["projection"])
    S.need(original == src["report"], "frozen support report mismatch")
    rows = [pair_funnel(p) for p in src["projection"]]
    cells = []
    for b in S.BLOCKS:
        for p in S.PROFILES:
            d = describe([r for r in rows if (r["block"], r["profile"]) == (b, p)])
            expected = next(c for c in original["cells"] if (c["block"], c["profile"]) == (b, p))
            S.need(d["later_window_pairs"] == expected["window_support4_pairs"]
                   and d["external_support_pairs"] == expected["window_external_support4_pairs"]
                   and d["personal_support_pairs"] == expected["window_personal_support4_pairs"]
                   and sum(d["stages"].values()) == 16, "pair support margin mismatch")
            cells.append({"block": b, "profile": p, **d})
    return {"scope": "POSTHOC_PAIR_SUPPORT_FUNNEL_FROZEN_DEV_35_NOT_NEW_SCORE_NOT_SURVIVAL",
            "source_sha256": SOURCE_PIN, "all": describe(rows), "cells": cells,
            "pairs": rows, "scientific_verdict": "NOT_ISSUED", "activation": "NOT_AUTHORIZED"}


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    print(json.dumps(review((root / SOURCE_PATH).read_bytes()), indent=2, sort_keys=True))
