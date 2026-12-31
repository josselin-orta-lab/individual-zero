import copy,unittest
from tools.i3_origin_marginal_lag_three_dev.lag_three import row,group,summary
def fixture():
 u={'pair':'primary/compact3x2/persistent-alternative/lag3-high/r0','block':'primary','root':'compact3x2','alternative':'persistent-alternative','stock_pattern':'lag3-high','replicate':0}
 z={'t':10,'support':2,'wet':1,'baseline_p':.4,'marginal_beta11_p':.5,'arrival_tick':12,'arrival_gap':3,'elapsed_gap':1,'travel_moves':2,'actual_future_bit':True,'actual_future_status':'ACTUAL_FUTURE_CAPTURE_BIT_OBSERVED'}
 r={'t':10,'after_decision':{'pulse':9,'latest':8,'cursor':2,'slots':[[4,False],[8,True]]+[None]*6},'query':{'status':'MEASURED','used_p':.4,'baseline_p':.4,'raw_receipt':{'support':2,'wet':1,'beta11_p':.5,'arrival_gap':3,'elapsed_gap':1,'planned_moves':2}}}
 return u,z,r,False
class Test(unittest.TestCase):
 def test_personal_not_oracle(self):
  v=row(*fixture());self.assertEqual(v['last_stamp_beta11'],2/3);self.assertEqual(v['source_truth_beta11_external'],1/3);self.assertEqual(v['source_paid_capture'],9);self.assertEqual(v['gap'],3)
  a=list(fixture());a[3]=None;w=row(*a);self.assertEqual(w['last_stamp_beta11'],v['last_stamp_beta11']);self.assertIsNone(w['source_truth_beta11_external'])
 def test_wrong_gap_rejected(self):
  u,z,r,o=fixture();z['arrival_gap']=2
  with self.assertRaises(ValueError):row(u,z,r,o)
 def test_unfunded_and_missing_label_rejected(self):
  u,z,r,o=fixture();r['query']['status']='DECLINED_WHILE_AFFORDABLE'
  with self.assertRaises(ValueError):row(u,z,r,o)
  u,z,r,o=fixture();z['actual_future_bit']=None
  with self.assertRaises(ValueError):row(u,z,r,o)
 def test_partition_and_empty_coverage(self):
  v=row(*fixture());p=group([v]);self.assertEqual(p['block_regime'][1]['primary_gap3_within_segment']['labels'],1);self.assertFalse(p['block_contrasts'][0]['both_regimes_descriptive_coverage']);self.assertIsNone(p['block_contrasts'][0]['high_minus_low_equal_pair_delta_to_constant']);self.assertIsNone(summary([])['subjective_agreement'])
  with self.assertRaises(ValueError):group([v,v])
 def test_pair_weighting(self):
  a=row(*fixture());b=copy.deepcopy(a);b['label']=False;b['pair']='other'
  z=summary([a,a,a,b]);self.assertNotAlmostEqual(z['last_minus_constant_equal_pair'],z['row_mse']['last_stamp_beta11']-.25)
if __name__=='__main__':unittest.main()
