"""Detached diagnostic for supplied registration/geometry coincidences.

No label or probability is accepted. This is an analyst-only roster:
supplied complete observations are not native authentication, and nothing
here changes the fixed local-skill coverage/score gate or the motor.
The supplied projection represents exact same-tick due processing only;
late or ambiguous processing is explicitly refused rather than imputed.
"""
from collections import Counter, defaultdict

STORAGE = ("STAMP_STORED", "STAMP_UNFUNDED", "NO_VISIBLE_OBSERVATION",
           "NO_PROCESSING_BUDGET")
PROCESS = ("NO_DUE", "PROCESSED", "PROCESS_UNFUNDED", "NO_PROCESSING_BUDGET")
ROLES = ("ISSUE", "NOMINAL_TARGET", "PLANNED_ARRIVAL_TICK")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def review(ticks, registrations, terminal_tick, horizon):
    need(type(terminal_tick) is int and type(horizon) is int and
         0 <= terminal_tick <= horizon <= 48 and horizon >= 1 and
         type(ticks) is list and len(ticks) == terminal_tick and
         type(registrations) is list and len(registrations) <= terminal_tick,
         "complete bounded supplied trace")
    events = {}
    for expected, r in enumerate(ticks, 1):
        need(type(r) is dict and set(r) == {"tick", "distance", "storage", "processing",
                                            "processed_issues"}, "exact supplied occurrence")
        t, d = r["tick"], r["distance"]
        need(type(t) is int and t == expected and type(d) is int and 0 <= d <= 4096,
             "contiguous supplied geometry")
        need(type(r["storage"]) is str and r["storage"] in STORAGE and
             type(r["processing"]) is str and r["processing"] in PROCESS and
             type(r["processed_issues"]) is list and
             all(type(i) is int and 1 <= i < t for i in r["processed_issues"]) and
             r["processed_issues"] == sorted(set(r["processed_issues"])),
             "exact supplied storage/process receipt")
        if r["storage"] in ("STAMP_STORED", "STAMP_UNFUNDED"):
            need(d <= 1, "visible stamp outside neighborhood")
        if r["storage"] == "NO_VISIBLE_OBSERVATION":
            need(d > 1, "invisible within neighborhood")
        need((r["storage"] == "NO_PROCESSING_BUDGET") ==
             (r["processing"] == "NO_PROCESSING_BUDGET"), "processing budget/stamp witness")
        events[t] = r

    issue = {}
    due = defaultdict(list)
    roles = defaultdict(set)
    for r in registrations:
        need(type(r) is dict and set(r) == {"issue", "target", "arrival"},
             "exact supplied registered debt identity")
        i, n, a = (r[k] for k in ("issue", "target", "arrival"))
        need(all(type(v) is int for v in (i, n, a)) and
             1 <= i <= terminal_tick and i < n == a - 1 and n - i <= 8 and
             i not in issue and (not issue or i > next(reversed(issue))),
             "strict unique registered chronology")
        need(events[i]["distance"] == a - i and events[i]["distance"] >= 2,
             "registered unseen shortest-route geometry")
        issue[i] = r
        due[n].append(i)
        for t, role in zip((i, n, a), ROLES):
            roles[t].add(role)

    for t, r in events.items():
        expected = due.get(t, [])
        p, ids = r["processing"], r["processed_issues"]
        if p == "PROCESSED":
            need(bool(expected) and ids == expected, "complete exact due-bucket receipt")
        else:
            need(not ids, "unprocessed bucket must not consume debts")
            if p == "NO_DUE":
                need(not expected, "due bucket not silently omitted")
            if p == "PROCESS_UNFUNDED":
                need(bool(expected), "unfunded processing without due bucket")
        if t in issue:
            need(r["storage"] not in ("STAMP_STORED", "STAMP_UNFUNDED", "NO_PROCESSING_BUDGET"),
                 "new paid unseen registration requires eligible storage/budget")

    def witness(t):
        if t not in events:
            return {"status": "UNOBSERVED_BEYOND_SUPPLIED_TERMINAL", "distance": None,
                    "storage": None, "same_tick_registration": None,
                    "within_design_horizon": t <= horizon}
        e = events[t]
        return {"status": "SUPPLIED_TICK_OBSERVED", "distance": e["distance"],
                "storage": e["storage"], "same_tick_registration": t in issue,
                "within_design_horizon": t <= horizon}

    result = []
    counts = Counter()
    selected_counts = Counter()
    for i, r in issue.items():
        n, a = r["target"], r["arrival"]
        selected = due[n][0] == i
        e = events.get(n)
        if e is None:
            disposition = "NOMINAL_BEYOND_SUPPLIED_TERMINAL"
        elif e["processing"] != "PROCESSED":
            disposition = ("NOMINAL_NO_PROCESSING_BUDGET" if e["processing"] == "NO_PROCESSING_BUDGET"
                           else "NOMINAL_DUE_PROCESS_UNFUNDED")
        elif e["storage"] == "STAMP_STORED":
            disposition = "NOMINAL_PAID_STAMP_PROCESSED"
        elif e["storage"] == "STAMP_UNFUNDED":
            disposition = "NOMINAL_VISIBLE_STAMP_UNFUNDED"
        else:
            disposition = ("NOMINAL_OUTSIDE_WITH_SAME_TICK_REGISTRATION" if n in issue
                           else "NOMINAL_OUTSIDE_WITHOUT_SAME_TICK_REGISTRATION")
        counts[disposition] += 1
        if selected:
            selected_counts[disposition] += 1
        result.append({**r, "earliest_registered_target": selected,
                       "nominal": witness(n), "planned_arrival_tick": witness(a),
                       "disposition": disposition})
    cells = Counter(tuple(role for role in ROLES if role in roles[t]) for t in events)
    unobserved = sorted(t for t in roles if t not in events)
    need(sum(cells.values()) == terminal_tick and sum(counts.values()) == len(issue)
         and sum(selected_counts.values()) == len(due), "denominator conservation")
    return {"scope": "SUPPLIED_REGISTRATION_GEOMETRY_DIAGNOSTIC_ONLY",
            "observed_ticks": terminal_tick, "registered_including_duplicates": len(issue),
            "earliest_selected": len(due), "duplicate_registered": len(issue) - len(due),
            "role_cells": [{"roles": list(k), "ticks": v} for k, v in sorted(cells.items())],
            "unobserved_role_ticks": unobserved,
            "outside_design_role_ticks": [t for t in unobserved if t > horizon],
            "dispositions_all_registered": dict(counts),
            "dispositions_earliest_selected": dict(selected_counts), "registered_roster": result,
            "native_receipt_established": False, "actual_arrival_established": False,
            "score_or_gate_changed": False, "scientific_verdict": "NOT_ISSUED",
            "activation": "NOT_AUTHORIZED"}
