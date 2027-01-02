"""Static exact evidence and numeric-collision falsifiers; no native run."""
import json
import unittest
from tools import i3_return_v2_archived_dev_coordinate_crosscheck as R


class TestArchivedComparison(unittest.TestCase):
    def test_exact_frozen_report_and_inputs(self):
        manifest=R.strict((R.ROOT/R.MANIFEST).read_bytes(),R.MANIFEST_PIN)
        ledger=R.strict((R.ROOT/R.LEDGER).read_bytes(),R.LEDGER_PIN)
        roster=R.strict((R.ROOT/R.STUDY/"PLAN_ROSTER.json").read_bytes(),R.ROSTER_PIN)
        report=json.loads((R.ROOT/R.STUDY/"READBACK.json").read_bytes())
        self.assertEqual(len(roster),39)
        self.assertEqual(sum(r["distinct_numeric_coordinates"] for r in roster[:34]),6544)
        self.assertEqual(sum(r["distinct_numeric_coordinates"] for r in roster[34:]),3840)
        self.assertEqual(report["known_coordinate_set_sha256"],ledger["known_coordinate_set_sha256"])
        self.assertEqual(report["manifest_sha256"],R.MANIFEST_PIN)
        self.assertEqual(report["roster_sha256"],R.ROSTER_PIN)
        self.assertEqual(report["ledger_sha256"],R.LEDGER_PIN)
        self.assertEqual(report["frozen_candidate_units"],len(manifest["allocation"]["units"]))
        self.assertEqual(report["numeric_intersection"],[])
        self.assertFalse(report["current_global_history_reviewed"])
        self.assertFalse(report["package_restored"])
        self.assertEqual(report["activation"],"NOT_AUTHORIZED")

    def test_integer_precision_and_collision(self):
        candidates=[(1<<63)-1,(1<<63)-2]
        self.assertEqual(R.compare(candidates,{(1<<63)-1,1<<255}),[(1<<63)-1])
        self.assertEqual(R.compare(candidates,{1<<255}),[])

    def test_duplicate_bool_and_source_refused(self):
        for bad in ([2,2],[True,2],[1.0,2]):
            with self.assertRaises(ValueError):
                R.compare(bad,{3})
        raw=R.canonical({"units":[{"index":2,"seed":3}]})
        spec={"coordinate_fields":["index","seed"],"distinct_numeric_coordinates":2,
              "plan_sha256":R.digest(raw)}
        self.assertEqual(R.coordinates(raw,spec),{2,3})
        with self.assertRaises(ValueError):
            R.coordinates(raw+b" ",spec)


if __name__=="__main__":
    unittest.main()
