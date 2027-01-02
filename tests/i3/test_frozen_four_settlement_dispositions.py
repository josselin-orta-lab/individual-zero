"""Fixed source readback for observed disposition classes only."""
import json
import unittest
from pathlib import Path
from tools import i3_frozen_four_settlement_dispositions as D

ROOT = Path(__file__).resolve().parents[2]
REPORT = "docs/research/studies/i3-dev-frozen-four-settlement-dispositions-20270102/DISPOSITION_REPORT.json"


class TestDisposition(unittest.TestCase):
    def setUp(self):
        self.support = (ROOT / D.SOURCE_PATH).read_bytes()
        self.report = json.loads((ROOT / REPORT).read_bytes())

    def test_exact_status_projection(self):
        result = D.review(self.report["status"], self.support)
        self.assertEqual(result,self.report["report"])
        self.assertEqual(result["all"]["personal_settled"],
                         dict(registered=547, selected=540, window=223, supported_window=111))
        self.assertEqual(result["all"]["due_no_visible_observation"],
                         dict(registered=179, selected=171, window=144, supported_window=116))

    def test_pending_storage_not_a_personal_score(self):
        c = self.report["report"]["all"]
        self.assertEqual(c["pending_process_unfunded_stamp_stored"]["supported_window"],1)
        self.assertEqual(c["pending_no_processing_budget"]["supported_window"],2)
        self.assertEqual(c["pending_beyond_terminal"]["registered"],1)
        self.assertEqual(c["pending_beyond_terminal"]["window"],0)

    def test_status_tampering_refused(self):
        self.report["status"][0]["rows"][0][3]="NO_VISIBLE_OBSERVATION"
        with self.assertRaises(ValueError):
            D.review(self.report["status"],self.support)

    def test_source_pin_refused(self):
        with self.assertRaises(ValueError):
            D.review(self.report["status"],self.support+b" ")

    def test_join_cannot_use_another_occurrence(self):
        f = D.load_support(self.support)
        self.report["status"][0]["rows"][0][0]+=1
        with self.assertRaises(ValueError):
            D.summarize(f["projection"],self.report["status"])


if __name__ == "__main__":
    unittest.main()
