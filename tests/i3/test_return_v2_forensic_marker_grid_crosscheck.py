"""Fixed source subset checks and strict seed-type rejection."""
import json
import unittest
from tools import i3_return_v2_forensic_marker_grid_crosscheck as F
from tools import i3_return_v2_archived_dev_coordinate_crosscheck as R


class TestArchivedMarkerGrid(unittest.TestCase):
    def test_exact_published_subset_receipt(self):
        path=R.ROOT/F.STUDY
        roster=R.strict((path/"SOURCE_ROSTER.json").read_bytes(),F.ROSTER_PIN)
        result=json.loads((path/"READBACK.json").read_bytes())
        m=R.strict((R.ROOT/R.MANIFEST).read_bytes(),R.MANIFEST_PIN)
        self.assertEqual(len(roster),12)
        self.assertEqual(result["grid_explicit_seeds"],m["reviewed_exclusions"]["f1_grid_seeds"])
        self.assertEqual(result["marker_seeds"],176)
        self.assertEqual(result["unique_subset_seeds"],224)
        self.assertEqual(result["grid_origin_seeds"],208)
        self.assertEqual(result["grid_non_origin_explicit_seeds"],16)
        self.assertEqual(result["numeric_intersection"],[])
        self.assertTrue(result["marker_seed_subset_of_grids"])
        self.assertFalse(result["historical_full_exclusion_set_rechecked"])
        self.assertFalse(result["current_global_history_reviewed"])
        self.assertFalse(result["package_restored"])
        self.assertEqual(result["activation"],"NOT_AUTHORIZED")

    def test_explicit_types_and_no_unrelated_coordinates(self):
        self.assertEqual(list(F.explicit_seeds({"seed":5,"index":6,"x":[{"life_seed":7}]})),[5,7])
        for v in (True,1.0,"1",0):
            with self.assertRaises(ValueError):
                list(F.explicit_seeds({"seed":v}))

    def test_raw_object_pin(self):
        raw=b'{"seed":7}'
        rec={"bytes":len(raw),"sha256":R.digest(raw)}
        self.assertEqual(F.read_exact(raw,rec),{"seed":7})
        with self.assertRaises(ValueError):
            F.read_exact(raw+b" ",rec)


if __name__=="__main__":
    unittest.main()
