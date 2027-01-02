"""Gate contributions to fixed equal-pair shadow losses, synthetic only.

Use the frozen reducer to validate a supplied roster. Contributions retain
the original full-label pair denominators, not per-gate conditional means.
Per-gate observed pair counts may overlap; only weight masses add to one.
No native receipt, fee, activation, policy change, or new filter.
"""
from collections import defaultdict, Counter
from fractions import Fraction as F
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev import reduce_shadow as R


def contribution(entries, label):
    R.need(type(label) is str and label in R.LABELS, "exact label family")
    R.need(type(entries) is list, "exact entry list")
    groups=defaultdict(list)
    seen=set()
    for pair,row in entries:
        R.need(type(pair) is str and bool(pair), "pair identity")
        p,q=R.check_row(row)
        key=(pair,row["token"])
        R.need(key not in seen, "duplicate selected occurrence")
        seen.add(key)
        y=row[label]
        if y is not None:
            groups[pair].append((row["pre_tick_witness"], (p-int(y))**2, (q-int(y))**2))
    n=len(groups)
    count=Counter()
    pairs=defaultdict(set)
    mass={g:F(0) for g in R.GATES}
    sn={g:F(0) for g in R.GATES}
    sc={g:F(0) for g in R.GATES}
    for pair,rows in groups.items():
        weight=F(1,n*len(rows))
        for gate,native,shadow in rows:
            count[gate]+=1
            pairs[gate].add(pair)
            mass[gate]+=weight
            sn[gate]+=weight*(shadow-native)
            sc[gate]+=weight*(shadow-F(1,4))
    fixed=R.label_reduce(entries,label)
    R.need(fixed["labels"]==sum(count.values()) and fixed["pairs"]==n and fixed["gates"]==dict((g,count[g]) for g in R.GATES),
           "frozen label conservation")
    if n:
        f=fixed["full_equal_pair_mse"]
        R.need(sum(mass.values())==1 and sum(sn.values())==F(f["shadow"])-F(f["native"]) and
               sum(sc.values())==F(f["shadow"])-F(f["constant"]), "frozen loss conservation")
    else:
        R.need(all(v is None for v in fixed["full_equal_pair_mse"].values()), "undefined full loss")
    fmt=lambda x:str(x) if n else None
    return {"label":label,"observed_pairs":n,"observed_labels":fixed["labels"],
            "unobserved_selected_occurrences":len(entries)-fixed["labels"],
            "full_equal_pair_shadow_minus_native":fmt(sum(sn.values())),
            "full_equal_pair_shadow_minus_constant":fmt(sum(sc.values())),
            "gates":{g:{"observed_labels":count[g],"observed_pairs":len(pairs[g]),
                        "full_weight_mass":fmt(mass[g]),
                        "shadow_minus_native_contribution":fmt(sn[g]),
                        "shadow_minus_constant_contribution":fmt(sc[g])} for g in R.GATES}}


def review(pairs,expected_per_cell=32):
    fixed=R.reduce(pairs,expected_per_cell=expected_per_cell)
    cells=defaultdict(list)
    for p in pairs:
        for r in p["selected"]:
            if R.primary(r):
                cells[p["block"],p["profile"]].append((p["pair"],r))
    out=[{"block":b,"profile":p,**contribution(cells[b,p],label)}
         for b in R.BLOCKS for p in R.PROFILES for label in R.LABELS]
    return {"scope":"SUPPLIED_SYNTHETIC_FIXED_FILTER_GATE_CONTRIBUTIONS_ONLY",
            "fixed_filter_status":fixed["status"],"fixed_covered_comparisons":fixed["covered_comparisons"],
            "fixed_passed_comparisons":fixed["passed_comparisons"],"cells":out,
            "scientific_verdict":"NOT_ISSUED","activation":"NOT_AUTHORIZED"}
