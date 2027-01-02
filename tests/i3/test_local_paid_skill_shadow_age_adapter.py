"""Verify the age readback on actual supplied-feedback fixtures, no Life."""
from dataclasses import asdict,replace
import unittest
from i3.modules.personal_perceptual_feedback_memory import PerceptualFeedbackMemory
from i3.runtime.personal_perceptual_feedback_memory_witness import MODE
from test_personal_perceptual_feedback_memory_draft import budget,q,storage
from tools.i3_local_skill_dev_fixture import shadow_skill_comparison as C
from tools.i3_local_skill_dev_fixture import shadow_skill_age_adapter as A


def event(m,t,visible=None,measured=False,moves=2,pos=(2,0),e=100.0):
    b=budget(e);s=storage(b,visible);before=m.observer_snapshot()
    p=m.process_due(b,lambda:t-1,lambda:s)
    w=asdict(b.work)
    qq=q(b,moves) if measured else {"status":"NOT_OFFERED","work_before":w,"work_after":w,
                                    "baseline_p":None,"used_p":None,"raw_receipt":None}
    r=m.register_perceptual_query(b,qq["status"],lambda:t-1,lambda:qq,lambda:pos) if measured else None
    f={"before":before,"after_decision":m.observer_snapshot(),"process":p,"register":r,
       "mode":MODE,"content_applied":False}
    return (t,f,s,qq,"PAID",asdict(b.work),list(pos))


class AgeShadow(unittest.TestCase):
    def test_existing_output_parity_and_no_same_tick_leak(self):
        m=PerceptualFeedbackMemory()
        a=A.AgeShadow();old=C.Shadow()
        for t in range(1,10):
            args=event(m,t,measured=t%2==1 or t==8,visible=True if t%2==0 or t==9 else None)
            old,control=C.step(old,*args)
            a,r=A.step(a,*args)
            self.assertEqual(a.shadow,old)
            self.assertEqual(r["unchanged_shadow_fixture"],control)
            self.assertFalse(r["native_payment_established"])
            if t==8:
                self.assertEqual(len(r["prior_age_audit"]["recent"]),3)
                self.assertEqual(control["registration"]["shadow_probability"],"1/2")
                self.assertEqual(len(a.recent),4)
            if t==9:
                self.assertEqual([x["age_ticks"] for x in r["prior_age_audit"]["recent"]],[7,5,3,1])
                self.assertEqual(control["registration"]["shadow_probability"],"3/4")

    def test_duplicate_target_keeps_one_age_identity(self):
        m=PerceptualFeedbackMemory();a=A.AgeShadow()
        a,_=A.step(a,*event(m,1,measured=True,moves=3,pos=(3,0)))
        a,_=A.step(a,*event(m,2,measured=True))
        a,r=A.step(a,*event(m,3,visible=True,pos=(1,0)))
        self.assertEqual(r["unchanged_shadow_fixture"]["native_fixture"]["native_settled_count"],2)
        self.assertEqual([x.token for x in a.recent],["1:3"])

    def test_missing_and_unfunded_no_age(self):
        for kwargs in ({},{"visible":True,"pos":(1,0),"e":.03}):
            m=PerceptualFeedbackMemory();a=A.AgeShadow()
            a,_=A.step(a,*event(m,1,measured=True))
            a,r=A.step(a,*event(m,2,**kwargs))
            self.assertEqual(a.recent,())
            self.assertIsNone(r["prior_age_audit"]["oldest_age_ticks"])
            self.assertIsNone(r["unchanged_shadow_fixture"]["outcomes"][0]["native_loss"])

    def test_corrupt_work_rejected_and_previous_state_intact(self):
        m=PerceptualFeedbackMemory();a=A.AgeShadow()
        a,_=A.step(a,*event(m,1,measured=True))
        args=event(m,2,visible=True,pos=(1,0))
        args[1]["process"]["work_after"]["memory_items"]-=1
        with self.assertRaises((ValueError,TypeError)):
            A.step(a,*args)
        self.assertEqual(a.recent,())
        self.assertEqual(a.shadow.adapter.local.clock,1)

    def test_tampered_age_state_refused(self):
        m=PerceptualFeedbackMemory();a=A.AgeShadow()
        a,_=A.step(a,*event(m,1,measured=True))
        a,_=A.step(a,*event(m,2,visible=True,pos=(1,0)))
        a=replace(a,recent=(replace(a.recent[0],token="forged"),))
        with self.assertRaises(ValueError):
            A.step(a,*event(m,3))


if __name__=="__main__":
    unittest.main()
