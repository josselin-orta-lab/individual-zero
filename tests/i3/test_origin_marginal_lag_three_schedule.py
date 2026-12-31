import unittest
from tools.i3_origin_marginal_lag_three_dev.schedule_structures import design,stock_capture_pair,templates,agreement
class Test(unittest.TestCase):
 def test_full_design(self):
  p=design();self.assertEqual(p['schedule_contexts'],32);self.assertEqual(p['proposed_truth_control_pairs'],64)
  for c in p['cells']:
   l=c['origin_low_capture_bits'];h=c['origin_high_capture_bits']
   self.assertEqual(len(l),48);self.assertEqual(sum(l),24);self.assertEqual(sum(h),24);self.assertEqual(agreement(l,1),agreement(h,1));self.assertEqual(agreement(l,2),agreement(h,2));self.assertEqual(agreement(h,3)-agreement(l,3),24)
   self.assertEqual(c['origin_low_world_stock'][:48],l);self.assertEqual(c['origin_high_world_stock'][:48],h);self.assertEqual(c['origin_low_world_stock'][48],c['origin_high_world_stock'][48])
   for offset in range(0,48,16):
    l1=l[offset:offset+16];h1=h[offset:offset+16];self.assertEqual(sum(l1),8);self.assertEqual(sum(h1),8);self.assertEqual(l1[:3],h1[:3]);self.assertEqual(l1[-3:],h1[-3:]);self.assertEqual((agreement(l1,3),agreement(h1,3)),(3,11))
 def test_alternative(self):
  for c in design()['cells']:
   a=c['alternative_capture_bits'];self.assertEqual(sum(a),48 if c['alternative']=='persistent-alternative' else 24)
   if c['alternative']=='intermittent-alternative':
    for i in range(3):self.assertEqual(sum(a[16*i:16*i+16]),8)
 def test_invalid(self):
  with self.assertRaises(ValueError):stock_capture_pair('foreign','compact3x2','persistent-alternative',0)
  with self.assertRaises(ValueError):stock_capture_pair('primary','compact3x2','persistent-alternative',4)
 def test_no_result_tuning(self):
  self.assertEqual(len(templates()),4);self.assertEqual(design(),design())
if __name__=='__main__':unittest.main()
