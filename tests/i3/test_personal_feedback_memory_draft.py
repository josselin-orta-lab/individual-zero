"""Supplied-event software fixtures only; no native admission or motor run."""
import copy,unittest
from dataclasses import asdict
from i3.modules.body import BodyLaws,CognitiveBudget,CognitiveWork,E,V,debit_cognition
from i3.modules.genome import midpoint
from i3.modules.personal_feedback_memory import PersonalFeedbackMemory,ELIGIBILITY,WRITE_APPRAISAL,WRITE,bucket_work
from i3.modules.personal_feedback_dev_mind import PersonalFeedbackDevMind
from i3.runtime.personal_feedback_memory_witness import verify_step,initial

LAWS=BodyLaws()
def budget(e=100.,v=100.):
    b=[100.]*5;b[E]=e;b[V]=v;return CognitiveBudget(tuple(b),LAWS)
def query(b,*,m=2,n=2,w=2):
    a=asdict(b.work);b.spend(CognitiveWork(cycles=12,memory_items=13));z=asdict(b.work)
    return dict(status='MEASURED',work_before=a,work_after=z,baseline_p=.5,used_p=.5,raw_receipt=dict(elapsed_gap=1,planned_moves=m,arrival_gap=1+m,support=n,wet=w,empirical_p=w/n if n>=2 else None,beta11_p=(w+1)/(n+2) if n>=2 else None,slots_inspected=8))
def storage(b,visible=None):
    a=asdict(b.work)
    if visible is not None:b.spend(CognitiveWork(cycles=1,memory_items=5))
    return dict(status='STAMP_STORED' if visible is not None else 'NO_VISIBLE_OBSERVATION',visible_bit=visible,work_before=a,work_after=asdict(b.work))
def blank_query(b):
    w=asdict(b.work);return dict(status='NOT_OFFERED',work_before=w,work_after=w,baseline_p=None,used_p=None,raw_receipt=None)
def witness(m,before,p,r):
    return dict(before=before,after_decision=m.observer_snapshot(),process=p,register=r,mode='MASKED_NO_SCORE_APPLICATION',content_applied=False)
def event(m,t,visible=None,measured=False,moves=2,n=2,w=2):
    b=budget();s=storage(b,visible);before=m.observer_snapshot();p=m.process_due(b,lambda:t-1,lambda:s)
    q=query(b,m=moves,n=n,w=w) if measured else blank_query(b)
    r=m.register_query(b,q['status'],lambda:t-1,lambda:q) if measured else None
    f=witness(m,before,p,r);z=verify_step(f,s,q,'PAID',asdict(b.work),t)
    return f,s,q,b,z
