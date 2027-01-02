"""Descriptive cross-read of two distinct frozen DEV #35 label families.

No score, policy input or label substitution. Corroboration is conditional
on both observed labels and does not establish independent truth.
"""
from collections import Counter
import json
from pathlib import Path
import sys
from tools import i3_frozen_four_settlement_support as S

SCOPES = ("all_registered", "earliest", "window", "window4")
FIELDS = ("rows", "personal", "external", "both", "agree", "disagree",
          "external_only", "personal_only", "neither",
          "scheduled_actual_both", "scheduled_actual_disagree")


def counts(rows):
    c = Counter()
    for r in rows:
        p, a, s = (r[k] for k in ("personal", "actual", "scheduled"))
        S.need(all(x is None or type(x) is bool for x in (p,a,s)), "explicit label or unavailable")
        pb, ab, sb = (x is not None for x in (p,a,s))
        c.update({"rows":1, "personal":pb, "external":ab, "both":pb and ab,
                  "agree":pb and ab and p==a, "disagree":pb and ab and p!=a,
                  "external_only":not pb and ab, "personal_only":pb and not ab,
                  "neither":not pb and not ab,
                  "scheduled_actual_both":sb and ab,
                  "scheduled_actual_disagree":sb and ab and s!=a})
    S.need(c["rows"]==c["both"]+c["external_only"]+c["personal_only"]+c["neither"]
           and c["both"]==c["agree"]+c["disagree"], "label denominators")
    return {k:c[k] for k in FIELDS}


def project(source):
    projection = S.extract(source)
    S.review(projection)
    cold = json.loads(source)
    result = []
    differences = []
    for p, q in zip(cold["pairs"],projection,strict=True):
        S.need(p["pair"]==q["pair"],"exact pair")
        ext = {(e["t"],e["perceptual_target"]):e for e in p["external_diagnostic"]["rows"]}
        seen = set()
        prior = []
        for native,row in zip(p["personal_feedback_diagnostic"]["rows"],q["rows"],strict=True):
            i,t,s,disp,dt,available = row
            e = ext.get((i,t))
            personal = native["paid_bit"]
            actual = e["actual_future_bit"] if e else None
            scheduled = e["scheduled_future_bit"] if e else None
            S.need((type(personal) is bool)==(disp==S.SETTLED)
                   and (type(actual) is bool)==available
                   and (personal is None or type(personal) is bool)
                   and (actual is None or type(actual) is bool)
                   and (scheduled is None or type(scheduled) is bool), "native label dispositions")
            first = t not in seen
            support = sum(x<i for x in prior)>=4
            if first:
                seen.add(t)
                if disp==S.SETTLED:
                    prior.append(dt)
            window = first and 13<=s<t<=48 and S.phase(s)==S.phase(t)
            entry = {"pair":p["pair"],"block":q["block"],"profile":q["profile"],
                     "issue_tick":i,"target_tick":t,"source_tick":s,
                     "personal":personal,"actual":actual,"scheduled":scheduled,
                     "earliest":first,"window":window,"window4":window and support}
            result.append(entry)
            if type(personal) is bool and type(actual) is bool and personal!=actual:
                S.need(e is not None,"external witness present")
                differences.append({**entry,"personal_debt":native["debt"],
                    "external_private_settlement_head":e["private_settlement_head"],
                    "external_actual_truth_head":e["actual_future_truth_head"]})
    return result,differences


def summarize(rows):
    return {k:counts([r for r in rows if k=="all_registered" or r[k]]) for k in SCOPES}


def review(source):
    rows,differences = project(source)
    return {"scope":"POSTHOC_FROZEN_DEV_35_LABEL_AGREEMENT_NOT_SCORE_NOT_SUBSTITUTION",
            "source_commit":S.SOURCE_COMMIT,"source_sha256":S.SOURCE_SHA256,
            "source_path":S.SOURCE_PATH,"assigned_pairs":160,
            "all":summarize(rows),
            "cells":[{"block":b,"profile":p,"counts":summarize(
                    [r for r in rows if r["block"]==b and r["profile"]==p])}
                    for b in S.BLOCKS for p in S.PROFILES],
            "disagreements":differences,"external_independence":"NOT_ESTABLISHED",
            "label_substitution":False,"scientific_verdict":"NOT_ISSUED",
            "activation":"NOT_AUTHORIZED"}


if __name__=="__main__":
    print(json.dumps(review(Path(sys.argv[1]).read_bytes()),sort_keys=True,indent=2))
