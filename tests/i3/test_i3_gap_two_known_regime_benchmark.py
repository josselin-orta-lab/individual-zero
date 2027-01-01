import unittest
from tools.i3_gap_two_known_regime_benchmark import privileged,summary,F
class T(unittest.TestCase):
 def test_fixed_rates(self):
  self.assertEqual(privileged('low-to-high',13,15,True),F(3,4))
  self.assertEqual(privileged('low-to-high',13,15,False),F(1,4))
  self.assertEqual(privileged('high-to-low',31,33,True),F(1,4))
  self.assertEqual(privileged('high-to-low',31,33,False),F(3,4))
 def test_boundary_and_unknown(self):
  for v in [('low-to-high',11,13,True),('high-to-low',29,31,False),('unknown',13,15,True),('low-to-high',13,16,True),('low-to-high',13,15,1)]:
   with self.assertRaises(ValueError):privileged(*v)
 def test_undefined(self):
  self.assertEqual(summary([], 'external_bit')['equal_pair_mse']['privileged'],None)
 def test_equal_pair_not_rows(self):
  a=dict(pair='a',source_paid_bit=True,privileged='3/4',conditional='1/2',native='1/2',external_bit=True)
  b=dict(a,pair='b',external_bit=False)
  self.assertEqual(summary([a,a,a,b],'external_bit')['equal_pair_mse']['privileged']['exact'],'5/16')
if __name__=='__main__':unittest.main()
