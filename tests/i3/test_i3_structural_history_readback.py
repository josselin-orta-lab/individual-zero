"""Static controls over the declared historical plan roster, not native execution."""
import copy
from hashlib import sha256
import json
from pathlib import Path
import unittest
from tools import i3_structural_history_readback as A

ROOT=Path(__file__).resolve().parents[2]
REPORT=ROOT/"docs/research/studies/i3-dev-structural-history-readback-20270102/HISTORY_REPORT.json"
ROSTER=ROOT/"docs/research/studies/i3-return-v2-dev-ledger-coordinate-crosscheck-20270102/PLAN_ROSTER.json"


def example():
    return {"spawn":[1,0],"water":[[[1,0],{"stock":1}]],
            "changes":[[t,"water_stock",[1,0],t%2] for t in range(1,49)]}


class HistoryReadbackTests(unittest.TestCase):
    def test_predecision_timeline_uses_initial_then_first_47_updates(self):
        w=example()
        bits=A.origin_schedule(w)
        self.assertEqual(len(bits),48)
        self.assertEqual(bits[:3],(1,1,0))
        self.assertEqual(bits[-1],1)
        w["changes"][-1][-1]=1
        self.assertEqual(A.origin_schedule(w),bits)

    def test_incomplete_duplicate_or_untyped_event_refused(self):
        w=example()
        for bad in (w["changes"][:-1],[*w["changes"][:-1],w["changes"][-2]]):
            with self.assertRaises(ValueError):
                A.origin_schedule(dict(w,changes=bad))
        b=copy.deepcopy(w)
        b["changes"][0][-1]=True
        with self.assertRaises(ValueError):
            A.origin_schedule(b)

    def test_report_exact_roster_and_scope(self):
        raw=ROSTER.read_bytes()
        self.assertEqual(sha256(raw).hexdigest(),A.ROSTER_SHA)
        roster=json.loads(raw)
        r=json.loads(REPORT.read_bytes())
        self.assertEqual((r["plans_verified"],r["plans_horizon_48"],r["other_horizon_plans"]),(39,27,12))
        self.assertEqual((r["legacy_structural_sequences"],r["full_declared_origin_sequences"],
                          r["legacy_and_direct_intersection"],r["direct_only_sequences"],
                          r["legacy_only_sequences"]),(1415,1991,1415,576,0))
        self.assertEqual(r["full_sequence_sha256"],A.ORIGIN_SHA)
        self.assertEqual(r["legacy_sequence_sha256"],A.LEGACY_SHA)
        self.assertEqual(len(r["plans"]),len(roster))
        for i,(p,q) in enumerate(zip(r["plans"],roster,strict=True)):
            self.assertEqual((p["plan_index"],p["study"],p["plan_blob"],p["plan_sha256"]),
                             (i,q["study"],q["blob"],q["plan_sha256"]))
        self.assertEqual(sum(p["unique_origin_sequences"] or 0 for p in r["plans"]),1991)
        self.assertEqual(sum(p["legacy_overlap"] or 0 for p in r["plans"]),1415)
        self.assertFalse(r["actual_runtime_stock_replayed"])
        self.assertEqual(r["numeric_allocation_freshness"],"NOT_ESTABLISHED")
        self.assertEqual(r["scientific_verdict"],"NOT_ISSUED")
