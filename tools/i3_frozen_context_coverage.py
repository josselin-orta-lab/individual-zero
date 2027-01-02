"""Descriptive context distribution, not a new filter or candidate score.

Re-use the frozen #35 support projection and the exact later window.
Keep all 160 assigned pairs, including contexts with no supported label.
Do not select a root, alternative source, or future allocation by outcome.
"""
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import sys
from tools import i3_frozen_four_settlement_support as S

SOURCE_SHA="6f469d8749366c8f9fe93306a7e200fa38f5346248266b74af85c9550310fe34"
ROOTS=("compact3x2","compact4x2")
ALTERNATIVES=("persistent-alternative","intermittent-alternative")
FIELDS=("assigned_pairs","external_support4","external_support4_pairs",
        "personal_support4","personal_support4_pairs")


def summarize(rows):
    s=S.summarize(rows)
    return {"assigned_pairs":len(rows),
            **{k:s["window_"+k] for k in FIELDS[1:]}}


def review(raw):
    S.need(type(raw) is bytes and hashlib.sha256(raw).hexdigest()==SOURCE_SHA,"exact frozen projection")
    source=json.loads(raw)
    projection=source["projection"]
    S.need(S.review(projection)==source["report"],"frozen support report reproduced")
    groups={}
    identities=set()
    for p in projection:
        parts=p["pair"].split("/")
        S.need(len(parts)==5,"exact historical context identity")
        b,r,a,profile,rep=parts
        S.need((b,profile)==(p["block"],p["profile"]) and r in ROOTS and a in ALTERNATIVES
               and rep in ("r0","r1","r2","r3") and tuple(parts) not in identities,
               "exact assigned semantic context")
        identities.add(tuple(parts))
        groups.setdefault((b,profile,r,a),[]).append(p)
    cells=[]
    for b,profile,r,a in itertools.product(S.BLOCKS,S.PROFILES,ROOTS,ALTERNATIVES):
        rows=groups.get((b,profile,r,a),[])
        S.need(len(rows)==4,"fixed four historical pairs per context")
        cells.append({"block":b,"profile":profile,"root":r,"alternative":a,**summarize(rows)})
    all_=summarize(projection)
    for k in FIELDS:
        S.need(sum(c[k] for c in cells)==all_[k],"context denominator conservation")
    return {"scope":"POSTHOC_DESCRIPTIVE_CONTEXT_COVERAGE_FROZEN_DEV_35_ONLY",
            "source_sha256":SOURCE_SHA,"all":all_,"contexts":cells,
            "context_count":len(cells),"contexts_no_personal_support":sum(c["personal_support4_pairs"]==0 for c in cells),
            "contexts_no_external_support":sum(c["external_support4_pairs"]==0 for c in cells),
            "contexts_external_but_no_personal_support":sum(c["external_support4_pairs"]>0 and c["personal_support4_pairs"]==0 for c in cells),
            "root_margins":[{"root":r,**{k:sum(c[k] for c in cells if c["root"]==r) for k in FIELDS}}
                            for r in ROOTS],
            "alternative_margins":[{"alternative":a,**{k:sum(c[k] for c in cells if c["alternative"]==a) for k in FIELDS}}
                                   for a in ALTERNATIVES],
            "new_filter":False,"future_coverage_established":False,"causal_effect_established":False,
            "scientific_verdict":"NOT_ISSUED","activation":"NOT_AUTHORIZED"}


if __name__=="__main__":
    print(json.dumps(review(Path(sys.argv[1]).read_bytes()),sort_keys=True,indent=2))
