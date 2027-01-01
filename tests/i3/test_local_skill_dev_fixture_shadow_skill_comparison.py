import unittest
from dataclasses import asdict
from i3.modules.personal_perceptual_feedback_memory import PerceptualFeedbackMemory
from test_personal_perceptual_feedback_witness_draft import event
from tools.i3_local_skill_dev_fixture.shadow_skill_comparison import Shadow,step,FAVORABLE
class Test(unittest.TestCase):
    def call(self,s,m,t,**kwargs):
        f,st,q,b,_=event(m,t,**kwargs)
        return step(s,t,f,st,q,'PAID',asdict(b.work),list(kwargs.get('pos',(2,0))))
    def test_refusal_constant_analyst_only(self):
        m=PerceptualFeedbackMemory();s,r=self.call(Shadow(),m,1,measured=True)
        self.assertEqual(r['registration']['native_probability'],'3/4');self.assertEqual(r['registration']['shadow_probability'],'1/2')
        s,r=self.call(s,m,2,visible=True,pos=(1,0));o=r['outcomes'][0]
        self.assertEqual((o['native_loss'],o['shadow_loss']),('1/16','1/4'))
    def test_missing_not_loss(self):
        m=PerceptualFeedbackMemory();s,_=self.call(Shadow(),m,1,measured=True)
        s,r=self.call(s,m,2);o=r['outcomes'][0]
        self.assertIsNone(o['native_loss']);self.assertIsNone(o['shadow_loss']);self.assertIsNone(o['constant_loss'])
    def test_pre_tick_no_same_tick_feedback_leak(self):
        m=PerceptualFeedbackMemory();s=Shadow()
        # First three good settlements and fourth issued.
        for t in range(1,8):
            s,r=self.call(s,m,t,measured=t%2==1,visible=True if t%2==0 else None)
        # Fourth settlement and new registration share tick 8. Gate must
        # only see three earlier settlements, not the fourth one.
        s,r=self.call(s,m,8,measured=True,visible=True)
        self.assertEqual(r['registration']['shadow_probability'],'1/2')
        self.assertEqual(r['native_fixture']['next_tick_witness'],FAVORABLE)
        # Now next tick may use the earlier favorable witness.
        s,r=self.call(s,m,9,measured=True,visible=True)
        self.assertEqual(r['registration']['shadow_probability'],'3/4')
        self.assertEqual(r['registration']['pre_tick_witness'],FAVORABLE)
    def test_forged_shadow_probability_refused(self):
        from dataclasses import replace
        from fractions import Fraction as F
        m=PerceptualFeedbackMemory();s,_=self.call(Shadow(),m,1,measured=True)
        s=replace(s,pending=(replace(s.pending[0],shadow=F(1)),))
        with self.assertRaises(ValueError):self.call(s,m,2,visible=True)
    def test_nonduplicate_target(self):
        m=PerceptualFeedbackMemory();s,r=self.call(Shadow(),m,1,measured=True,moves=3,pos=(3,0))
        s,r=self.call(s,m,2,measured=True)
        self.assertIsNone(r['registration'])
        s,r=self.call(s,m,3,visible=True)
        self.assertEqual(len(r['outcomes']),1);self.assertEqual(r['outcomes'][0]['token'],'1:3')
if __name__=='__main__':unittest.main()
