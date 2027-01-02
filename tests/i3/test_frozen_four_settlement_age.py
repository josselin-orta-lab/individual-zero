"""Static exact age/phase distribution, not a phase-dependent policy."""
import hashlib
import json
from pathlib import Path
import unittest
from tools import i3_frozen_four_settlement_age as M
from tools import i3_frozen_four_settlement_support as S

ROOT=Path(__file__).resolve().parents[2]
REPORT=ROOT/"docs/research/studies/i3-dev-frozen-four-settlement-age-20270102/AGE_REPORT.json"


class AgeReadback(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=(ROOT/M.SOURCE_PATH).read_bytes()
        cls.r=M.review(cls.data)

    def test_published_output(self):
        actual=(json.dumps(self.r,indent=2,sort_keys=True)+"\n").encode()
        self.assertEqual(actual,REPORT.read_bytes())
        self.assertEqual(hashlib.sha256(actual).hexdigest(),"3d32958b155941a94ebe70484866a6ff2face397baa96646381d72a97850118b")

    def test_frozen_margins_and_switch_profiles(self):
        e,p=(self.r["all"][k] for k in ("external","personal"))
        self.assertEqual(e["same_phase_settlement_count_histogram"],[8,69,94,39,20])
        self.assertEqual(p["same_phase_settlement_count_histogram"],[5,38,29,23,16])
        self.assertEqual((e["cross_phase_occurrences"],p["cross_phase_occurrences"]),(210,95))
        self.assertEqual(p["oldest_settlement_age"]["range"],[7,23])
        self.assertEqual(p["oldest_settlement_age"]["median"],"13")
        switch=self.r["switch_profiles"]["personal"]
        self.assertEqual((switch["supported_occurrences"],switch["cross_phase_occurrences"]),(49,43))
        main=[c for c in self.r["cells"] if c["block"]=="primary" and c["profile"].startswith("switch")]
        self.assertEqual(sum(c["personal"]["all_four_same_phase_occurrences"] for c in main),0)
        self.assertEqual(self.r["activation"],"NOT_AUTHORIZED")

    def test_last_four_strictly_prior_and_phase_not_recency_threshold(self):
        s=S.SETTLED
        rows=[[6,7,5,s,7,True],[8,9,7,s,9,True],[10,11,9,s,11,True],
              [13,14,12,s,14,True],[14,15,13,s,15,True],
              [15,16,14,s,16,True],[16,17,15,s,17,True]]
        out=M.select([{"pair":"p","block":"primary","profile":"switch-low-high","rows":rows}])
        self.assertEqual([r["issue"] for r in out],[15,16])
        self.assertEqual(out[0]["prior_settlement_ticks"],[7,9,11,14])
        self.assertEqual(out[0]["same_phase_count"],1)
        self.assertEqual(out[1]["prior_settlement_ticks"],[9,11,14,15])
        self.assertEqual(out[1]["same_phase_count"],2)

    def test_empty_and_pin_rejection(self):
        x=M.describe([])
        self.assertIsNone(x["oldest_settlement_age"]["median"])
        self.assertEqual(x["same_phase_settlement_count_histogram"],[0]*5)
        with self.assertRaisesRegex(ValueError,"exact projection pin"):
            M.review(self.data+b" ")


if __name__=="__main__":
    unittest.main()
