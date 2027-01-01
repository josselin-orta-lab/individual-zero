import copy,unittest
from dataclasses import asdict
from i3.modules.personal_perceptual_feedback_memory import PerceptualFeedbackMemory
from test_personal_perceptual_feedback_witness_draft import event
from tools.i3_local_skill_dev_fixture.supplied_skill_adapter import Adapter,advance
class Test(unittest.TestCase):
    def call(self,s,m,t,**kwargs):
        f,st,q,b,_=event(m,t,**kwargs)
        return advance(s,t,f,st,q,'PAID',asdict(b.work),list(kwargs.get('pos',(2,0))))
    def test_paid_issue_and_due(self):
        m=PerceptualFeedbackMemory();s,r=self.call(Adapter(),m,1,measured=True)
        self.assertEqual(r['registration'],'EARLIEST_PAID_TARGET_SELECTED')
        s,r=self.call(s,m,2,visible=True,pos=(1,0))
        self.assertEqual(r['selected_settlement'],'SELECTED_PERSONAL_PAID_TARGET_SETTLED')
        self.assertEqual(str(s.local.recent[0]),'-3/16')
    def test_duplicate_target_earliest_only(self):
        m=PerceptualFeedbackMemory();s,_=self.call(Adapter(),m,1,measured=True,moves=3,pos=(3,0))
        s,r=self.call(s,m,2,measured=True,moves=2,pos=(2,0))
        self.assertEqual(r['registration'],'DUPLICATE_TARGET_IGNORED_EARLIEST_SELECTED')
        s,r=self.call(s,m,3,visible=True,pos=(1,0));self.assertEqual(r['native_settled_count'],2)
        self.assertEqual(r['chosen_token'],'1:3');self.assertEqual(len(s.local.recent),1)
    def test_missing_not_loss(self):
        m=PerceptualFeedbackMemory();s,_=self.call(Adapter(),m,1,measured=True)
        s,r=self.call(s,m,2);self.assertEqual(r['local_recent'],0);self.assertIn('NO_PERSONAL_SCORE',r['selected_settlement'])
        s,r=self.call(s,m,3,visible=True);self.assertEqual(r['local_recent'],0)
    def test_malformed_paid_work_refused(self):
        m=PerceptualFeedbackMemory();s,_=self.call(Adapter(),m,1,measured=True)
        f,st,q,b,_=event(m,2,visible=True,pos=(1,0));f['process']['work_after']['memory_items']-=1
        with self.assertRaises((ValueError,TypeError)):advance(s,2,f,st,q,'PAID',asdict(b.work),[1,0])
    def test_broken_snapshot_continuity_refused(self):
        m=PerceptualFeedbackMemory();s,_=self.call(Adapter(),m,1,measured=True)
        g=PerceptualFeedbackMemory();f,st,q,b,_=event(g,2,visible=True,pos=(1,0))
        with self.assertRaises((ValueError,TypeError)):advance(s,2,f,st,q,'PAID',asdict(b.work),[1,0])
    def test_unfunded_due_never_score_even_with_paid_stamp(self):
        m=PerceptualFeedbackMemory();s,_=self.call(Adapter(),m,1,measured=True)
        s,r=self.call(s,m,2,visible=True,pos=(1,0),e=.03)
        self.assertIn('PROCESS_UNFUNDED_APPRAISAL_PAID',r['selected_settlement'])
        self.assertEqual((r['local_recent'],r['local_pending']),(0,0))
        self.assertEqual(m.observer_snapshot()['pending_count'],1)
        for t in range(3,10):s,r=self.call(s,m,t)
        s,r=self.call(s,m,10,visible=True,pos=(1,0))
        self.assertEqual((r['native_settled_count'],r['local_recent']),(0,0))
        self.assertEqual(m.observer_snapshot()['pending_count'],0)
    def test_no_processing_budget_preserves_native_debt_not_local_score(self):
        m=PerceptualFeedbackMemory();s,_=self.call(Adapter(),m,1,measured=True)
        native=m.observer_snapshot();zero={'cycles':0,'simulated_steps':0,'memory_items':0,'replays':0}
        f={'before':native,'after_decision':native,'process':None,'register':None,'mode':'PERCEPTUAL_MASKED_NO_SCORE_APPLICATION','content_applied':False}
        st={'status':'NO_PROCESSING_BUDGET','visible_bit':None,'work_before':zero,'work_after':zero}
        q={'status':'NOT_OFFERED','work_before':zero,'work_after':zero,'baseline_p':None,'used_p':None,'raw_receipt':None}
        s,r=advance(s,2,f,st,q,'UNFUNDED',zero,[1,0])
        self.assertEqual(r['selected_settlement'],'SELECTED_TARGET_DUE_NO_PERSONAL_SCORE:NOT_RUN')
        self.assertEqual(r['local_recent'],0)
        self.assertEqual(m.observer_snapshot()['pending_count'],1)
    def test_skip_not_allowed(self):
        m=PerceptualFeedbackMemory();f,st,q,b,_=event(m,2)
        with self.assertRaises((ValueError,TypeError)):advance(Adapter(),2,f,st,q,'PAID',asdict(b.work),[2,0])
if __name__=='__main__':unittest.main()
