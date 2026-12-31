import unittest
from tools.i3_origin_marginal_lag_agreement_dev.agreement_readout import row,reduce,summarize
from test_origin_marginal_lag_agreement_dev_predictor import snap
class T(unittest.TestCase):
 def make(self,pair='x',profile='steady-low',issue=10,target=12,label=True):
  s=snap([(2,True),(5,False),(8,True)],pulse=issue-1);q={'status':'MEASURED','used_p':.4,'baseline_p':.4,'raw_receipt':{'arrival_gap':target-9,'planned_moves':target-issue}};return row(s,issue,target,q,label,pair,'primary',profile,.4,.5)
 def test_no_hidden_in_prediction(self):
  a=self.make(profile='steady-low',label=True);b=self.make(profile='steady-high',label=False);self.assertEqual(a['prediction'],b['prediction']);self.assertNotEqual(a['label'],b['label'])
 def test_primary_partition(self):
  a=self.make();r=reduce([a]);self.assertEqual(len(r['cells']),8);self.assertEqual(r['overall_primary']['labels'],1);self.assertEqual(r['overall_primary']['support_counts'],{2:1})
 def test_no_policy_and_support_zero(self):
  s=snap([(1,True),(8,False)],pulse=9);q={'status':'MEASURED','used_p':.4,'baseline_p':.4,'raw_receipt':{'arrival_gap':3,'planned_moves':2}};a=row(s,10,12,q,False,'x','primary','steady-low',.4,.5);r=reduce([a]);self.assertEqual(r['overall_primary']['labels'],1);self.assertEqual(r['overall_primary']['support_counts'],{0:1});self.assertEqual(r['overall_primary']['equal_pair_mse']['agreement']['exact'],'1/4')
 def test_dup_rejected(self):
  a=self.make()
  with self.assertRaises(ValueError):reduce([a,a])
 def test_context_mismatch(self):
  a=self.make();b=self.make(profile='steady-high');b['issue_tick']=11
  with self.assertRaises(ValueError):reduce([a,b])
 def test_empty_undefined(self):
  r=reduce([]);self.assertIsNone(r['overall_primary']['equal_pair_mse']['agreement']);self.assertFalse(r['overall_primary']['minimum_descriptive_coverage'])
if __name__=='__main__':unittest.main()
