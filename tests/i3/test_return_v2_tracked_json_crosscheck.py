"""Static source receipt checks; no native engine or archived Git access."""
import json
from pathlib import Path
import unittest
from tools import i3_return_v2_tracked_json_crosscheck as R

ROOT = Path(__file__).resolve().parents[2]
STUDY = ROOT / "docs/research/studies/i3-return-v2-tracked-json-crosscheck-20270102"


class TestTrackedJsonCrosscheck(unittest.TestCase):
    def test_exact_published_receipt(self):
        raw=(STUDY/"SOURCE_ROSTER.json").read_bytes()
        self.assertEqual(R.digest(raw),"ac58f25aa6e2c5ded06eb920838ca4636e43d68f31448dfc0fee2feb73498ae0")
        roster=R.strict(raw)
        result=R.strict((STUDY/"READBACK.json").read_bytes())
        self.assertEqual(R.digest(R.canonical(roster)),result["source_roster_sha256"])
        self.assertEqual(len(roster),136)
        self.assertEqual(len({r["path"] for r in roster}),136)
        self.assertEqual(sum(r["path"].startswith("src/i3/docs/") for r in roster),115)
        self.assertEqual(sum(r["path"].startswith("docs/research/") for r in roster),21)
        self.assertEqual(sum(r["life_seed_occurrences"]>0 for r in roster),29)
        self.assertEqual(sum(r["life_seed_occurrences"] for r in roster),1350)
        self.assertEqual(result["distinct_life_seeds"],132)
        self.assertEqual(result["sorted_life_seed_sha256"],R.SEED_PIN)
        self.assertEqual(result["numeric_intersection"],[])
        for flag in ("original_scope_exactly_recovered","global_freshness_established",
                     "full_exclusion_set_rechecked","package_restored"):
            self.assertFalse(result[flag])
        self.assertEqual(result["activation"],"NOT_AUTHORIZED")

    def test_only_exact_explicit_life_seed(self):
        self.assertEqual(list(R.explicit_life_seeds({"seed":1,"birth_index":2,
                         "nested":[{"life_seed":3}],"world_seed":4})),[3])
        for value in (True, 1.0, "1", 0, None):
            with self.assertRaises(ValueError):
                list(R.explicit_life_seeds({"life_seed":value}))

    def test_fail_closed_duplicate_and_tree(self):
        for raw in (b'{"life_seed":1,"life_seed":2}', b'{"a":NaN}'):
            with self.assertRaises(ValueError):
                R.strict(raw)
        with self.assertRaises(ValueError):
            R.tree_json(lambda *args: b"",R.BASELINES[0])
        with self.assertRaises(ValueError):
            R.review(lambda *args: self.fail("unexpected read"),b"{}")


if __name__ == "__main__":
    unittest.main()
