"""Fabricated receipts only, never native."""
import copy,unittest
from tools.i3_origin_marginal_recent_four_dev.recent_four import row,summary,group_readout
def fixture():
 u={'pair':'p','block':'primary','stock_pattern':'low-to-high-early'}
 slots=[[12,False],[0,True],[5,True],[14,False],[6,True],[8,True],[15,False],[11,False]]
 z={'t':18,'arrival_tick':20,'support':8,'wet':4,'baseline_p':.4,'marginal_beta11_p':.5,'actual_future_bit':False,'actual_future_status':'ACTUAL_FUTURE_CAPTURE_BIT_OBSERVED'}
 r={'t':18,'query':{'status':'MEASURED','used_p':.4,'baseline_p':.4,'raw_receipt':{'support':8,'wet':4,'beta11_p':.5}},'after_decision':{'slots':slots}}
 return u,z,r,14
class Recent(unittest.TestCase):
 def test_chronological_not_ring_index(self):
  v=row(*fixture());self.assertEqual(v['recent_paid_capture_ticks'],[12,13,15,16]);self.assertEqual(v['recent4_beta11'],1/6);self.assertEqual(v['full_beta11'],.5);self.assertEqual(v['recent_new_stamps'],2)
 def test_invalid_funding_and_future_data_refused(self):
  a=list(fixture());a[2]['query']['status']='DECLINED_WHILE_AFFORDABLE'
  with self.assertRaises(ValueError):row(*a)
  a=list(fixture());a[2]['after_decision']['slots'][0][0]=17
  with self.assertRaises(ValueError):row(*a)
 def test_duplicate_or_incorrect_count_refused(self):
  a=list(fixture());a[2]['after_decision']['slots'][0][0]=0
  with self.assertRaises(ValueError):row(*a)
  a=list(fixture());a[1]['wet']=1
  with self.assertRaises(ValueError):row(*a)
 def test_no_actual_label_rejected_not_dry(self):
  a=list(fixture());a[1]['actual_future_bit']=None
  with self.assertRaises(ValueError):row(*a)
 def test_pair_weighted_not_row_weighted(self):
  a=row(*fixture());b=copy.deepcopy(a);b['pair']='p2';b['recent4_beta11']=.9
  v=summary([a,a,a,b]);self.assertEqual(v['labels'],4);self.assertEqual(v['pairs'],2);self.assertNotAlmostEqual(v['recent4_minus_full_pair_weighted'],v['mse']['recent4_beta11']-v['mse']['full_beta11'])
  self.assertIsNone(summary([])['recent4_minus_full_pair_weighted'])
 def test_minimum_coverage_requires_pairs_and_labels(self):
  v=row(*fixture());r=[]
  for i in range(16):
   x=copy.deepcopy(v);x['pair']=str(i%4);r.append(x)
  self.assertTrue(summary(r)['minimum_descriptive_coverage'])
  self.assertFalse(summary(r[:15])['minimum_descriptive_coverage'])
  for x in r:x['pair']='p'
  self.assertFalse(summary(r)['minimum_descriptive_coverage'])
 def test_group_full_roster_cross_boundary(self):
  a=row(*fixture());b=copy.deepcopy(a);b.update(t=12,arrival_tick=14,issue_post=False,target_post=True)
  x=group_readout([a,b],14);self.assertEqual(len(x['block_regime']),8);self.assertEqual(len(x['block_regime_phases']),32);self.assertEqual(x['switch_issue_and_target_post']['labels'],1)
  g=[r for r in x['block_regime_phases'] if r['block']=='primary' and r['regime']=='low-to-high-early' and r['target_phase']=='early-post-window'][0];self.assertEqual(g['all']['labels'],2);self.assertEqual(g['cross_boundary']['labels'],1)
  with self.assertRaises(ValueError):group_readout([a,a],14)
  bad=copy.deepcopy(a);bad['issue_post']=False
  with self.assertRaises(ValueError):group_readout([bad],14)
if __name__=='__main__':unittest.main()
