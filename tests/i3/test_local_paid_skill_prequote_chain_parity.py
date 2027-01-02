"""Bind the synthetic pre-quote context to a checked supplied receipt chain.

The quoted work and funding in these tests are a separate hypothetical paid
content fixture. They are NOT the earlier chain's native costs or admission.
No action, offer, or native policy is produced by these checks.
"""
from copy import deepcopy
import unittest

from test_local_paid_skill_four_support_chain import checked, TARGETS
from test_local_skill_dev_fixture_prequote_context_roster import plan,wrapped
from test_local_skill_dev_fixture_planned_paid_roster import paid,nooffer
from tools.i3_local_skill_dev_fixture import prequote_context_roster as R


def context(dry_due=(),horizon=28,external=True,eligible=True):
    witness,_,_,report=checked(dry_due,horizon,external)
    row=report["selected_roster"][-1]
    issue=row["registration"]["issue"]
    target=row["registration"]["target"]
    assert issue==25 and target==26 and witness["rows"][issue-1]["t"]==issue
    p=plan(eligible)
    p.update(occurrence=row["registration"]["token"],issue_tick=issue,target_tick=target,
             pre_state_sha256=witness["rows"][issue-1]["pre_native_state_sha256"],
             prior_age_audit=deepcopy(row["prior_age_audit"]))
    return p


def arm(p,name="VISIBLE",offered=True):
    # Independently supplied hypothetical receipt, not taken from the chain.
    rec=paid(name,p["occurrence"]) if offered else nooffer(name)|{"occurrence":p["occurrence"]}
    return wrapped(p,rec)


class TestPrequoteChainParity(unittest.TestCase):
    def test_future_and_observer_and_boundary_do_not_change_context(self):
        wet=context()
        other=(context((26,)),context(external=False),context(horizon=25))
        for p in other:
            self.assertEqual(p,wet)
            self.assertEqual(R.context_digest(p),R.context_digest(wet))
        self.assertEqual(wet["prior_age_audit"]["witness"],R.FAVORABLE)
        self.assertEqual([x["age_ticks"] for x in wet["prior_age_audit"]["recent"]],
                         [15,11,7,3])
        # Hypothetical equal-work content receipts, not proof either arm ran.
        r=R.review([wet],[arm(wet),arm(other[0],"MASKED")])
        self.assertEqual(r["bound_planned_roster"]["synthetic_matched_occurrences"],1)
        self.assertFalse(r["native_context_authenticity_established"])

    def test_equal_ages_and_arithmetic_do_not_erase_different_prior_history(self):
        wet=context()
        dry=context(TARGETS[:4])
        self.assertEqual(wet["prior_age_audit"]["recent"],dry["prior_age_audit"]["recent"])
        self.assertEqual(dry["prior_age_audit"]["witness"],R.REFUSE)
        self.assertNotEqual(wet["pre_state_sha256"],dry["pre_state_sha256"])
        self.assertNotEqual(R.context_digest(wet),R.context_digest(dry))
        r=R.review([wet],[arm(wet),arm(dry,"MASKED")])
        self.assertEqual(r["unbound_dispositions"],{"CONTEXT_DIGEST_DIFFERS":1})
        self.assertEqual(r["all_supplied_arithmetic"]["known_supplied_charge_subtotal"],
                         {"energy":"21/500","vigilance":"1/10"})
        self.assertEqual(r["bound_planned_roster"]["synthetic_matched_occurrences"],0)
        self.assertIsNone(r["bound_planned_roster"]["complete_planned_supplied_charge"])

    def test_favorable_history_does_not_authorize_an_offer(self):
        p=context(eligible=False)
        self.assertEqual(p["prior_age_audit"]["witness"],R.FAVORABLE)
        r=R.review([p],[arm(p,offered=False),arm(p,"MASKED",offered=False)])
        self.assertEqual(r["bound_planned_roster"]["synthetic_matched_occurrences"],0)
        self.assertEqual(r["bound_planned_roster"]["complete_planned_supplied_charge"],
                         {"energy":"0","vigilance":"0"})
        self.assertEqual(r["activation"],"NOT_AUTHORIZED")


if __name__=="__main__":
    unittest.main()
