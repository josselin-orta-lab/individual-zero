import copy,unittest
from dataclasses import asdict
from i3.modules.body import BodyLaws,CognitiveBudget,CognitiveWork
from i3.modules.personal_feedback_memory import WRITE
from i3.modules.personal_perceptual_feedback_memory import *
def budget(e=100.,v=100.):return CognitiveBudget((e,100.,100.,100.,v),BodyLaws())
def q(b,moves=2,support=2):
    a=asdict(b.work);b.spend(CognitiveWork(cycles=12,memory_items=13));return {'status':'MEASURED','work_before':a,'work_after':asdict(b.work),'baseline_p':.5,'used_p':.5,'raw_receipt':{'elapsed_gap':1,'planned_moves':moves,'arrival_gap':1+moves,'support':support,'wet':support,'empirical_p':1. if support>=2 else None,'beta11_p':(support+1)/(support+2) if support>=2 else None,'slots_inspected':8}}
def store(m,t=1,moves=2,pos=(2,0)):
    b=budget();qq=q(b,moves);old=copy.deepcopy(qq);r=m.register_perceptual_query(b,'MEASURED',lambda:t-1,lambda:qq,lambda:pos);assert qq==old
    return r,b
def storage(b,bit):
    a=asdict(b.work)
    if bit is not None:b.spend(CognitiveWork(cycles=1,memory_items=5))
    return {'status':'STAMP_STORED' if bit is not None else 'NO_VISIBLE_OBSERVATION','visible_bit':bit,'work_before':a,'work_after':asdict(b.work)}
class Tests(unittest.TestCase):
    def test_exact_earlier_separate_receipt(self):
        m=PerceptualFeedbackMemory();r,b=store(m,10,pos=(-1,1))
        self.assertEqual((r['arrival_target'],r['perceptual_target'],r['debt']),(12,11,[10,11,3,4]))
        self.assertEqual(b.work.cycles,16);self.assertEqual(b.work.memory_items,30)
        b=budget();s=storage(b,True);p=m.process_due(b,lambda:10,lambda:s);self.assertEqual(p['settled'],[[10,11,3,4,True,1,16]])
    def test_invisible_not_score(self):
        m=PerceptualFeedbackMemory();store(m);b=budget();s=storage(b,None)
        self.assertEqual(m.process_due(b,lambda:1,lambda:s)['missing'],1)
        self.assertEqual(m.observer_snapshot()['scores'],[None]*8)
    def test_declined_and_unpaid_no_read(self):
        m=PerceptualFeedbackMemory();fail=lambda:self.fail('unpaid read');b=budget()
        self.assertEqual(m.register_perceptual_query(b,'NOT_OFFERED',fail,fail,fail)['status'],'NO_MEASURED_QUERY');self.assertEqual(b.work,CognitiveWork())
        b=budget(.25,100.);qq=q(b)
        self.assertEqual(m.register_perceptual_query(b,'MEASURED',fail,fail,fail)['status'],'PERCEPTUAL_APPRAISAL_UNFUNDED')
    def test_insufficient_support_no_position_read(self):
        m=PerceptualFeedbackMemory();b=budget();qq=q(b,support=1)
        r=m.register_perceptual_query(b,'MEASURED',lambda:0,lambda:qq,lambda:self.fail('no forecast'))
        self.assertEqual(r['status'],'INSUFFICIENT_SUPPORT_APPRAISAL_PAID');self.assertEqual(m.observer_snapshot()['pending_count'],0)
    def test_no_shortest_route(self):
        m=PerceptualFeedbackMemory()
        for moves,pos in [(2,(1,0)),(3,(2,0)),(1,(1,0))]:
            r,_=store(m,moves=moves,pos=pos);self.assertEqual(r['status'],'NOT_UNSEEN_SHORTEST_ROUTE_APPRAISAL_PAID')
        self.assertEqual(m.observer_snapshot()['pending_count'],0)
    def test_offset_collision_and_unfunded_write(self):
        m=PerceptualFeedbackMemory();r,_=store(m,moves=10,pos=(10,0));self.assertEqual(r['status'],'PERCEPTUAL_OFFSET_OUTSIDE_BUCKET_BOUND_APPRAISAL_PAID')
        store(m,t=1,moves=2,pos=(2,0));r,_=store(m,t=4,moves=7,pos=(7,0));self.assertEqual(r['status'],'OCCUPIED_OTHER_DEADLINE_APPRAISAL_PAID')
        m=PerceptualFeedbackMemory();b=budget(.30,100);qq=q(b)
        r=m.register_perceptual_query(b,'MEASURED',lambda:0,lambda:qq,lambda:(2,0));self.assertEqual(r['status'],'WRITE_UNFUNDED_APPRAISAL_PAID');self.assertEqual(m.observer_snapshot()['pending_count'],0)
    def test_geometry_reader_mutation_rejected(self):
        m=PerceptualFeedbackMemory();b=budget();qq=q(b)
        def bad():b.spend(CognitiveWork(cycles=1));return (2,0)
        with self.assertRaises(ValueError):m.register_perceptual_query(b,'MEASURED',lambda:0,lambda:qq,bad)
        self.assertEqual(m.observer_snapshot()['pending_count'],0)
if __name__=='__main__':unittest.main()
