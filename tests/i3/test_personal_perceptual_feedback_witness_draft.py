"""Supplied-event and actual Mind supplied-capture checks; no Life."""
import copy,unittest
from dataclasses import asdict
from i3.modules.body import BodyLaws,CognitiveBudget,CognitiveWork,debit_cognition
from i3.modules.genome import midpoint
from i3.modules.personal_perceptual_feedback_memory import PerceptualFeedbackMemory
from i3.runtime.personal_perceptual_feedback_memory_witness import verify_step,MODE
from i3.modules.personal_perceptual_feedback_dev_mind import PersonalPerceptualFeedbackDevMind
from test_personal_perceptual_feedback_memory_draft import budget,q,storage
def blank(b):
    w=asdict(b.work);return {'status':'NOT_OFFERED','work_before':w,'work_after':w,'baseline_p':None,'used_p':None,'raw_receipt':None}
def event(m,t,visible=None,measured=False,moves=2,pos=(2,0),e=100.0):
    b=budget(e);s=storage(b,visible);before=m.observer_snapshot();p=m.process_due(b,lambda:t-1,lambda:s)
    qq=q(b,moves) if measured else blank(b)
    r=m.register_perceptual_query(b,qq['status'],lambda:t-1,lambda:qq,lambda:pos) if measured else None
    f={'before':before,'after_decision':m.observer_snapshot(),'process':p,'register':r,'mode':MODE,'content_applied':False}
    v=verify_step(f,s,qq,'PAID',asdict(b.work),t,list(pos))
    return f,s,qq,b,v
class Tests(unittest.TestCase):
    def test_exact_early_score(self):
        m=PerceptualFeedbackMemory();f,s,q0,b,v=event(m,1,measured=True);self.assertEqual(v['stored'],1)
        self.assertEqual(f['register']['arrival_target'],3);self.assertEqual(f['register']['perceptual_target'],2)
        f,s,q0,b,v=event(m,2,visible=True,pos=(1,0));self.assertEqual(v['settled'],1)
        self.assertEqual(f['process']['settled'],[[1,2,3,4,True,1,16]])
    def test_missing_and_late_no_score(self):
        m=PerceptualFeedbackMemory();event(m,1,measured=True);f,*_,v=event(m,2);self.assertEqual(f['process']['missing'],1);self.assertEqual(v['settled'],0)
        f,*_,v=event(m,3,visible=True,pos=(0,0));self.assertEqual(v['settled'],0)
    def test_nonshortest_and_offset(self):
        m=PerceptualFeedbackMemory();f,*_,v=event(m,1,measured=True,moves=3,pos=(2,0));self.assertEqual(f['register']['status'],'NOT_UNSEEN_SHORTEST_ROUTE_APPRAISAL_PAID');self.assertEqual(v['stored'],0)
        f,*_,v=event(m,2,measured=True,moves=10,pos=(10,0));self.assertEqual(f['register']['status'],'PERCEPTUAL_OFFSET_OUTSIDE_BUCKET_BOUND_APPRAISAL_PAID')
    def test_tamper(self):
        m=PerceptualFeedbackMemory();f,s,qq,b,v=event(m,1,measured=True)
        for k in ('relative_position','arrival_target','perceptual_target','debt','work_after','scope','mask','state','external_position'):
            a=copy.deepcopy(f);pos=[2,0]
            if k=='relative_position':a['register'][k]=[1,1]
            elif k=='arrival_target':a['register'][k]+=1
            elif k=='perceptual_target':a['register'][k]+=1
            elif k=='debt':a['register']['debt'][1]+=1
            elif k=='work_after':a['register']['work_after']['cycles']-=1
            elif k=='scope':a['register']['scope']='arrival'
            elif k=='mask':a['content_applied']=True
            elif k=='state':a['after_decision']['score_cursor']=2
            else:pos=[1,1]
            with self.subTest(k=k),self.assertRaises((ValueError,TypeError)):verify_step(a,s,qq,'PAID',asdict(b.work),1,pos)
    def test_actual_mind_supplied_capture(self):
        m=PersonalPerceptualFeedbackDevMind(midpoint(),123,observer_decision_diagnostics=True,observer_full_competition=True)
        for i in range(8):
            m._temporal_memory.store_visible(budget(),i<6);m.after_temporal_body_settlement()
        m.after_temporal_body_settlement();m.pos=(2,0);m.map={(0,0):(True,()),(1,0):(False,()),(2,0):(False,())};m.hist={(0,0):[8,.5,{}],(1,0):[1,0.,{}],(2,0):[1,0.,{}]}
        def decideat(t,body,here):
            b=CognitiveBudget(body,BodyLaws());pos=list(m.pos);cap={'body':body,'inventory':(),'here':(here,()),'neighbors':((False,()),(False,()),(False,()),(False,()))}
            a,p,w,info=m.decide(cap,b);r=info['dev_personal_perceptual_feedback'];v=verify_step(r['feedback'],r['storage'],r['query'],r['refresh'],r['total_work'],t,pos)
            self.assertEqual(w,b.work);self.assertEqual(b.remaining,debit_cognition(b.body,b.laws,b.work)[0]);m.after_temporal_body_settlement();return r,v
        r,v=decideat(10,(100.,100.,15.,100.,100.),False)
        self.assertEqual(r['query']['status'],'MEASURED');self.assertEqual(r['query']['raw_receipt']['planned_moves'],2);self.assertEqual(r['query']['used_p'],r['query']['baseline_p'])
        self.assertFalse(r['branch_mix']['content_applied']);self.assertEqual(v['stored'],1);self.assertEqual(r['feedback']['register']['debt'][:2],[10,11])
        m.pos=(1,0);r,v=decideat(11,(100.,100.,100.,100.,100.),True)
        self.assertEqual(r['storage']['status'],'STAMP_STORED');self.assertEqual(v['settled'],1);self.assertEqual(r['feedback']['process']['settled'][0][:2],[10,11])
    def test_unfunded_mind(self):
        m=PersonalPerceptualFeedbackDevMind(midpoint(),123);body=(0.,65.,45.,95.,0.);b=CognitiveBudget(body,BodyLaws())
        cap={'body':body,'inventory':(),'here':(True,()),'neighbors':((False,()),(False,()),(False,()),(False,()))}
        a,p,w,info=m.decide(cap,b);r=info['dev_personal_perceptual_feedback']
        self.assertEqual(r['refresh'],'UNFUNDED');self.assertEqual(w,CognitiveWork());self.assertEqual(verify_step(r['feedback'],r['storage'],r['query'],r['refresh'],r['total_work'],1,[0,0])['stored'],0)
if __name__=='__main__':unittest.main()
