"""Static checks on two source-locked DEV #35 summary margins."""
import hashlib
import json
import unittest
from fractions import Fraction as F
from pathlib import Path
from tools import i3_retained_paid_frozen_coverage_load as M

ROOT=Path(__file__).resolve().parents[2]


class CoverageLoad(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work=(ROOT/M.WORK_PATH).read_bytes()
        cls.geo=(ROOT/M.GEO_PATH).read_bytes()
        cls.result=M.review(cls.work,cls.geo)

    def test_exact_published_output(self):
        actual=(json.dumps(self.result,indent=2,sort_keys=True)+"\n").encode()
        published=(ROOT/"docs/research/studies/i3-dev-retained-paid-frozen-coverage-load-20270102/COVERAGE_LOAD.json").read_bytes()
        self.assertEqual(actual,published)
        self.assertEqual(hashlib.sha256(actual).hexdigest(),"30ded1c37a8ce6a4740381d5a12891a809246e1c3724aafe8b88ec192f6f30b0")

    def test_exact_global_margins_and_non_identity(self):
        r=self.result["all"]
        self.assertEqual((r["registered"],r["settled"],r["nominal_paid"],r["paid_at_planned_tick"]), (730,547,548,338))
        self.assertEqual(r["feedback_energy"],"306883/2500")
        self.assertEqual(r["feedback_vigilance"],"5809/20")
        self.assertEqual(r["coverage_paid_at_planned_tick"],"169/365")
        self.assertFalse(self.result["occurrence_join_established"])
        self.assertFalse(self.result["future_price_established"])

    def test_block_margin_not_selected_primary_subset(self):
        p,t=(self.result["block_margins"][b] for b in M.BLOCKS)
        self.assertEqual((p["registered"],p["paid_at_planned_tick"]), (323,160))
        self.assertEqual((t["registered"],t["paid_at_planned_tick"]), (407,178))

    def test_load_coverage_contrast_not_marginal_price(self):
        cells={(c["block"],c["profile"]):c for c in self.result["cells"]}
        lo,hi=(cells["technical-repeat",p] for p in ("stable-low","stable-high"))
        self.assertEqual((lo["coverage_paid_at_planned_tick"],hi["coverage_paid_at_planned_tick"]), ("37/59","34/99"))
        self.assertLess(F(hi["feedback_energy_per_registered_count"]),F(lo["feedback_energy_per_registered_count"]))
        a="aggregate_feedback_energy_divided_by_planned_tick_paid_count"
        self.assertGreater(F(hi[a])/F(lo[a]),F(17,10))
        self.assertEqual(self.result["scientific_verdict"],"NOT_ISSUED")
        self.assertEqual(self.result["activation"],"NOT_AUTHORIZED")

    def test_source_pins_reject_even_whitespace_changes(self):
        for w,g in ((self.work+b" ",self.geo),(self.work,self.geo+b" ")):
            with self.assertRaisesRegex(ValueError,"source pin mismatch"):
                M.review(w,g)


if __name__=="__main__":
    unittest.main()
