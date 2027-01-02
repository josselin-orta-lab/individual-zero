"""Static support count reproduction; no engine or cohort launch."""
import hashlib
import json
from pathlib import Path
import unittest
from tools import i3_frozen_four_settlement_support as M

ROOT=Path(__file__).resolve().parents[2]
REPORT=ROOT/"docs/research/studies/i3-dev-frozen-four-settlement-support-20270102/SUPPORT_READBACK.json"
PIN="6f469d8749366c8f9fe93306a7e200fa38f5346248266b74af85c9550310fe34"


class SupportReadback(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data=REPORT.read_bytes()
        if hashlib.sha256(data).hexdigest()!=PIN:
            raise ValueError("published projection pin mismatch")
        cls.frozen=json.loads(data)

    def test_exact_frozen_projection_counts(self):
        r=M.review(self.frozen["projection"])
        self.assertEqual(r,self.frozen["report"])
        a=r["all"]
        self.assertEqual((a["registered"],a["duplicates_ignored"],a["earliest_selected_all"]), (730,15,715))
        self.assertEqual((a["window_selected"],a["window_support4"],a["window_support4_pairs"]), (370,230,82))
        self.assertEqual((a["window_personal_settled"],a["window_personal_support4"],a["window_personal_support4_pairs"]), (223,111,50))
        self.assertEqual((r["external_cells_meeting_support_minimum"],r["personal_cells_meeting_support_minimum"]), (10,7))
        self.assertEqual(r["scientific_verdict"],"NOT_ISSUED")
        self.assertEqual(r["activation"],"NOT_AUTHORIZED")

    def test_strictly_prior_not_same_tick(self):
        S=M.SETTLED
        rows=[[12,14,11,S,14,True],[13,15,12,S,15,True],[14,16,13,S,16,True],
              [15,17,14,S,17,True],[17,18,16,S,18,True],[18,19,17,S,19,True]]
        r=M.summarize([{"rows":rows}])
        self.assertEqual(r["window_selected"],4)
        self.assertEqual(r["window_support4"],1)

    def test_duplicate_target_keeps_earliest_missing(self):
        S,X=M.SETTLED,M.MISSING
        rows=[[12,14,11,S,14,True],[13,15,12,S,15,True],[14,16,13,S,16,True],
              [15,17,14,X,17,True],[16,17,15,S,17,True],[18,19,17,S,19,True]]
        r=M.summarize([{"rows":rows}])
        self.assertEqual(r["duplicates_ignored"],1)
        self.assertEqual(r["window_support4"],0)

    def test_missing_external_not_dry_and_source_pin_rejection(self):
        r=M.summarize([{"rows":[[14,15,13,M.MISSING,15,False]]}])
        self.assertEqual(r["window_selected"],1)
        self.assertEqual(r["window_external_available"],0)
        self.assertEqual(r["window_personal_settled"],0)
        with self.assertRaisesRegex(ValueError,"exact cold source pin"):
            M.extract(b"{}")


if __name__=="__main__":
    unittest.main()
