"""Read-only binary forecast reduction, not a seal, predictor or scientific verdict."""
from collections import Counter
from dataclasses import dataclass
from math import fsum

SCORED = "OBSERVED"
MISSING = "DEFINED_LABEL_MISSING"
UNDEFINED = ("DEAD_BEFORE_OPPORTUNITY", "DENIED_FUNDING", "NO_SUPPORT", "NOT_REVISITED")
STATUSES = (SCORED, MISSING, *UNDEFINED)


@dataclass(frozen=True, slots=True)
class Event:
    unit: str
    event: str
    status: str
    baseline: float | None = None
    candidate: float | None = None
    retained_water: bool | None = None


def _identifier(s):
    if type(s) is not str or not s or s.strip() != s:
        raise ValueError("canonical nonempty ID required")
    return s


def _probability(p):
    if type(p) not in (int, float) or not 0 <= p <= 1:
        raise ValueError("finite probability required")
    return float(p)


def _mean(values):
    return fsum(values) / len(values) if values else None


def reduce_forecasts(*, assigned, events):
    """Use a frozen assignment and pre-outcome pairs verified by the caller.

    This calculator does not authenticate inputs. Bounds cover defined outcomes
    only, not unrealized revisits, nonexistent after-death outcomes or no support.
    """
    if type(assigned) is not dict or not assigned:
        raise ValueError("nonempty assigned unit manifest required")
    keys = set()
    for unit, names in assigned.items():
        _identifier(unit)
        if type(names) is not tuple or not names:
            raise ValueError("nonempty tuple of assigned event IDs required")
        unit_keys = {(unit, _identifier(event)) for event in names}
        if len(unit_keys) != len(names):
            raise ValueError("duplicate assignment")
        keys.update(unit_keys)
    rows = {}
    for entry in events:
        if type(entry) is not Event or entry.status not in STATUSES:
            raise ValueError("unknown event schema or status")
        key = (_identifier(entry.unit), _identifier(entry.event))
        if key not in keys or key in rows:
            raise ValueError("unassigned or duplicate event")
        if entry.status == SCORED:
            if type(entry.retained_water) is not bool:
                raise ValueError("observed retained water must be a Boolean")
        elif entry.retained_water is not None:
            raise ValueError("unobserved or undefined events cannot have labels")
        rows[key] = entry
    if set(rows) != keys:
        raise ValueError("explicit disposition required for all assigned events")
    by_unit = {unit: [Counter(), [], [], []] for unit in sorted(assigned)}
    for (unit, _), row in sorted(rows.items()):
        counts, scored, low, high = by_unit[unit]
        counts[row.status] += 1
        if row.status in (SCORED, MISSING) or row.baseline is not None or row.candidate is not None:
            p, q = _probability(row.baseline), _probability(row.candidate)
        if row.status not in (SCORED, MISSING):
            continue
        def delta(y):
            return (q - y) ** 2 - (p - y) ** 2
        if row.status == SCORED:
            d = delta(row.retained_water)
            scored.append(d)
            low.append(d)
            high.append(d)
        else:
            d0, d1 = delta(False), delta(True)
            low.append(min(d0, d1))
            high.append(max(d0, d1))
    units = []
    for unit, (counts, scored, low, high) in by_unit.items():
        units.append({"unit": unit, "status_counts": dict(sorted(counts.items())),
                      "observed_count": len(scored), "defined_outcome_count": len(low),
                      "observed_delta": _mean(scored),
                      "defined_lower": _mean(low), "defined_upper": _mean(high)})
    observed = [r["observed_delta"] for r in units if r["observed_delta"] is not None]
    defined = [r for r in units if r["defined_lower"] is not None]
    return {"assigned_units": len(units), "observed_units": len(observed),
            "units_with_defined_outcomes": len(defined),
            "unit_mean_observed_delta": _mean(observed),
            "unit_mean_defined_lower": _mean([r["defined_lower"] for r in defined]),
            "unit_mean_defined_upper": _mean([r["defined_upper"] for r in defined]),
            "per_unit": units}
