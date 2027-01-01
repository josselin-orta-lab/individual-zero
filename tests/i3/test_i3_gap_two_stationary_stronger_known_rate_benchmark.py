import unittest
from tools.i3_gap_two_stationary_stronger_known_rate_benchmark import privileged,summarize,verify_rate_events,F
class T(unittest.TestCase):
 def test_fixed_rates(self):
  self.assertEqual(privileged('steady-strong-high',13,15,True),F(13,16))
  self.assertEqual(privileged('steady-strong-high',31,33,False),F(3,16))
  self.assertEqual(privileged('steady-strong-low',31,33,True),F(3,16))
  self.assertEqual(privileged('steady-strong-low',13,15,False),F(13,16))
 def test_boundary_and_unknown(self):
  for v in [('steady-strong-low',11,13,True),('steady-strong-high',29,31,False),('unknown',13,15,True),('steady-strong-high',13,16,True),('steady-strong-low',13,15,1)]:
   with self.assertRaises(ValueError):privileged(*v)
 def test_undefined(self):
  self.assertEqual(summarize([], 'external_bit', True)['equal_pair_mse']['conditional'],None)
 def test_support_rosters(self):
  a=dict(pair='a',source_paid_bit=True,scheduled_target_bit=True,privileged='13/16',conditional='1/2',native='1/2',external_bit=True)
  b=dict(a,pair='b',external_bit=False,conditional=None)
  all_=summarize([a,a,a,b],'external_bit',False)
  supported=summarize([a,a,a,b],'external_bit',True)
  self.assertEqual((all_['rows'],supported['rows']),(4,3))
  self.assertEqual(all_['equal_pair_mse']['privileged']['exact'],'89/256')
  self.assertNotIn('conditional',all_['equal_pair_mse'])
  self.assertEqual(supported['equal_pair_mse']['privileged']['exact'],'9/256')
 def test_actual_vs_schedule(self):
  a=dict(pair='a',source_paid_bit=True,scheduled_target_bit=True,privileged='13/16',conditional='1/2',native='1/2',external_bit=False)
  b=dict(a,external_bit=None)
  r=summarize([a,b],'external_bit',True)
  self.assertEqual(r['rows'],1);self.assertEqual(r['schedule_external_disagreements'],1)
 def test_false_structural_rate(self):
  with self.assertRaises(ValueError):verify_rate_events('steady-strong-low',[0,1]*24)
if __name__=='__main__':unittest.main()
