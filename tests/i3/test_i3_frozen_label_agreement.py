"""Static checks, not a native execution or scientific score."""
import json
from pathlib import Path
import unittest
from tools import i3_frozen_label_agreement as A

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "docs/research/studies/i3-dev-frozen-label-agreement-20270102/AGREEMENT_REPORT.json"


class AgreementTests(unittest.TestCase):
    def test_explicit_missing_is_not_dry(self):
        rows = [{"personal":p,"actual":a,"scheduled":s}
                for p,a,s in [(None,False,False),(False,False,False),
                              (False,True,True),(None,None,None),(True,None,None)]]
        q = A.counts(rows)
        self.assertEqual((q["rows"],q["both"],q["agree"],q["disagree"]),(5,2,1,1))
        self.assertEqual((q["external_only"],q["personal_only"],q["neither"]),(1,1,1))
        self.assertEqual(q["scheduled_actual_disagree"],0)

    def test_scheduled_and_actual_are_not_interchangeable(self):
        q = A.counts([{"personal":False,"actual":False,"scheduled":True}])
        self.assertEqual(q["agree"],1)
        self.assertEqual(q["scheduled_actual_disagree"],1)
        with self.assertRaises(ValueError):
            A.counts([{"personal":0,"actual":True,"scheduled":True}])

    def test_report_and_cells(self):
        r = json.loads(REPORT.read_bytes())
        self.assertEqual(r["source_sha256"],A.S.SOURCE_SHA256)
        self.assertEqual(r["assigned_pairs"],160)
        self.assertEqual(len(r["cells"]),10)
        self.assertEqual([(r["all"][k]["rows"],r["all"][k]["both"],
                           r["all"][k]["agree"],r["all"][k]["disagree"])
                          for k in A.SCOPES],[(730,547,545,2),(715,540,538,2),
                                              (370,223,222,1),(230,111,111,0)])
        for k in A.SCOPES:
            for field in A.FIELDS:
                self.assertEqual(sum(c["counts"][k][field] for c in r["cells"]),r["all"][k][field])
        self.assertEqual(r["all"]["window4"]["external_only"],119)
        self.assertEqual(r["external_independence"],"NOT_ESTABLISHED")
        self.assertFalse(r["label_substitution"])

    def test_disagreements_are_not_corrected(self):
        r = json.loads(REPORT.read_bytes())
        self.assertEqual(len(r["disagreements"]),2)
        self.assertEqual([(d["issue_tick"],d["target_tick"],d["window"],d["window4"])
                          for d in r["disagreements"]],[(3,4,False,False),(21,22,True,False)])
        for d in r["disagreements"]:
            self.assertIs(d["personal"],False)
            self.assertIs(d["actual"],True)
            self.assertIs(d["scheduled"],True)
        self.assertEqual(r["scientific_verdict"],"NOT_ISSUED")
        self.assertEqual(r["activation"],"NOT_AUTHORIZED")

    def test_source_pin_refuses_changed_bytes(self):
        with self.assertRaises(ValueError):
            A.review(b"{}")
