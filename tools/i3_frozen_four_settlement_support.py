"""Read-only four-settlement coverage on the frozen DEV #35 cold report.

No probabilities or actual label values are consumed by the count reducer.
This post hoc support check applies the later time-window/earliest-target
convention to old receipts; it is not the #35 comparator or a #37 execution.
"""
import hashlib
import json
from collections import Counter
from pathlib import Path
import sys

SOURCE_SHA256="074ded33f7a7320c6189475bd05a550edf7413803521237ea33745878c10545c"
SOURCE_COMMIT="f98da5079c152eb513697ea767249f4d942f192c"
SOURCE_PATH="docs/research/studies/i3-native-personal-perceptual-gap-two-retained-paid-dev-20270101/originals/COLD_REPORT.json"
BLOCKS=("primary","technical-repeat")
PROFILES=("stable-low","balanced-lag2-neutral","stable-high","switch-low-high","switch-high-low")
SETTLED="SETTLED_PERSONAL_PAID_CAPTURE"
MISSING="DUE_WITHOUT_PAID_CAPTURE"
PENDING="TERMINAL_PENDING_NO_PERSONAL_SCORE"
STATES=(SETTLED,MISSING,PENDING)


def need(ok,message):
    if not ok:
        raise ValueError(message)


def phase(t):
    return 1 if t<=12 else 2 if t<=30 else 3


def extract(source):
    need(type(source) is bytes and hashlib.sha256(source).hexdigest()==SOURCE_SHA256,"exact cold source pin")
    cold=json.loads(source)
    need(cold["complete_pairs"]==160 and cold["sealed"]==320 and cold["motor_ticks"]==15360
         and cold["scientific_verdict"]=="NOT_ISSUED","frozen cold roster")
    result=[]
    missing_external=0
    for p in cold["pairs"]:
        d=p["personal_feedback_diagnostic"]
        ext={}
        for e in p["external_diagnostic"]["rows"]:
            k=(e["t"],e["perceptual_target"])
            need(k not in ext,"duplicate external occurrence")
            ext[k]=e["actual_future_status"]=="ACTUAL_FUTURE_CAPTURE_BIT_OBSERVED"
            need(ext[k]==(type(e["actual_future_bit"]) is bool),"external availability witness")
        rows=[]
        matched=set()
        for r in d["rows"]:
            i,t,s,disp,dt=(r[k] for k in ("issue_tick","target_capture","source_paid_capture","disposition","disposition_tick"))
            need(r["defined_forecast"] is True and r["registration_status"]=="PERCEPTUAL_DEBT_STORED_MASKED"
                 and r["debt"][:2]==[i,t] and (disp==SETTLED)==(type(r["paid_bit"]) is bool),"paid occurrence source")
            if (i,t) in ext:
                matched.add((i,t))
            else:
                need(disp==PENDING and t>48,"unexpected missing external occurrence")
                missing_external+=1
            rows.append([i,t,s,disp,dt,ext.get((i,t),False)])
        need(len(rows)==d["registered_debts"] and matched==set(ext),"registration/external roster")
        result.append({"pair":p["pair"],"block":p["block"],"profile":p["stock_pattern"],"rows":rows})
    need(missing_external==1,"frozen missing external roster")
    return result


