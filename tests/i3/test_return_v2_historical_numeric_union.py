"""Static receipt and isolated input validation tests, no native execution."""
from pathlib import Path
import unittest
from tools import i3_return_v2_historical_numeric_union as U
from tools import i3_return_v2_tracked_json_crosscheck as R

ROOT=Path(__file__).resolve().parents[2]
STUDY=ROOT/"docs/research/studies/i3-return-v2-historical-numeric-union-20270102"


class TestHistoricalNumericUnion(unittest.TestCase):
    def test_exact_published_receipts(self):
        e2=(STUDY/"E2_READBACK.json").read_bytes()
        union=(STUDY/"COMBINED_READBACK.json").read_bytes()
        self.assertEqual(R.digest(e2),"c019d70e5e6c184b75a3f5d79c3079db2689293aa91fadcff5c1427f3b7d4176")
        self.assertEqual(R.digest(union),"edda43822e9aa255ba529b189162a290b929e5c4c01eee5da5a107c3f50995a3")
        h=R.strict(e2)
        u=R.strict(union)
        self.assertEqual(len(h["per_artifact"]),3)
        self.assertEqual(sum(sum(p["declared_identity_count"] for p in a["phases"].values())
                             for a in h["per_artifact"]),193536)
        self.assertEqual(h["historical_distinct_life_seeds"],200448)
        self.assertEqual(h["historical_seed_sha256"],U.HISTORICAL_PIN)
        self.assertFalse(h["raw_life_payloads_read"])
        self.assertFalse(h["global_freshness_established"])
        self.assertFalse(h["package_restored"])
        self.assertEqual(h["activation"],"NOT_AUTHORIZED")
        self.assertEqual(u["distinct_union"],200804)
        self.assertEqual(u["markers_subset"],176)
        self.assertEqual(u["candidate_hits"],[])
        self.assertTrue(u["matches_frozen_combined_digest"])
        self.assertTrue(u["matches_frozen_count"])

    def test_numeric_union_is_not_a_sum_and_collision_visible(self):
        ex={"combined_distinct_life_seeds":4,"combined_sorted_seed_sha256":U.seed_hash({1,2,3,4})}
        r=U.union_receipt({1,2},{2,3},{4},{4},{3},ex)
        self.assertEqual(r["distinct_union"],4)
        self.assertEqual(r["historical_tracked_overlap"],1)
        self.assertEqual(r["candidate_hits"],[3])
        with self.assertRaises(ValueError):
            U.union_receipt({1,2},{2,3},{4},{5},set(),ex)
        with self.assertRaises(ValueError):
            U.union_receipt({1,2},{2,3},{8},{8},set(),ex)

    def test_manifest_strict_identity(self):
        v={"schema":"i3-two-phase-panel/v1","status":"GENERATED","failure":None,
           "planned":2,"generated":2,"files":[{"identity":{"generation":0,"life_seed":7}},
                                              {"identity":{"generation":0,"life_seed":8}}]}
        self.assertEqual(U.e2_manifest(R.canonical(v),"G0",2),{7,8})
        for wrong in (True,7,0,"8"):
            v["files"][1]["identity"]["life_seed"]=wrong
            with self.assertRaises(ValueError):
                U.e2_manifest(R.canonical(v),"G0",2)
        v["files"][1]["identity"]["life_seed"]=8
        v["files"][1]["identity"]["generation"]=1
        with self.assertRaises(ValueError):
            U.e2_manifest(R.canonical(v),"G0",2)

    def test_fail_closed_before_read(self):
        with self.assertRaises(ValueError):
            U.review(b"{}",b"[]",b"[]",b"[]",lambda x:self.fail("ZIP read"),
                     lambda x:self.fail("F1 read"),lambda *x:self.fail("Git read"))
        with self.assertRaises(ValueError):
            U.e2_archive(b"invalid",{"size_in_bytes":7,"digest":"bad"})


if __name__=="__main__":
    unittest.main()
