"""Parity of registered geometry diagnostics on supplied physical chains.

The chain already checks paid receipts. This projection reads only same-tick
pre-world/relative geometry, storage, due bucket identities, and registration
receipts; not private values or truth labels. No World.step or native Life.
"""
import unittest
from unittest.mock import patch
from i3.modules.world import World
from i3.runtime.personal_perceptual_feedback_native_cold import cold_verify
from test_local_paid_skill_four_support_chain import supplied_chain, END, ISSUES, TARGETS
from test_personal_perceptual_feedback_native_chain_draft import fixture
from tools.i3_local_skill_dev_fixture import registered_geometry_roster as G
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev import paired_shadow as P

PROCESS = {"NO_DUE_DEBT_APPRAISAL_PAID": "NO_DUE",
           "DEBT_PROCESSED_MASKED": "PROCESSED",
           "PROCESS_UNFUNDED_APPRAISAL_PAID": "PROCESS_UNFUNDED"}


def project(w, trace):
    ticks = []
    reg = []
    origin = w["context"]["origin_world"]
    for i, (t, row) in enumerate(zip(trace, w["rows"], strict=True), 1):
        assert i == t["t"] == row["t"]
        rel = [a-b for a,b in zip(row["pre_world_pos"], origin, strict=True)]
        assert rel == row["relative_position"]
        d = sum(abs(x) for x in rel)
        q = t["info"]["dev_personal_perceptual_feedback"]
        p = q["feedback"]["process"]
        r = q["feedback"]["register"]
        ids = []
        if p is None:
            status = "NO_PROCESSING_BUDGET"
            assert q["storage"]["status"] == status
        else:
            status = PROCESS[p["status"]]
            assert p["tick"] == i
            if status == "PROCESSED":
                # Read identities from the predecision pending bucket, not
                # from eventual settled labels or the selected result.
                due = q["feedback"]["before"]["buckets"][i % 8]
                assert due[0] == p["deadline"] == i and p["expired"] == 0
                ids = [x[0] for x in due[1]]
                assert len(ids) == p["count"] and all(x[1] == i for x in due[1])
        ticks.append({"tick": i, "distance": d, "storage": q["storage"]["status"],
                      "processing": status, "processed_issues": ids})
        if r and r["status"] == "PERCEPTUAL_DEBT_STORED_MASKED":
            assert r["tick"] == i and r["debt"][:2] == [i, r["perceptual_target"]]
            reg.append({"issue": i, "target": r["perceptual_target"], "arrival": r["arrival_target"]})
    return ticks, reg


def checked(w, trace, heads):
    horizon = len(trace)
    proof = cold_verify(w, w["context"], trace, heads, END, "censored", horizon)
    old = P.replay(w, w["context"], trace, heads, END, "censored", horizon)
    ticks, reg = project(w, trace)
    result = G.review(ticks, reg, horizon, 48)
    assert result["registered_including_duplicates"] == proof["feedback_registered"] == old["registered"]
    assert result["duplicate_registered"] == old["duplicates"]
    assert result["earliest_selected"] == len(old["selected"])
    selected = [r for r in result["registered_roster"] if r["earliest_registered_target"]]
    for a,b in zip(selected, old["selected"], strict=True):
        assert a["issue"] == b["issue"] and a["target"] == b["target"]
        assert a["planned_arrival_tick"]["storage"] is None if a["arrival"]>horizon else True
        assert (a["disposition"] == "NOMINAL_PAID_STAMP_PROCESSED") == (b["personal_bit"] is not None)
    return result


class RegisteredGeometryChainParity(unittest.TestCase):
    def test_five_registered_opportunities_and_no_label_leak(self):
        w,t,h,_,_ = supplied_chain()
        a = checked(w,t,h)
        x,y,z,_,_ = supplied_chain(TARGETS[:4])
        b = checked(x,y,z)
        self.assertEqual(a,b)
        self.assertEqual(a["dispositions_all_registered"], {"NOMINAL_PAID_STAMP_PROCESSED": 5})
        self.assertEqual([r["issue"] for r in a["registered_roster"]], list(ISSUES))
        self.assertEqual([r["target"] for r in a["registered_roster"]], list(TARGETS))
        self.assertTrue(all(r["nominal"]["distance"] == 1 for r in a["registered_roster"]))
        self.assertFalse(a["native_receipt_established"])
        self.assertFalse(a["score_or_gate_changed"])

    def test_external_observer_disabled_same_diagnostic(self):
        w,t,h,_,_ = supplied_chain()
        x,y,z,_,_ = supplied_chain(external=False)
        self.assertEqual(checked(w,t,h), checked(x,y,z))

    def test_terminal_pending_is_not_paid_or_dry(self):
        w,t,h,_,_ = supplied_chain(horizon=25)
        a = checked(w,t,h)
        self.assertEqual(a["dispositions_all_registered"],
                         {"NOMINAL_PAID_STAMP_PROCESSED": 4,
                          "NOMINAL_BEYOND_SUPPLIED_TERMINAL": 1})
        r = a["registered_roster"][-1]
        self.assertEqual(r["target"], 26)
        self.assertIsNone(r["nominal"]["storage"])
        self.assertIsNone(r["nominal"]["same_tick_registration"])
        self.assertEqual(a["unobserved_role_ticks"], [26,27])
        self.assertEqual(a["outside_design_role_ticks"], [])

    def test_older_empty_rich_and_unfunded_supply(self):
        for kw, count in (({},0), ({"rich": True},1), ({"unfunded": True},0)):
            with self.subTest(kw=kw):
                with patch.object(World, "step", side_effect=AssertionError("not a native motor")):
                    w,t,h,_,_ = fixture(external=True, **kw)
                a = checked(w,t,h)
                self.assertEqual(a["registered_including_duplicates"], count)
                self.assertEqual(sum(r["ticks"] for r in a["role_cells"]), len(t))


if __name__ == "__main__":
    unittest.main()
