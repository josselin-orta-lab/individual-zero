"""Complete supplied trace accounting; no actual native life."""
import unittest
from i3.modules.personal_perceptual_feedback_memory import PerceptualFeedbackMemory
from test_local_paid_skill_shadow_age_adapter import event
from tools.i3_local_skill_dev_fixture import shadow_skill_age_roster as R


class TestRoster(unittest.TestCase):
    def test_paid_missing_pending_are_separate(self):
        m = PerceptualFeedbackMemory()
        ev = (event(m,1,measured=True), event(m,2,visible=True,measured=True),
              event(m,3,measured=True))
        result = R.review(ev,3)
        self.assertEqual((result["selected"],result["settled"],result["missing_due"],
                          result["pending_at_supplied_boundary"]),(3,1,1,1))
        self.assertEqual([x["registration"]["token"] for x in result["selected_roster"]],
                         ["1:2","2:3","3:4"])
        self.assertIsNone(result["selected_roster"][1]["outcome"]["native_loss"])
        self.assertIsNone(result["selected_roster"][2]["outcome"]["actual_paid_bit"])
        self.assertFalse(result["native_terminal_established"])

    def test_strict_pre_tick_age_preserved(self):
        m = PerceptualFeedbackMemory()
        ev = tuple(event(m,t,measured=t%2==1 or t==8,
                         visible=True if t%2==0 or t==9 else None) for t in range(1,10))
        result = R.review(ev,9)
        rows = {x["registration"]["issue"]:x for x in result["selected_roster"]}
        self.assertEqual(len(rows[8]["prior_age_audit"]["recent"]),3)
        self.assertEqual(rows[8]["registration"]["shadow_probability"],"1/2")
        self.assertEqual([x["age_ticks"] for x in rows[9]["prior_age_audit"]["recent"]],
                         [7,5,3,1])
        self.assertEqual(rows[9]["outcome"]["status"],R.PENDING)

    def test_duplicates_and_empty_roster(self):
        m = PerceptualFeedbackMemory()
        ev = (event(m,1,measured=True,moves=3,pos=(3,0)),event(m,2,measured=True),
              event(m,3,visible=True,pos=(1,0)))
        result = R.review(ev,3)
        self.assertEqual(result["registered_including_duplicates"],2)
        self.assertEqual(result["registration_dispositions"][R.DUPLICATE],1)
        self.assertEqual(result["selected"],1)
        m = PerceptualFeedbackMemory()
        empty = R.review((event(m,1),),1)
        self.assertEqual(empty["selected_roster"],[])
        self.assertEqual(empty["registration_dispositions"][R.NO_PAID],1)

    def test_incomplete_or_reordered_rejected(self):
        m = PerceptualFeedbackMemory()
        ev = (event(m,1),event(m,2))
        for bad,terminal in ((ev,3),(ev[::-1],2),(ev,True),(ev,49)):
            with self.assertRaises(ValueError):
                R.review(bad,terminal)

    def test_tampered_receipt_refused(self):
        m = PerceptualFeedbackMemory()
        ev = (event(m,1,measured=True),event(m,2,visible=True,pos=(1,0)))
        ev[1][1]["process"]["work_after"]["memory_items"]-=1
        with self.assertRaises((ValueError,TypeError)):
            R.review(ev,2)


if __name__ == "__main__":
    unittest.main()
