"""Static test of exact frozen #35 tick-work projection, no engine entrypoint."""
import copy
import hashlib
import json
from pathlib import Path
import unittest

from tools import i3_frozen_tick_cost_geometry as G

ROOT = Path(__file__).resolve().parents[2] / "docs/research/studies"
DIR = ROOT / "i3-dev-frozen-tick-cost-geometry-20270102"
GEOMETRY = ROOT / "i3-dev-retained-paid-geometry-source-readback-20270102/GEOMETRY_INPUT.json"
WORK = ROOT / "i3-dev-retained-paid-frozen-work-reconciliation-20270101/WORK_DECOMPOSITION.json"
PROJECTION_SHA = "fce28c1ea468cdeeccfae02ff4a0a12c045dc7f0ebc4b672ab747d6b69f14d3c"
REPORT_SHA = "3743d0baa1af403452028172564672b7263425528e83c156a7905ace51bfa2a1"


class TickCostGeometry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = G.exact(GEOMETRY.read_bytes(), G.GEOMETRY)
        cls.w = G.exact(WORK.read_bytes(), G.WORK)
        cls.p = G.exact((DIR / "PROJECTION.json").read_bytes(), PROJECTION_SHA)

    def test_exact_frozen_projection_and_conservation(self):
        r = G.reduce(self.p, self.g, self.w)
        output = G.canonical(r)
        self.assertEqual(hashlib.sha256(output).hexdigest(), REPORT_SHA)
        self.assertEqual(output, (DIR / "REPORT.json").read_bytes())
        self.assertEqual(r["all"]["ticks"], 7680)
        self.assertEqual([x["ticks"] for x in r["role_cells"]], [5922,415,556,73,408,221,64,21])
        for k in ("ticks", "registered", "due_debts_paid", "lookups_paid", "settled", "missing", "stamps_stored"):
            self.assertEqual(sum(x[k] for x in r["role_cells"]), r["all"][k])
        self.assertEqual(r["planned_ticks_beyond_observed_horizon"], 2)
        self.assertEqual(r["outside_horizon_cost"], "UNOBSERVED_NOT_ZERO")

    def test_overlap_not_double_counted(self):
        r = G.reduce(self.p, self.g, self.w)
        c = r["role_cells"]
        overlap = [x for x in c if "issue_tick" in x["roles"] and "perceptual_target" in x["roles"]]
        self.assertEqual(sum(x["ticks"] for x in overlap), 94)
        self.assertEqual(sum(x["missing"] for x in overlap), 102)
        self.assertEqual(sum(x["settled"] for x in overlap), 0)
        self.assertEqual(sum(x["stamps_stored"] for x in c if "arrival_target" in x["roles"]), 332)
        self.assertEqual(sum(x["stamps_stored"] for x in c if "perceptual_target" in x["roles"]), 541)

    def test_missing_tick_and_duplicate_issue_refused(self):
        p = copy.deepcopy(self.p)
        p["pairs"][next(iter(p["pairs"]))].pop()
        with self.assertRaisesRegex(ValueError, "exact observed horizon"):
            G.reduce(p, self.g, self.w)
        g = copy.deepcopy(self.g)
        g["rows"].append(copy.deepcopy(g["rows"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate issue"):
            G.reduce(self.p, g, self.w)

    def test_false_registration_and_bucket_refused(self):
        p = copy.deepcopy(self.p)
        row = self.g["rows"][0]
        p["pairs"][row["pair"]][row["issue_tick"] - 1][3] = 0
        with self.assertRaisesRegex(ValueError, "issue conservation"):
            G.reduce(p, self.g, self.w)
        p = copy.deepcopy(self.p)
        p["pairs"][row["pair"]][row["perceptual_target"] - 1][2] += 1
        with self.assertRaisesRegex(ValueError, "due status conservation"):
            G.reduce(p, self.g, self.w)

    def test_false_bill_and_negative_receipt_refused(self):
        w = copy.deepcopy(self.w)
        w["one_arm_per_pair"]["component_costs"]["due"]["memory_items"] += 1
        with self.assertRaisesRegex(ValueError, "historical charge margins"):
            G.reduce(self.p, self.g, w)
        zero = dict.fromkeys(G.FIELDS, 0)
        with self.assertRaisesRegex(ValueError, "negative work"):
            G.delta({"work_before": {**zero, "cycles": 1}, "work_after": zero})


if __name__ == "__main__":
    unittest.main()
