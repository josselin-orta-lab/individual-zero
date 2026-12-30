import unittest
from i3.modules.body import BodyLaws,CognitiveBudget,CognitiveWork,cognitive_cost,debit_cognition
from tools.i3_optional_acquisition_dev.optional_gate import OptionalReadGate,Offer,Prior,APPRAISAL,ACQUISITION,work_add

def build(v=100.,p=.5,urgency=1.,mode='visible',available=True,reachable=True):
    b=CognitiveBudget((100.,60.,45.,90.,v),BodyLaws());return b,OptionalReadGate(b,Offer(available,reachable),Prior(p,urgency),mode)
class Contract(unittest.TestCase):
 def no_read(self,g):
    n=[];r=g.run(lambda:n.append(1) or .7);self.assertEqual(n,[]);self.assertIsNone(r['consumer_value']);return r,g.audit()
 def test_no_scope_and_no_appraisal_cost(self):
    for available,reachable in ((False,True),(True,False)):
     b,g=build(available=available,reachable=reachable);r,a=self.no_read(g);self.assertEqual(r['status'],'OUT_OF_SCOPE_NO_APPRAISAL');self.assertEqual(b.work,CognitiveWork());self.assertEqual([x['event'] for x in a['events']],['DESCRIPTOR_VERIFIED','TERMINAL'])
 def test_unfunded_appraisal_is_not_decline(self):
    b,g=build(v=.03);r,a=self.no_read(g);self.assertEqual(r['status'],'APPRAISAL_UNFUNDED');self.assertEqual(b.work,CognitiveWork());self.assertNotIn('APPRAISAL_RESULT',[x['event'] for x in a['events']])
 def test_unfunded_purchase_is_not_decline_even_if_low_value(self):
    for p in (.5,.99):
     b,g=build(v=.06,p=p);r,a=self.no_read(g);self.assertEqual(r['status'],'ACQUISITION_UNFUNDED_AFTER_PAID_APPRAISAL');self.assertEqual(b.work,APPRAISAL);self.assertFalse(next(x for x in a['events'] if x['event']=='APPRAISAL_RESULT')['acquisition_affordable'])
 def test_affordable_decline_before_read(self):
    b,g=build(p=1.);r,a=self.no_read(g);self.assertEqual(r['status'],'AFFORDABLE_DECLINED_WITHOUT_READ');self.assertEqual(b.work,APPRAISAL);v=next(x for x in a['events'] if x['event']=='APPRAISAL_RESULT');self.assertTrue(v['acquisition_affordable']);self.assertFalse(v['wants_result']);self.assertNotIn('ACQUISITION_REQUEST',[x['event'] for x in a['events']])
 def test_visible_masked_actual_same_allowance_different_consumer_delivery(self):
    results=[];audits=[];budgets=[]
    for mode in ('visible','masked'):
     b,g=build(mode=mode);seen=[]
     def source():
      self.assertEqual(b.work,work_add(APPRAISAL,ACQUISITION));self.assertEqual(b.remaining,debit_cognition(b.body,b.laws,b.work)[0]);seen.append(1);return .7
     v=g.run(source);a=g.audit();self.assertEqual(seen,[1]);self.assertEqual(a['raw_read_value'],.7);self.assertEqual([x['event'] for x in a['events']],['DESCRIPTOR_VERIFIED','APPRAISAL_REQUEST','APPRAISAL_PAID','APPRAISAL_RESULT','ACQUISITION_REQUEST','ACQUISITION_PAID','SOURCE_READ_ENTERED','SOURCE_READ_COMPLETE','DELIVERY','TERMINAL']);results.append(v);audits.append(a);budgets.append(b)
    self.assertEqual(budgets[0].work,budgets[1].work);self.assertEqual(budgets[0].remaining,budgets[1].remaining);self.assertEqual(results,[{'status':'PAID_RESULT_VISIBLE','consumer_value':.7},{'status':'PAID_RESULT_MASKED','consumer_value':None}]);self.assertEqual(audits[0]['events'][:8],audits[1]['events'][:8])
 def test_existing_paid_work_is_included(self):
    b,g=build();b.spend(CognitiveWork(cycles=3,memory_items=10));prior=b.work;g.run(lambda:.2);self.assertEqual(b.work,work_add(prior,work_add(APPRAISAL,ACQUISITION)));self.assertEqual(b.remaining,debit_cognition(b.body,b.laws,b.work)[0])
 def test_callback_failure_consumes_once_no_refund(self):
    b,g=build();calls=[]
    def source():calls.append(1);raise RuntimeError('fixture')
    self.assertEqual(g.run(source)['status'],'STOP_PAID_READ_FAILED_NO_RETRY');self.assertEqual(b.work,work_add(APPRAISAL,ACQUISITION));self.assertRaises(ValueError,g.run,source);self.assertEqual(calls,[1]);self.assertIsNone(g.audit()['raw_read_value'])
 def test_invalid_or_budget_mutating_result_never_delivered(self):
    for callback,status in ((lambda b:float('nan'),'STOP_PAID_READ_INVALID_NO_RETRY'),(lambda b:b.spend(CognitiveWork(cycles=1)) or .6,'STOP_PAID_READ_MUTATED_ALLOWANCE')):
     b,g=build();v=g.run(lambda:callback(b));self.assertEqual(v['status'],status);self.assertIsNone(v['consumer_value']);self.assertRaises(ValueError,g.run,lambda:.7)
 def test_audit_cannot_read_before_terminal_and_reentry_stops(self):
    b,g=build();self.assertRaises(ValueError,g.audit)
    def source():self.assertRaises(ValueError,g.audit);self.assertRaises(ValueError,g.run,lambda:.4);return .3
    self.assertEqual(g.run(source)['consumer_value'],.3)
if __name__=='__main__':unittest.main()
