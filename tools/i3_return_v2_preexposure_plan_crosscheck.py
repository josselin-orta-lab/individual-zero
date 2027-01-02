"""Read-only review of exact historical plan ZIPs, not an exclusion admission."""
import argparse
from collections import Counter
import io
from pathlib import Path
import zipfile

from tools import i3_return_v2_tracked_json_crosscheck as R

ROSTER_PIN = "1ec412280dbaeb34d09b749b3f7c12dcb0a58624c9a180f0b8599b35580b658d"
GROUPS = (
    (14183577073, 14184165710, 14186020639),
    (14207768835, 14207923490, 14213827437),
    (14266058295, 14267251560, 14278546177),
    (14317726997, 14318135726, 14329303886),
    (14435160421, 14435195718, 14455899574),
)
E2 = (14563943340, 14564976117, 14601206944)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def explicit_lists(plan, group):
    if group in (0, 1):
        fields = {"worlds": [w["life_seed"] for w in plan["worlds"]]}
    elif group == 2:
        fields = {"panel_worlds": [w["life_seed"] for p in plan["panels"] for w in p["worlds"]]}
    elif group == 3:
        fields = {"panel_worlds": [w["life_seed"] for p in plan["inner_native_technical_plan"]["panels"]
                                    for w in p["worlds"]],
                  "g2_holdout": [w["life_seed"] for w in plan["g2_holdout_reserved_worlds"]]}
    elif group == 4:
        nested = plan.get("native_original_data_generator_plan", plan)
        fields = {"panel_worlds": [w["life_seed"] for p in nested["panels"] for w in p["worlds"]],
                  "g2_holdout": [w["life_seed"] for w in nested["g2_heldout_worlds_reserved"]]}
    else:
        raise ValueError("unexpected group")
    vals = [x for values in fields.values() for x in values]
    need(all(type(x) is int and x > 0 for x in vals), "invalid life_seed")
    expected = 288 if group in (0, 1) else 576
    need(len(set(vals)) == expected, "distinct seeds")
    if group in (3, 4):
        h, panels = fields["g2_holdout"], fields["panel_worlds"]
        need(len(h) == len(set(h)) == 192 and len(panels) == len(set(panels)) == 576
             and set(h) <= set(panels), "holdout must be a repeated panel subset")
    else:
        need(len(vals) == expected, "unexpected repeats")
    need(Counter(vals) == Counter(R.explicit_life_seeds(plan)), "explicit and recursive scans differ")
    return vals


def read_plan(raw, record, group):
    need(type(raw) is bytes and len(raw) == record["size_in_bytes"]
         and "sha256:"+R.digest(raw) == record["digest"], "raw ZIP differs")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names = z.namelist()
        plans = [n for n in names if n in ("PLAN.json", "SCIENCE_PLAN.json")]
        need(len(names) == len(set(names)) and len(plans) == 1
             and set(names) <= {"PLAN.json", "SCIENCE_PLAN.json", "REHEARSALS.json"}
             and z.testzip() is None, "unexpected ZIP roster or CRC")
        name = plans[0]
        plan_raw = z.read(name)
    plan = R.strict(plan_raw)
    seal = plan.pop("allocation_sha256")
    need(type(seal) is str and R.digest(R.canonical(plan)) == seal, "allocation seal differs")
    seeds = explicit_lists(plan, group)
    receipt = {"id":record["id"], "plan_entry":name, "plan_bytes":len(plan_raw),
               "plan_sha256":R.digest(plan_raw), "allocation_sha256":seal,
               "explicit_occurrences":len(seeds), "distinct_life_seeds":len(set(seeds)),
               "holdout_repeats":len(seeds)-len(set(seeds)),
               "sorted_seed_sha256":R.digest(R.canonical(sorted(set(seeds))))}
    return seeds, receipt


def review(roster_raw, manifest_raw, read_zip):
    need(R.digest(roster_raw) == ROSTER_PIN, "source roster differs")
    need(R.digest(manifest_raw) == R.MANIFEST_PIN, "frozen manifest differs")
    roster = R.strict(roster_raw)
    ids = tuple(i for group in GROUPS for i in group)
    need(tuple(x["id"] for x in roster) == ids+E2, "exact 18 metadata records")
    need(all(x["expired"] is False for x in roster), "archived metadata not available")
    union = set()
    receipts = []
    occurrences = 0
    payload_bytes = 0
    for i, record in enumerate(roster[:15]):
        raw = read_zip(record["name"]+".zip")
        seeds, receipt = read_plan(raw, record, i//3)
        need(not union.intersection(seeds), "inter-plan seed repeats")
        union.update(seeds)
        receipts.append(receipt)
        occurrences += len(seeds)
        payload_bytes += len(raw)
    need(len(union) == 6912 and occurrences == 8064 and payload_bytes == 1680222,
         "unexpected source totals")
    candidates = [u[2] for u in R.strict(manifest_raw)["allocation"]["units"]]
    need(len(candidates) == 16 and len(set(candidates)) == 16
         and all(type(x) is int and x > 0 for x in candidates), "candidate roster")
    return {"scope":"15_HISTORICAL_PREEXPOSURE_PLANS_ONLY",
            "metadata_exact_count":18,"payload_exact_count":15,"payload_bytes":payload_bytes,
            "explicit_occurrences":occurrences,"distinct_life_seeds":len(union),
            "holdout_repeated_occurrences":occurrences-len(union),
            "sorted_seed_sha256":R.digest(R.canonical(sorted(union))),
            "candidate_life_seeds":len(candidates),"numeric_intersection":sorted(union.intersection(candidates)),
            "source_roster_sha256":ROSTER_PIN,"per_artifact":receipts,"e2_payloads_read":False,
            "full_exclusion_set_rechecked":False,"package_restored":False,
            "scientific_verdict":"NOT_ISSUED","activation":"NOT_AUTHORIZED"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip_dir",type=Path)
    parser.add_argument("roster",type=Path)
    parser.add_argument("manifest",type=Path)
    args = parser.parse_args()
    print(R.canonical(review(args.roster.read_bytes(),args.manifest.read_bytes(),
                             lambda n:(args.zip_dir/n).read_bytes())).decode())


if __name__ == "__main__":
    main()
