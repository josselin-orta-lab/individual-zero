"""Supplied downstream completeness controls, no native execution or effect."""
import unittest
from tools.i3_local_skill_dev_fixture import paid_downstream_roster as D
from test_local_skill_dev_fixture_prequote_context_roster import plan,wrapped
from test_local_skill_dev_fixture_planned_paid_roster import paid


def event(w,action="attendre"):
    r=w["receipt"]
    return {"pair":r["pair"],"occurrence":r["occurrence"],"arm":r["arm"],
            "receipt_sha256":D.digest(w),"status":"OBSERVED_SUPPLIED_DECISION","tick":28,
            "action":action,"body_before":dict(zip(D.CHANNELS,["90","80","70","60","50"])),
            "body_after":dict(zip(D.CHANNELS,["89","78","69","60","49"])),"step_head":"b"*64}


class TestDownstreamRoster(unittest.TestCase):
    def inputs(self):
        p=plan()
        return p,[{"context":p,"endpoint_tick":28}],[wrapped(p,paid()),wrapped(p,paid("MASKED"))]

    def test_equal_work_no_forced_later_action_or_score(self):
        _,p,w=self.inputs()
        x=D.review(p,w,[event(w[0],"se_deplacer"),event(w[1],None)])
        self.assertEqual(x["pair_dispositions"],{"MATCHED_PAID_BOTH_ENDPOINTS_SUPPLIED":1})
        self.assertFalse(x["observed_matched_pairs"][0]["same_supplied_action"])
        self.assertIsNone(x["observed_matched_pairs"][0]["masked"]["action"])
        self.assertFalse(x["motor_effect_established"])
        self.assertFalse(x["native_endpoint_authenticity_established"])

    def test_missing_is_not_zero_or_paid_pair_failure(self):
        _,p,w=self.inputs()
        x=D.review(p,w,[event(w[0])])
        self.assertEqual(x["pair_dispositions"],{"MATCHED_PAID_MISSING_ENDPOINT":1})
        self.assertEqual(x["arm_dispositions"]["MISSING_ENDPOINT_WITNESS"],1)
        self.assertEqual(x["observed_matched_pairs"],[])
        self.assertEqual(x["paid_context_summary"]["bound_planned_roster"]["synthetic_matched_occurrences"],1)

    def test_terminal_supply_not_same_as_missing_or_fake_body(self):
        _,p,w=self.inputs()
        e=event(w[1])|{"status":"END_OF_SUPPLY_BEFORE_ENDPOINT","tick":26,
                      "action":None,"body_before":None,"body_after":None}
        x=D.review(p,w,[event(w[0]),e])
        self.assertEqual(x["pair_dispositions"],{"MATCHED_PAID_TERMINAL_SUPPLY":1})
        self.assertEqual(x["arm_dispositions"]["MISSING_ENDPOINT_WITNESS"],0)
        e["body_after"]=dict.fromkeys(D.CHANNELS,"0")
        with self.assertRaises(ValueError):
            D.review(p,w,[event(w[0]),e])

    def test_context_mismatch_never_recovered_by_later_outcomes(self):
        p,planned,w=self.inputs()
        other=dict(p,pre_state_sha256="b"*64)
        w[1]=wrapped(other,paid("MASKED"))
        x=D.review(planned,w,[event(w[0]),event(w[1])])
        self.assertEqual(x["pair_dispositions"],{"NO_MATCHED_PAID_CONTEXT":1})
        self.assertEqual(x["supplied_arm_endpoints"],2)
        self.assertEqual(x["observed_matched_pairs"],[])

    def test_wrong_binding_clock_or_duplicate_refused(self):
        _,p,w=self.inputs()
        for e in (event(w[0])|{"receipt_sha256":"0"*64},
                  event(w[0])|{"tick":25},event(w[0])|{"tick":27},
                  event(w[0])|{"tick":29},event(w[0])|{"body_before":dict.fromkeys(D.CHANNELS,"101")}):
            with self.assertRaises(ValueError):
                D.review(p,w,[e])
        with self.assertRaises(ValueError):
            D.review(p,w,[event(w[0]),event(w[0])])


if __name__=="__main__":
    unittest.main()
