"""Fixed-denominator historical pair funnel; no native execution."""
import json
import unittest
from pathlib import Path
from tools import i3_frozen_four_settlement_funnel as F
from tools import i3_frozen_four_settlement_support as S

ROOT = Path(__file__).resolve().parents[2]


def pair(rows):
    return {"pair": "fixture", "block": "primary", "profile": "stable-low", "rows": rows}


def row(i, t, paid=True, external=True):
    return [i, t, i-1, S.SETTLED if paid else S.MISSING, t, external]


class TestFunnel(unittest.TestCase):
    def test_exact_frozen_report(self):
        actual = F.review((ROOT / F.SOURCE_PATH).read_bytes())
        expected = json.loads((ROOT / "docs/research/studies/i3-dev-frozen-four-settlement-funnel-20270102/FUNNEL_REPORT.json").read_bytes())
        self.assertEqual(json.loads(json.dumps(actual)), expected)
        self.assertEqual(actual["all"]["assigned_pairs"], 160)
        self.assertEqual(actual["all"]["fourth_reached_pairs"], 92)
        self.assertEqual(actual["all"]["personal_support_pairs"], 50)
        self.assertEqual(list(actual["all"]["stages"].values()), [41,27,10,0,0,32,0,50])

    def test_pin(self):
        with self.assertRaises(ValueError):
            F.review((ROOT / F.SOURCE_PATH).read_bytes() + b" ")

    def test_duplicate_and_same_tick_not_support(self):
        history = [row(3,4), row(5,6), row(9,10), row(13,14), row(14,15)]
        actual = F.pair_funnel(pair(history))
        self.assertEqual(actual["fourth_tick"], 14)
        self.assertIsNone(actual["first_later_issue"])
        self.assertEqual(actual["stage"], "four_no_later_selected")
        duplicate = [row(3,5,False), row(4,5), row(7,8), row(9,10), row(13,14)]
        self.assertEqual(F.pair_funnel(pair(duplicate))["stage"], "fewer_than_four")

    def test_no_registration_is_distinct(self):
        self.assertEqual(F.pair_funnel(pair([]))["stage"], "no_registration")
        self.assertEqual(F.pair_funnel(pair([row(3,4,False)]))["stage"], "fewer_than_four")

    def test_separate_label_families(self):
        h = [row(3,4), row(7,8), row(9,10), row(13,14)]
        self.assertEqual(F.pair_funnel(pair(h+[row(17,18,False,True)]))["stage"], "external_no_personal")
        self.assertEqual(F.pair_funnel(pair(h+[row(17,18,True,False)]))["stage"], "personal_no_external")
        self.assertEqual(F.pair_funnel(pair(h+[row(17,18,True,True)]))["stage"], "both_support")

if __name__ == "__main__":
    unittest.main()
