"""Offline audit of F1I..F1O seed allocations. It cannot authorize exposure."""
from __future__ import annotations

import json

from tools import stage8f1o_prereg_static_guard as prereg

# Reviewed seed-producing files and their exact inclusive allocations. Pins
# keep source-derived arithmetic from silently outliving its implementation.
GENERATORS = (
    ("i_independent_lived_resources", "a7fce09707233830d017d4a4c8a57af2699ded17",
     (("F1I", 202611210101, 202611210116),)),
    ("j_native_equal_cost_prospective", "5baee68750b9ebf7e9121a479e30c2115934b25a",
     (("F1J", 202611219001, 202611219016),)),
    ("k_policy_cost_value_prospective", "4c5f0dc07c908c402cdf1409d0a16c086037138f",
     (("F1K_DEV", 202611219201, 202611219202),
      ("F1K_DEV_R", 202611219301, 202611219316))),
    ("l_paid_content_body_value_dev", "27844d31de5da3dd7ccc22f4c80c27be76f1a0e0",
     (("F1L_DEV", 202611229601, 202611229608),)),
    ("m_dev_residual_mediation", "5e1da0b922b55bd8c9f917141e8a83dfd80e3283",
     (("F1M_DEV", 202611239601, 202611239608),
      ("F1M_DEV_R", 202611239611, 202611239618))),
    ("n_dev_native_transport", "8a1f94ebce505449cb6014c4fc5900e71c04678f",
     (("F1N_DEV_A", 202611269101, 202611269108),
      ("F1N_DEV_B", 202611269121, 202611269128))),
)
HISTORICAL = ("F1I", "F1J", "F1K", "F1L", "F1M", "F1N")
COUNTS = (16, 16, 16, 32, 32, 48)


def origin_seeds(rows, expected_count):
    if type(rows) is not list or len(rows) != expected_count:
        raise ValueError("unexpected origin count")
    seen = set()
    seeds = []
    for row in rows:
        if (type(row) is not dict or type(row.get("id")) is not str
                or not row["id"] or row["id"] in seen
                or type(row.get("seed")) is not int or row["seed"] < 0):
            raise ValueError("invalid or duplicate origin identity")
        seen.add(row["id"])
        seeds.append(row["seed"])
    return tuple(seeds)


def allocation_counts(*partitions):
    """Reject a seed reused anywhere in the declared coverage."""
    owners = {}
    counts = {}
    for partition in partitions:
        for name, seeds in partition.items():
            if name in counts:
                raise ValueError(f"duplicate allocation {name}")
            counts[name] = len(seeds)
            for seed in seeds:
                if seed in owners:
                    raise ValueError(f"seed {seed} reused in {owners[seed]} and {name}")
                owners[seed] = name
    return counts


def reviewed_generators():
    ranges = {}
    for suffix, sha, allocations in GENERATORS:
        prereg.exact(prereg.ROOT / f"tools/stage8f1{suffix}.py", sha)
        for cohort, first, last in allocations:
            if cohort in ranges or first > last:
                raise ValueError(f"invalid or duplicate generator allocation {cohort}")
            ranges[cohort] = tuple(range(first, last + 1))
    return ranges


def audit():
    grid, _ = prereg.check_files()
    literal = {}
    for name, count in zip(HISTORICAL, COUNTS, strict=True):
        prefix = f"STAGE8{name}_"
        paths = [p for p in grid["prior_grids"] if p.rsplit("/", 1)[-1].startswith(prefix)]
        if len(paths) != 1:
            raise ValueError(f"missing or ambiguous pinned grid for {name}")
        historical = json.loads((prereg.ROOT / paths[0]).read_bytes())
        literal[name] = origin_seeds(historical["origins"], count)

    generated = reviewed_generators()
    for name in ("F1I", "F1J"):
        if generated.pop(name) != literal[name]:
            raise ValueError(f"{name} generated seeds do not match pinned grid")
    prospective = {
        "F1O_DEV_A": origin_seeds(grid["dev_allocations"]["A"], 8),
        "F1O_DEV_B": origin_seeds(grid["dev_allocations"]["B"], 8),
        "F1O_RESERVED": origin_seeds(grid["origins"], 48),
    }
    counts = allocation_counts(literal, generated, prospective)
    return {
        "status": "F1O_RECENT_STAGE8_SEED_PASS_FULL_HISTORY_UNVERIFIED",
        "allocations": counts,
        "unique_seeds_checked": sum(counts.values()),
        "source_generator_pins": len(GENERATORS),
        "historical_execution_provenance_verified": False,
        "full_history_verified": False,
        "scientific_dispatch_authorized": False,
        "native_world_steps": 0,
    }


if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True))
