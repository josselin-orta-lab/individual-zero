"""Falsifiers for supplied geometry/registration roles, never a native run."""
import copy
import unittest
from tools.i3_local_skill_dev_fixture import registered_geometry_roster as G


def fixture():
    # 1 and 2 register toward the same nominal 4; 4 is also a new issue
    # because still outside. 6 settles 4's debt adjacent. 7 issues beyond supply.
    reg = [{"issue": 1, "target": 4, "arrival": 5},
           {"issue": 2, "target": 4, "arrival": 5},
           {"issue": 4, "target": 6, "arrival": 7},
           {"issue": 7, "target": 9, "arrival": 10}]
    ticks = []
    for t, d, storage, p, ids in [
        (1, 4, "NO_VISIBLE_OBSERVATION", "NO_DUE", []),
        (2, 3, "NO_VISIBLE_OBSERVATION", "NO_DUE", []),
        (3, 2, "NO_VISIBLE_OBSERVATION", "NO_DUE", []),
        (4, 3, "NO_VISIBLE_OBSERVATION", "PROCESSED", [1, 2]),
        (5, 2, "NO_VISIBLE_OBSERVATION", "NO_DUE", []),
        (6, 1, "STAMP_STORED", "PROCESSED", [4]),
        (7, 3, "NO_VISIBLE_OBSERVATION", "NO_DUE", [])]:
        ticks.append({"tick": t, "distance": d, "storage": storage,
                      "processing": p, "processed_issues": ids})
    return ticks, reg


class RegisteredGeometryRosterTests(unittest.TestCase):
    def test_duplicates_overlap_and_terminal_coordinates(self):
        ticks, reg = fixture()
        r = G.review(ticks, reg, 7, 10)
        self.assertEqual((r["observed_ticks"], r["registered_including_duplicates"],
                          r["earliest_selected"], r["duplicate_registered"]), (7, 4, 3, 1))
        self.assertEqual(r["dispositions_all_registered"]["NOMINAL_OUTSIDE_WITH_SAME_TICK_REGISTRATION"], 2)
        self.assertEqual(r["dispositions_earliest_selected"]["NOMINAL_OUTSIDE_WITH_SAME_TICK_REGISTRATION"], 1)
        self.assertEqual(r["unobserved_role_ticks"], [9, 10])
        self.assertEqual(r["outside_design_role_ticks"], [])
        self.assertEqual(sum(c["ticks"] for c in r["role_cells"]), 7)
        self.assertFalse(r["score_or_gate_changed"])
        self.assertFalse(r["actual_arrival_established"])
        self.assertIsNone(r["registered_roster"][-1]["nominal"]["distance"])

    def test_paid_stamp_and_unfunded_processing_separate(self):
        ticks, reg = fixture()
        ticks[5]["processing"] = "PROCESS_UNFUNDED"
        ticks[5]["processed_issues"] = []
        r = G.review(ticks, reg, 7, 10)
        self.assertEqual(r["registered_roster"][2]["disposition"], "NOMINAL_DUE_PROCESS_UNFUNDED")
        self.assertEqual(r["registered_roster"][2]["nominal"]["storage"], "STAMP_STORED")
        ticks[5].update(storage="NO_PROCESSING_BUDGET", processing="NO_PROCESSING_BUDGET")
        r = G.review(ticks, reg, 7, 10)
        self.assertEqual(r["registered_roster"][2]["disposition"], "NOMINAL_NO_PROCESSING_BUDGET")
        ticks[5].update(storage="STAMP_UNFUNDED", processing="PROCESSED", processed_issues=[4])
        r = G.review(ticks, reg, 7, 10)
        self.assertEqual(r["registered_roster"][2]["disposition"], "NOMINAL_VISIBLE_STAMP_UNFUNDED")

    def test_no_new_query_is_not_inferred_from_unobserved_tick(self):
        ticks, reg = fixture()
        r = G.review(ticks, reg, 7, 8)
        row = r["registered_roster"][-1]
        self.assertIsNone(row["nominal"]["same_tick_registration"])
        self.assertIsNone(row["planned_arrival_tick"]["storage"])
        self.assertEqual(row["disposition"], "NOMINAL_BEYOND_SUPPLIED_TERMINAL")
        self.assertFalse(row["nominal"]["within_design_horizon"])
        self.assertEqual(r["outside_design_role_ticks"], [9, 10])

    def test_unrelated_outside_due_is_distinct(self):
        ticks, reg = fixture()
        ticks[5]["distance"] = 2
        ticks[5]["storage"] = "NO_VISIBLE_OBSERVATION"
        r = G.review(ticks, reg, 7, 10)
        self.assertEqual(r["registered_roster"][2]["disposition"], "NOMINAL_OUTSIDE_WITHOUT_SAME_TICK_REGISTRATION")

    def test_false_visible_stamp_and_wrong_route_refused(self):
        ticks, reg = fixture()
        ticks[3]["storage"] = "STAMP_STORED"
        with self.assertRaisesRegex(ValueError, "visible stamp outside"):
            G.review(ticks, reg, 7, 10)
        ticks, reg = fixture()
        reg[2].update(target=5, arrival=6)
        with self.assertRaisesRegex(ValueError, "shortest-route geometry"):
            G.review(ticks, reg, 7, 10)

    def test_unfunded_registration_refused(self):
        ticks, reg = fixture()
        ticks[0].update(storage="NO_PROCESSING_BUDGET", processing="NO_PROCESSING_BUDGET")
        with self.assertRaisesRegex(ValueError, "eligible storage/budget"):
            G.review(ticks, reg, 7, 10)

    def test_missing_duplicate_or_late_processing_refused(self):
        ticks, reg = fixture()
        ticks[3]["processed_issues"] = [1]
        with self.assertRaisesRegex(ValueError, "complete exact due-bucket"):
            G.review(ticks, reg, 7, 10)
        ticks, reg = fixture()
        reg.insert(2, copy.deepcopy(reg[1]))
        with self.assertRaisesRegex(ValueError, "strict unique"):
            G.review(ticks, reg, 7, 10)
        ticks, reg = fixture()
        ticks[3].update(processed_issues=[], processing="NO_DUE")
        with self.assertRaisesRegex(ValueError, "silently omitted"):
            G.review(ticks, reg, 7, 10)

    def test_labels_and_missing_trace_rejected(self):
        ticks, reg = fixture()
        ticks[5]["bit"] = False
        with self.assertRaisesRegex(ValueError, "exact supplied occurrence"):
            G.review(ticks, reg, 7, 10)
        ticks, reg = fixture()
        with self.assertRaisesRegex(ValueError, "complete bounded"):
            G.review(ticks[:-1], reg, 7, 10)


if __name__ == "__main__":
    unittest.main()