class FeedbackDraft(unittest.TestCase):
    def test_paid_exact_return_and_arithmetic(self):
        m=PersonalFeedbackMemory();f,s,q,b,z=event(m,1,measured=True);self.assertEqual(z['stored'],1)
        event(m,2);f,s,q,b,z=event(m,3,visible=True);self.assertEqual(z['settled'],1);self.assertEqual(f['process']['settled'],[[1,3,3,4,True,1,16]])
        self.assertEqual(b.remaining,debit_cognition(b.body,b.laws,b.work)[0])
    def test_missing_not_error(self):
        m=PersonalFeedbackMemory();event(m,1,measured=True);event(m,2);f,s,q,b,z=event(m,3)
        self.assertEqual((f['process']['missing'],z['settled']),(1,0));self.assertEqual(m.observer_snapshot(),initial())
    def test_unfunded_no_read_and_late_expiration(self):
        m=PersonalFeedbackMemory();event(m,1,measured=True);event(m,2);b=budget(0,100);old=m.observer_snapshot()
        r=m.process_due(b,lambda:self.fail('unfunded pulse'),lambda:self.fail('unfunded storage'));self.assertEqual(r['status'],'PROCESS_APPRAISAL_UNFUNDED');self.assertEqual(m.observer_snapshot(),old)
        event(m,4);f,_,_,_,z=event(m,11,visible=True);self.assertEqual(f['process']['expired'],1);self.assertEqual(z['settled'],0)
    def test_bucket_quote_no_unfunded_content(self):
        m=PersonalFeedbackMemory();event(m,1,measured=True);b=budget(.0002,100);old=m.observer_snapshot();s=storage(b)
        r=m.process_due(b,lambda:2,lambda:self.fail('unfunded content'));self.assertEqual(r['status'],'PROCESS_UNFUNDED_APPRAISAL_PAID');self.assertEqual(m.observer_snapshot(),old);self.assertEqual(b.work,ELIGIBILITY)
    def test_no_query_no_work_and_insufficient_support(self):
        m=PersonalFeedbackMemory();b=budget();r=m.register_query(b,'NOT_OFFERED',lambda:self.fail('unpaid pulse'),lambda:self.fail('unpaid query'));self.assertEqual(b.work,CognitiveWork())
        f,_,_,_,z=event(m,1,measured=True,n=1,w=1);self.assertEqual(f['register']['status'],'INSUFFICIENT_SUPPORT_APPRAISAL_PAID');self.assertEqual(z['stored'],0)
    def test_collision_and_offset_rejected(self):
        m=PersonalFeedbackMemory();event(m,1,measured=True);f,_,_,_,_=event(m,4,measured=True,moves=7);self.assertEqual(f['register']['status'],'OCCUPIED_OTHER_DEADLINE_APPRAISAL_PAID')
        m=PersonalFeedbackMemory();f,_,_,_,_=event(m,1,measured=True,moves=9);self.assertEqual(f['register']['status'],'OFFSET_OUTSIDE_BUCKET_BOUND_APPRAISAL_PAID')
    def test_future_oracle_not_accepted(self):
        m=PersonalFeedbackMemory();event(m,1,measured=True);b=budget();s=storage(b,True);s['future_truth']=True
        with self.assertRaises(ValueError):m.process_due(b,lambda:2,lambda:s)
    def test_paid_callback_must_not_change_allowance(self):
        m=PersonalFeedbackMemory();b=budget();q=query(b)
        def bad():
            b.spend(CognitiveWork(cycles=1));return q
        with self.assertRaises(ValueError):m.register_query(b,'MEASURED',lambda:0,bad)
        self.assertEqual(m.observer_snapshot(),initial())
        m=PersonalFeedbackMemory();event(m,1,measured=True);b=budget();s=storage(b,True);old=m.observer_snapshot()
        def bad_storage():
            b.spend(CognitiveWork(cycles=1));return s
        with self.assertRaises(ValueError):m.process_due(b,lambda:2,bad_storage)
        self.assertEqual(m.observer_snapshot(),old)
    def test_tampered_witness(self):
        m=PersonalFeedbackMemory();event(m,1,measured=True);f,s,q,b,_=event(m,3,visible=True)
        for key in ('score','work','target','mask','storage','state'):
            a,ss,qq=copy.deepcopy(f),copy.deepcopy(s),copy.deepcopy(q)
            if key=='score':a['process']['settled'][0][-1]=99
            elif key=='work':a['process']['work_after']['cycles']-=1
            elif key=='target':a['process']['deadline']+=1
            elif key=='mask':a['content_applied']=True
            elif key=='storage':ss['visible_bit']=False
            else:a['after_decision']['score_cursor']=2
            with self.subTest(key=key),self.assertRaises(ValueError):verify_step(a,ss,qq,'PAID',asdict(b.work),3)
    def test_actual_mind_masked_supplied_capture(self):
        m=PersonalFeedbackDevMind(midpoint(),123,observer_decision_diagnostics=True,observer_full_competition=True)
        for i in range(8):
            m._temporal_memory.store_visible(budget(),i<6);m.after_temporal_body_settlement()
        m.after_temporal_body_settlement();m.pos=(2,0);m.map={(0,0):(True,()),(1,0):(False,()),(2,0):(False,())};m.hist={(0,0):[8,.5,{}],(1,0):[1,0.,{}],(2,0):[1,0.,{}]}
        def decideat(t,body,visible):
            b=CognitiveBudget(body,LAWS);cap={'body':body,'inventory':(),'here':(True if visible else False,()),'neighbors':((False,()),(False,()),(False,()),(False,()))}
            a,p,w,info=m.decide(cap,b);r=info['dev_personal_feedback'];z=verify_step(r['feedback'],r['storage'],r['query'],r['refresh'],r['total_work'],t)
            self.assertEqual(w,b.work);self.assertEqual(b.remaining,debit_cognition(b.body,b.laws,b.work)[0]);m.after_temporal_body_settlement();return r,z
        r,z=decideat(10,(100.,100.,15.,100.,100.),False)
        self.assertEqual(r['query']['status'],'MEASURED');self.assertEqual(r['query']['used_p'],r['query']['baseline_p']);self.assertFalse(r['branch_mix']['content_applied']);self.assertEqual(z['stored'],1)
        self.assertEqual(r['feedback']['register']['debt'][:2],[10,12])
        decideat(11,(100.,100.,100.,100.,100.),False);m.pos=(0,0)
        r,z=decideat(12,(100.,100.,100.,100.,100.),True)
        self.assertEqual(r['storage']['status'],'STAMP_STORED');self.assertEqual(z['settled'],1);self.assertEqual(r['feedback']['process']['settled'][0][:2],[10,12])
    def test_actual_unfunded_supplied_capture(self):
        m=PersonalFeedbackDevMind(midpoint(),123);body=(0.,65.,45.,95.,0.);b=CognitiveBudget(body,LAWS)
        cap={'body':body,'inventory':(),'here':(True,()),'neighbors':((False,()),(False,()),(False,()),(False,()))}
        a,p,w,info=m.decide(cap,b);r=info['dev_personal_feedback'];self.assertEqual(r['refresh'],'UNFUNDED');self.assertEqual(w,CognitiveWork());self.assertEqual(verify_step(r['feedback'],r['storage'],r['query'],r['refresh'],r['total_work'],1)['stored'],0)
if __name__=='__main__':unittest.main()