def summarize(pairs):
    counts=Counter()
    for p in pairs:
        rows=p["rows"]
        selected=[]
        seen=set()
        states=Counter()
        previous=0
        for row in rows:
            need(type(row) is list and len(row)==6,"projection row")
            i,t,s,d,dt,external=row
            need(all(type(x) is int for x in (i,t,s)) and 1<=s<i<t<=i+8 and i<=48 and i>previous
                 and d in STATES and type(external) is bool,"strict selected identity")
            need(dt is None if d==PENDING else type(dt) is int and dt==t,"disposition tick")
            previous=i
            counts["registered"]+=1
            states[d]+=1
            if t in seen:
                counts["duplicates_ignored"]+=1
                continue
            seen.add(t)
            selected.append(row)
        counts.update({f"registered_{k}":v for k,v in states.items()})
        counts["earliest_selected_all"]+=len(selected)
        counts["earliest_selected_settled_all"]+=sum(x[3]==SETTLED for x in selected)
        flags=set()
        for i,t,s,d,dt,external in selected:
            # Strictly earlier, distinct selected personal settlements only.
            prior={x[1] for x in selected if x[3]==SETTLED and x[4]<i}
            support=len(prior)>=4
            if not (13<=s<t<=48 and phase(s)==phase(t)):
                continue
            counts["window_selected"]+=1
            flags.add("window_selected_pairs")
            if support:
                counts["window_support4"]+=1
                flags.add("window_support4_pairs")
            if external:
                counts["window_external_available"]+=1
                flags.add("window_external_available_pairs")
                if support:
                    counts["window_external_support4"]+=1
                    flags.add("window_external_support4_pairs")
            if d==SETTLED:
                counts["window_personal_settled"]+=1
                flags.add("window_personal_settled_pairs")
                if support:
                    counts["window_personal_support4"]+=1
                    flags.add("window_personal_support4_pairs")
        for f in flags:
            counts[f]+=1
    keys=("registered","duplicates_ignored","earliest_selected_all","earliest_selected_settled_all",
          *(f"registered_{x}" for x in STATES),"window_selected","window_selected_pairs","window_support4",
          "window_support4_pairs","window_external_available","window_external_available_pairs",
          "window_external_support4","window_external_support4_pairs","window_personal_settled",
          "window_personal_settled_pairs","window_personal_support4","window_personal_support4_pairs")
    return {k:counts[k] for k in keys}


def coverage(s,kind):
    return (s[f"window_{kind}_support4"]>=8 and s[f"window_{kind}_support4_pairs"]>=4)


def review(pairs):
    need(type(pairs) is list and len(pairs)==160,"exact assigned pairs")
    seen=set()
    for p in pairs:
        need(type(p) is dict and set(p)=={"pair","block","profile","rows"} and type(p["pair"]) is str
             and p["pair"] not in seen and p["block"] in BLOCKS and p["profile"] in PROFILES
             and type(p["rows"]) is list,"projection pair")
        seen.add(p["pair"])
    cells=[]
    for b in BLOCKS:
        for p in PROFILES:
            subset=[x for x in pairs if (x["block"],x["profile"])==(b,p)]
            need(len(subset)==16,"exact cell allocation")
            s=summarize(subset)
            cells.append({"block":b,"profile":p,**s,
                          "external_minimum_support_descriptive":coverage(s,"external"),
                          "personal_minimum_support_descriptive":coverage(s,"personal")})
    total=summarize(pairs)
    need(total["registered"]==730 and total["registered_"+SETTLED]==547
         and total["registered_"+MISSING]==179 and total["registered_"+PENDING]==4
         and total["earliest_selected_all"]+total["duplicates_ignored"]==730
         and total["earliest_selected_settled_all"]==540,"frozen debt conservation")
    return {"scope":"POSTHOC_COVERAGE_ONLY_FROZEN_DEV_35_NOT_NEW_SCORE_NOT_GATE",
            "source_sha256":SOURCE_SHA256,"source_commit":SOURCE_COMMIT,"source_path":SOURCE_PATH,
            "assigned_pairs":160,"all":total,"cells":cells,
            "external_cells_meeting_support_minimum":sum(c["external_minimum_support_descriptive"] for c in cells),
            "personal_cells_meeting_support_minimum":sum(c["personal_minimum_support_descriptive"] for c in cells),
            "scientific_verdict":"NOT_ISSUED","activation":"NOT_AUTHORIZED"}


if __name__=="__main__":
    projection=extract(Path(sys.argv[1]).read_bytes())
    print(json.dumps({"projection":projection,"report":review(projection)},sort_keys=True,separators=(",",":")))
