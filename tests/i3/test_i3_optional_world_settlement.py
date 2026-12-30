"""Synthetic direct World accounting boundary; not a native life or policy."""
import unittest
from i3.modules.body import CognitiveBudget, CognitiveWork, cognitive_cost
from i3.modules.world import World, WorldSpec
from tools.i3_optional_acquisition_dev.optional_gate import OptionalReadGate, Offer, Prior, APPRAISAL, ACQUISITION, work_add
from tools.i3_optional_acquisition_dev.verify_gate import verify

def world(body=(70.,60.,45.,90.,80.)):
    return World(WorldSpec('detached-optional-settlement-fixture',3,3,(1,1),body))

class Settlement(unittest.TestCase):
    def test_equal_actual_settlement_visible_masked_with_prior_work(self):
        outcomes=[];calls=[]
        prior_work=CognitiveWork(cycles=1,memory_items=3)
        for mode in ('visible','masked'):
            w=world();b=CognitiveBudget(w.body,w.laws);b.spend(prior_work)
            g=OptionalReadGate(b,Offer(True,True),Prior(.5,1.),mode)
            got=g.run(lambda:calls.append((mode,b.work)) or .6)
            self.assertEqual(got['consumer_value'],.6 if mode=='visible' else None)
            self.assertEqual(b.work,work_add(prior_work,work_add(APPRAISAL,ACQUISITION)))
            self.assertEqual(w.t,0);self.assertEqual(w.body,b.body);self.assertTrue(verify(g.audit())['allowance_not_world_debit'])
            out=w.step(None,None,b.work);self.assertEqual(w.t,1)
            for k,price in zip(('energy','vigilance'),cognitive_cost(w.laws,b.work)):
                paid=out['cognitive_accounting'][k];self.assertEqual(paid['requested'],price);self.assertEqual(paid['paid'],price);self.assertEqual(paid['unpaid'],0.)
            outcomes.append(out)
        self.assertEqual(outcomes[0],outcomes[1]);self.assertEqual([x[1] for x in calls],[calls[0][1]]*2)
    def test_affordable_decline_settles_only_appraisal(self):
        w=world();b=CognitiveBudget(w.body,w.laws);g=OptionalReadGate(b,Offer(True,True),Prior(1.,1.),'masked');calls=[]
        self.assertEqual(g.run(lambda:calls.append(1) or .5)['status'],'AFFORDABLE_DECLINED_WITHOUT_READ');self.assertEqual(calls,[]);self.assertEqual(b.work,APPRAISAL)
        out=w.step(None,None,b.work);self.assertEqual(out['cognitive_accounting']['energy']['paid'],cognitive_cost(w.laws,APPRAISAL)[0])
    def test_failed_computation_retains_purchase_and_can_settle_full_work(self):
        w=world();b=CognitiveBudget(w.body,w.laws);g=OptionalReadGate(b,Offer(True,True),Prior(.5,1.),'visible');calls=[]
        def fail():calls.append(b.work);raise RuntimeError('synthetic supplier failure')
        self.assertEqual(g.run(fail)['status'],'STOP_PAID_READ_FAILED_NO_RETRY');self.assertRaises(ValueError,g.run,fail);self.assertEqual(calls,[work_add(APPRAISAL,ACQUISITION)])
        out=w.step(None,None,b.work);self.assertEqual(out['cognitive_accounting']['energy']['paid'],cognitive_cost(w.laws,b.work)[0])
    def test_rejected_motor_does_not_prove_world_settlement(self):
        w=world();b=CognitiveBudget(w.body,w.laws);g=OptionalReadGate(b,Offer(True,True),Prior(.5,1.),'visible');g.run(lambda:.6);self.assertEqual(b.work,work_add(APPRAISAL,ACQUISITION));before=(w.t,w.pos,w.capture())
        with self.assertRaisesRegex(ValueError,'no water here'):w.step('boire',None,b.work)
        self.assertEqual((w.t,w.pos,w.capture()),before);self.assertTrue(verify(g.audit())['allowance_not_world_debit'])

if __name__=='__main__':unittest.main()
