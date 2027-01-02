"""Static plan receipt checks, no native execution or external ZIP download."""
from pathlib import Path
import unittest
from tools import i3_return_v2_preexposure_plan_crosscheck as P
from tools import i3_return_v2_tracked_json_crosscheck as R

ROOT = Path(__file__).resolve().parents[2]
STUDY = ROOT / "docs/research/studies/i3-return-v2-preexposure-plan-crosscheck-20270102"


class TestPlanCrosscheck(unittest.TestCase):
    def test_exact_published_receipt(self):
        raw=(STUDY/"SOURCE_ROSTER.json").read_bytes()
        self.assertEqual(R.digest(raw),P.ROSTER_PIN)
        roster=R.strict(raw)
        report=R.strict((STUDY/"READBACK.json").read_bytes())
        self.assertEqual(len(roster),18)
        self.assertEqual(len({r["workflow_run"]["id"] for r in roster}),7)
        self.assertEqual(sum(r["size_in_bytes"] for r in roster),169404403)
        self.assertEqual(sum(r["size_in_bytes"] for r in roster[:15]),1680222)
        receipt=report["per_artifact"]
        self.assertEqual([x["id"] for x in receipt],[x["id"] for x in roster[:15]])
        self.assertEqual([sum(x["distinct_life_seeds"] for x in receipt[i:i+3])
                          for i in range(0,15,3)],[864,864,1728,1728,1728])
        self.assertEqual(sum(x["explicit_occurrences"] for x in receipt),8064)
        self.assertEqual(sum(x["holdout_repeats"] for x in receipt),1152)
        self.assertEqual(report["distinct_life_seeds"],6912)
        self.assertEqual(report["numeric_intersection"],[])
        self.assertFalse(report["e2_payloads_read"])
        self.assertFalse(report["full_exclusion_set_rechecked"])
        self.assertFalse(report["package_restored"])
        self.assertEqual(report["activation"],"NOT_AUTHORIZED")

    def test_holdout_is_subset_and_recursive_agrees(self):
        worlds=[{"life_seed":i} for i in range(1,577)]
        v={"inner_native_technical_plan":{"panels":[{"worlds":worlds}]},
           "g2_holdout_reserved_worlds":worlds[:192]}
        self.assertEqual(len(P.explicit_lists(v,3)),768)
        v["g2_holdout_reserved_worlds"]=[{"life_seed":1000}]+worlds[1:192]
        with self.assertRaises(ValueError):
            P.explicit_lists(v,3)
        v["g2_holdout_reserved_worlds"]=worlds[:192]
        v["unrelated"]={"life_seed":worlds[0]["life_seed"]}
        with self.assertRaises(ValueError):
            P.explicit_lists(v,3)

    def test_fail_closed_before_payload_read(self):
        with self.assertRaises(ValueError):
            P.review(b"[]",b"{}",lambda n:self.fail("unexpected read"))
        with self.assertRaises(ValueError):
            P.read_plan(b"bad",{"size_in_bytes":3,"digest":"sha256:wrong"},0)


if __name__ == "__main__":
    unittest.main()
