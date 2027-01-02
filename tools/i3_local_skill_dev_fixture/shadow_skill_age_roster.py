"""Complete diagnostic roster for an explicitly supplied synthetic age trace.

Run the existing checked fixture, not a native life. Preserve every selected
registration, including no-score due events and end-of-supply pending entries.
The declared terminal tick is a fixture boundary, not a native death witness.
"""
from collections import Counter
from copy import deepcopy
from . import settled_skill as S
from . import shadow_skill_age_adapter as A

SELECTED = "EARLIEST_PAID_TARGET_SELECTED"
DUPLICATE = "DUPLICATE_TARGET_IGNORED_EARLIEST_SELECTED"
NO_PAID = "NO_PAID_REGISTRATION"
SETTLED = "PERSONAL_PAID_TARGET_SETTLED"
PENDING = "SUPPLIED_HORIZON_PENDING_NO_PERSONAL_SCORE"


def review(events, terminal_tick):
    S.need(type(events) is tuple and type(terminal_tick) is int
           and 1 <= terminal_tick <= 48 and len(events) == terminal_tick,
           "complete bounded supplied fixture trace")
    a = A.AgeShadow()
    roster = {}
    counts = Counter()
    for expected, args in enumerate(events, 1):
        S.need(type(args) is tuple and len(args) == 7 and type(args[0]) is int
               and args[0] == expected, "contiguous supplied ticks")
        a, audit = A.step(a, *args)
        old = audit["unchanged_shadow_fixture"]
        disposition = old["native_fixture"]["registration"]
        S.need(disposition in (SELECTED, DUPLICATE, NO_PAID), "registration disposition")
        counts[disposition] += 1
        for outcome in old["outcomes"]:
            token = outcome["token"]
            S.need(token in roster and roster[token]["outcome"] is None
                   and roster[token]["registration"]["target"] == expected,
                   "exact single due outcome")
            roster[token]["outcome"] = deepcopy(outcome)
        r = old["registration"]
        if disposition == SELECTED:
            S.need(r is not None and r["issue"] == expected
                   and r["token"] not in roster, "exact selected registration")
            roster[r["token"]] = {"registration": deepcopy(r),
                                  "prior_age_audit": deepcopy(audit["prior_age_audit"]),
                                  "outcome": None}
        else:
            S.need(r is None, "nonselected registration has no shadow entry")
    outstanding = {p.token: p for p in a.shadow.pending}
    S.need({k for k, v in roster.items() if v["outcome"] is None} == set(outstanding),
           "terminal pending roster")
    for token, p in outstanding.items():
        S.need(p.target > terminal_tick, "pending target beyond supplied horizon")
        roster[token]["outcome"] = {"token": token, "target": p.target,
            "status": PENDING, "pre_tick_witness": p.pre_tick_witness,
            "native_probability": str(p.native), "shadow_probability": str(p.shadow),
            "actual_paid_bit": None, "native_loss": None, "shadow_loss": None,
            "constant_loss": None}
    settled = missing = pending = 0
    for v in roster.values():
        o = v["outcome"]
        if o["status"] == SETTLED:
            settled += 1
        elif o["status"] == PENDING:
            pending += 1
        else:
            S.need(o["status"].startswith("SELECTED_TARGET_DUE_NO_PERSONAL_SCORE:"),
                   "explicit due without score")
            missing += 1
        if o["status"] != SETTLED:
            S.need(all(o[k] is None for k in ("actual_paid_bit", "native_loss",
                                             "shadow_loss", "constant_loss")),
                   "no personal observation means no score")
        S.need(v["prior_age_audit"]["before_tick"] == v["registration"]["issue"]
               and v["prior_age_audit"]["witness"] == v["registration"]["pre_tick_witness"],
               "pre-tick age and gate binding retained")
    S.need(settled + missing + pending == len(roster) == counts[SELECTED],
           "selected roster conservation")
    return {"scope": "SUPPLIED_SYNTHETIC_AGE_SHADOW_COMPLETE_ROSTER_ONLY",
            "terminal_tick": terminal_tick, "observed_ticks": len(events),
            "registration_dispositions": {k: counts[k] for k in (SELECTED, DUPLICATE, NO_PAID)},
            "registered_including_duplicates": counts[SELECTED] + counts[DUPLICATE],
            "selected": len(roster), "settled": settled, "missing_due": missing,
            "pending_at_supplied_boundary": pending,
            "selected_roster": list(roster.values()),
            "native_payment_established": False, "native_terminal_established": False,
            "scientific_verdict": "NOT_ISSUED", "activation": "NOT_AUTHORIZED"}
