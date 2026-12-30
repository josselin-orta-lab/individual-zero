import unittest
from i3.modules.body import CognitiveBudget,CognitiveWork,BodyLaws
from tools.i3_optional_acquisition_dev.reachability import check,state
APP=CognitiveWork(cycles=1,memory_items=2);BUY=CognitiveWork(cycles=2,memory_items=4)
def b(v=100.):return CognitiveBudget((100.,60.,45.,90.,v),BodyLaws())
def call(budget,d=2,h=4,**kw):return check(budget,**({'channel_declared':True,'route_paid':True,'route_steps':d,'target_currently_visible':False,'horizon':h,'appraisal':APP,'acquisition':BUY}|kw))
class Bounds(unittest.TestCase):
 def test_no_geometry_or_paid_route_does_not_read(self):
  for kw,status in (({'channel_declared':False},'CHANNEL_NOT_DECLARED'),({'route_paid':False},'NO_ALREADY_PAID_ROUTE_EVIDENCE'),({'target_currently_visible':True},'DIRECT_VISIBLE_NOT_OPTIONAL_HISTORICAL_CHANNEL')):
   x=b();before=state(x);q=call(x,**kw);self.assertEqual(q['status'],status);self.assertEqual(q['source_read'],'NOT_RUN');self.assertEqual(state(x),before)
  self.assertEqual(call(b(),None)['status'],'NO_KNOWN_PERSONAL_ROUTE')
 def test_boundary_for_many_horizons(self):
  for h in range(1,9):
   x=b();before=state(x);d=h*(h-1);self.assertEqual(call(x,d,h)['status'],'POTENTIALLY_REACHABLE_AND_MINIMUM_AFFORDABLE');self.assertEqual(call(x,d+1,h)['status'],'STRUCTURALLY_UNREACHABLE_RESOURCE_READ');self.assertEqual(state(x),before)
 def test_lower_bound_is_not_sufficiency_or_rejection(self):
  x=b(v=.13);before=state(x);q=call(x,4,4);self.assertEqual(q['status'],'MINIMUM_CONSUMER_WORK_UNAFFORDABLE');self.assertEqual(q['actual_consumer'],'NOT_ESTABLISHED');self.assertEqual(state(x),before)
  x=b();x.spend(CognitiveWork(cycles=3,simulated_steps=4));before=state(x);q=call(x,4,4);self.assertEqual(q['consumer_min_simulated_steps'],3);self.assertEqual(q['status'],'POTENTIALLY_REACHABLE_AND_MINIMUM_AFFORDABLE');self.assertEqual(state(x),before)
 def test_invalid_forged_descriptor(self):
  for d,h in ((-1,4),(True,4),(2,0),(2,False)):
   self.assertRaises(ValueError,call,b(),d,h)
if __name__=='__main__':unittest.main()
