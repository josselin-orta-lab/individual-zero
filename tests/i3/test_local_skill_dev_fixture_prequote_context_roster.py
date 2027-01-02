"""Pure supplied-context controls, no native payment, Life, or motor."""
import copy
import unittest
from tools.i3_local_skill_dev_fixture import prequote_context_roster as R
from test_local_skill_dev_fixture_planned_paid_roster import paid,nooffer,interrupted


def plan(eligible=True,witness=R.FAVORABLE):
    return {"pair":"p","occurrence":"t:3","issue_tick":25,"target_tick":26,
            "pre_state_sha256":"a"*64,"eligible":eligible,
            "prior_age_audit":{"scope":"SUPPLIED_SYNTHETIC_SETTLEMENT_AGE_AUDIT_ONLY",
                 "before_tick":25,"witness":witness,
                 "recent":[{"token":f"{t-1}:{t}","issue_tick":t-1,"settlement_tick":t,
                            "age_ticks":25-t} for t in (10,14,18,22)],
                 "oldest_age_ticks":15,"newest_age_ticks":3,
                 "age_applied_to_policy":False,"native_payment_established":False,
                 "activation":"NOT_AUTHORIZED","scientific_verdict":"NOT_ISSUED"},
            "before":{"energy":"1","vigilance":"1"},
            "quoted_work":paid()["declared_work"] if eligible else None}


def wrapped(p,row):
    return {"prequote_context_sha256":R.context_digest(p),"receipt":row}


class TestPrequoteContext(unittest.TestCase):
    def test_equal_work_and_common_context_matched(self):
        p=plan()
        r=R.review([p],[wrapped(p,paid()),wrapped(p,paid("MASKED"))])
        self.assertEqual(r["bound_planned_roster"]["synthetic_matched_occurrences"],1)
        self.assertEqual(r["unbound_arm_rows"],0)
        self.assertFalse(r["native_context_authenticity_established"])

    def test_same_arithmetic_different_prestate_not_matched(self):
        p=plan()
        other=copy.deepcopy(p)
        other["pre_state_sha256"]="b"*64
        r=R.review([p],[wrapped(p,paid()),wrapped(other,paid("MASKED"))])
        self.assertEqual(r["unbound_dispositions"],{"CONTEXT_DIGEST_DIFFERS":1})
        self.assertEqual(r["all_supplied_arithmetic"]["known_supplied_charge_subtotal"],
                         {"energy":"21/500","vigilance":"1/10"})
        self.assertEqual(r["bound_planned_roster"]["synthetic_matched_occurrences"],0)
        self.assertIsNone(r["bound_planned_roster"]["complete_planned_supplied_charge"])

    def test_eligible_does_not_force_purchase_and_ineligible_not_offer(self):
        for eligible in (False,True):
            p=plan(eligible)
            r=R.review([p],[wrapped(p,nooffer()),wrapped(p,nooffer("MASKED"))])
            self.assertEqual(r["bound_planned_roster"]["complete_planned_supplied_charge"],
                             {"energy":"0","vigilance":"0"})
            self.assertEqual(r["bound_planned_roster"]["synthetic_matched_occurrences"],0)
        p=plan(False)
        r=R.review([p],[wrapped(p,nooffer()),wrapped(p,paid("MASKED"))])
        self.assertEqual(r["unbound_dispositions"],{"SUPPLIED_INELIGIBLE_OFFER":1})

    def test_pre_funding_and_quote_mismatch_preserve_arithmetic_only(self):
        p=plan()
        other=paid("MASKED")
        other["before"]={"energy":"2","vigilance":"1"}
        other["after"]={"energy":"1979/1000","vigilance":"19/20"}
        r=R.review([p],[wrapped(p,paid()),wrapped(p,other)])
        self.assertEqual(r["unbound_dispositions"],{"SUPPLIED_PRE_FUNDING_DIFFERS":1})
        other=paid("MASKED")
        other["declared_work"]=other["actual_work"]={"cycles":1,"simulated_steps":0,
                                                   "memory_items":0,"replays":0}
        other["after"]={"energy":"49/50","vigilance":"19/20"}
        r=R.review([p],[wrapped(p,paid()),wrapped(p,other)])
        self.assertEqual(r["unbound_dispositions"],{"SUPPLIED_QUOTE_DIFFERS":1})
        self.assertEqual(r["bound_planned_roster"]["synthetic_matched_occurrences"],0)
        self.assertIsNone(r["bound_planned_roster"]["complete_planned_supplied_charge"])

    def test_budget_distinct_from_score_and_context(self):
        p=plan()
        p["before"]={"energy":"1/100","vigilance":"1"}
        refused=paid()
        refused.update(status="OFFER_UNAFFORDABLE", before=p["before"],after=p["before"].copy(),
                       actual_work=None,events=["QUOTE","REFUSE"],computed_digest=None,
                       visible_digest=None)
        r=R.review([p],[wrapped(p,refused),wrapped(p,dict(refused,arm="MASKED"))])
        self.assertEqual(r["bound_arm_rows"],2)
        self.assertEqual(r["bound_planned_roster"]["synthetic_matched_occurrences"],0)
        self.assertEqual(r["bound_planned_roster"]["complete_planned_supplied_charge"],
                         {"energy":"0","vigilance":"0"})

    def test_interruption_unresolved_even_with_bound_context(self):
        p=plan()
        r=R.review([p],[wrapped(p,paid()),wrapped(p,interrupted())])
        self.assertEqual(r["bound_arm_rows"],2)
        self.assertEqual(r["bound_planned_roster"]["unresolved_planned_charge_receipts"],1)
        self.assertIsNone(r["bound_planned_roster"]["complete_planned_supplied_charge"])

    def test_prior_same_tick_future_and_duplicate_refused(self):
        p=plan()
        for bad in (25,26):
            q=copy.deepcopy(p)
            a=q["prior_age_audit"]
            a["recent"][-1]={"token":f"24:{bad}","issue_tick":24,
                             "settlement_tick":bad,"age_ticks":25-bad}
            with self.assertRaises(ValueError):
                R.context_digest(q)
        q=copy.deepcopy(p)
        q["prior_age_audit"]["recent"][-1]=q["prior_age_audit"]["recent"][-2]
        with self.assertRaises(ValueError):
            R.context_digest(q)
        q=copy.deepcopy(p)
        q["target_bit"]=True
        with self.assertRaises(ValueError):
            R.context_digest(q)
        with self.assertRaises(ValueError):
            R.review([p],[wrapped(p,paid()),wrapped(p,paid())])


if __name__=="__main__":
    unittest.main()
