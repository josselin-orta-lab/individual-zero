"""Post hoc age/phase distribution of four earlier paid settlements.

Structural phase is analyst-only metadata. It is not a proposed engine input
or a regime oracle; no label value, probability, loss or motor is examined.
"""
import hashlib
import json
from collections import Counter
from fractions import Fraction
from pathlib import Path
from tools import i3_frozen_four_settlement_support as S

SOURCE_PATH="docs/research/studies/i3-dev-frozen-four-settlement-support-20270102/SUPPORT_READBACK.json"
SOURCE_PIN="6f469d8749366c8f9fe93306a7e200fa38f5346248266b74af85c9550310fe34"


def select(pairs):
    out=[]
    for p in pairs:
        seen=set()
        earliest=[]
        for row in p["rows"]:
            if row[1] not in seen:
                seen.add(row[1])
                earliest.append(row)
        for i,t,s,disp,dt,ext in earliest:
            if not (13<=s<t<=48 and S.phase(s)==S.phase(t)):
                continue
            prior=sorted({x[4] for x in earliest if x[3]==S.SETTLED and x[4]<i})[-4:]
            if len(prior)<4:
                continue
            phase=S.phase(i)
            out.append({"pair":p["pair"],"block":p["block"],"profile":p["profile"],"issue":i,"target":t,
                        "phase":phase,"prior_settlement_ticks":prior,"same_phase_count":sum(S.phase(x)==phase for x in prior),
                        "oldest_age_ticks":i-prior[0],"newest_age_ticks":i-prior[-1],
                        "external_available":ext,"personal_settled":disp==S.SETTLED})
    return out


def describe(rows):
    n=len(rows)
    h=Counter(r["same_phase_count"] for r in rows)
    oldest=sorted(r["oldest_age_ticks"] for r in rows)
    newest=sorted(r["newest_age_ticks"] for r in rows)
    def age_stats(a):
        return {"range":[a[0],a[-1]],"median":str(Fraction(a[(n-1)//2]+a[n//2],2)),
                "histogram":dict(sorted(Counter(a).items()))} if n else {"range":None,"median":None,"histogram":{}}
    cross=[r for r in rows if r["same_phase_count"]<4]
    within=[r for r in rows if r["same_phase_count"]==4]
    return {"supported_occurrences":n,"supported_pairs":len({r["pair"] for r in rows}),
            "same_phase_settlement_count_histogram":[h[i] for i in range(5)],
            "cross_phase_occurrences":len(cross),"cross_phase_pairs":len({r["pair"] for r in cross}),
            "all_four_same_phase_occurrences":len(within),"all_four_same_phase_pairs":len({r["pair"] for r in within}),
            "oldest_settlement_age":age_stats(oldest),"newest_settlement_age":age_stats(newest),
            "issue_phase_counts":dict(sorted(Counter(r["phase"] for r in rows).items()))}


def separate(rows):
    return {"external":describe([r for r in rows if r["external_available"]]),
            "personal":describe([r for r in rows if r["personal_settled"]])}


def review(data):
    S.need(type(data) is bytes and hashlib.sha256(data).hexdigest()==SOURCE_PIN,"exact projection pin")
    src=json.loads(data)
    original=S.review(src["projection"])
    S.need(original==src["report"],"frozen support report mismatch")
    rows=select(src["projection"])
    cells=[]
    for b in S.BLOCKS:
        for p in S.PROFILES:
            d=separate([r for r in rows if (r["block"],r["profile"])==(b,p)])
            expected=next(c for c in original["cells"] if (c["block"],c["profile"])==(b,p))
            for fam in ("external","personal"):
                item=d[fam]
                S.need(item["supported_occurrences"]==expected[f"window_{fam}_support4"] and
                       item["supported_pairs"]==expected[f"window_{fam}_support4_pairs"] and
                       sum(item["same_phase_settlement_count_histogram"])==item["supported_occurrences"],"support margin mismatch")
            cells.append({"block":b,"profile":p,**d})
    return {"scope":"POSTHOC_ANALYST_PHASE_AGE_FROZEN_DEV_35_NO_NEW_SCORE_NO_ENGINE_ORACLE",
            "source_sha256":SOURCE_PIN,"all":separate(rows),"cells":cells,
            "switch_profiles":separate([r for r in rows if r["profile"].startswith("switch")]),
            "scientific_verdict":"NOT_ISSUED","activation":"NOT_AUTHORIZED"}


if __name__=="__main__":
    root=Path(__file__).resolve().parents[1]
    print(json.dumps(review((root/SOURCE_PATH).read_bytes()),indent=2,sort_keys=True))
