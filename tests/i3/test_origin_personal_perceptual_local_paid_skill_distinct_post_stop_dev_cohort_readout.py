import unittest
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev.cohort_readout import reduce,join
def fixture():
 p=[]
 for b in ('primary','technical-repeat'):
  for d in ('stable-low-prevalence','balanced-prevalence','stable-high-prevalence','switch-low-high-prevalence','switch-high-low-prevalence'):
   a={'issue_tick':17,'source_paid_capture':16,'target_capture':18,'arrival_target':19,'gap':2,'support':2,'defined_forecast':True,'target_storage_status':'STAMP_STORED','disposition':'SETTLED_PERSONAL_PAID_CAPTURE','paid_bit':True,'squared_error':'1/16'}
   z=dict(a,issue_tick=18,source_paid_capture=17,target_capture=19,arrival_target=20,target_storage_status='NO_VISIBLE_OBSERVATION',disposition='DUE_WITHOUT_PAID_CAPTURE',paid_bit=None,squared_error=None)
   e=[dict(t=r['issue_tick'],perceptual_target=r['target_capture'],arrival_target=r['arrival_target'],perceptual_gap=2,support=2,elapsed_gap=1,actual_future_bit=True,baseline_p=.5,wet=2) for r in (a,z)]
   p.append(dict(pair=b+'/'+d,block=b,profile=d,status='DEV_MATCHED_PERCEPTUAL_FEEDBACK_OBSERVER_PARITY_WITNESSED',external_diagnostic={'rows':e},personal_feedback_diagnostic={'rows':[a,z]}))
 return p
class Readout(unittest.TestCase):
 def test_different_denominators(self):
    r=reduce(fixture(),1);self.assertEqual(r['total_measured_rows'],20);self.assertFalse(r['coverage_only_all_ten'])
    for c in r['cells']:
      r=c['primary_post_both_same_segment_gap2'];self.assertEqual((r['external_actual_labels'],r['paid_returns'],r['distinct_paid_captures']),(2,1,1))
 def test_missing_not_scored(self):
    p=fixture()[0];p['personal_feedback_diagnostic']['rows'][1]['squared_error']='1/4'
    with self.assertRaises(ValueError):join(p)
 def test_legitimate_sensor_disagreement(self):
    p=fixture();p[0]['external_diagnostic']['rows'][0]['actual_future_bit']=False
    j=join(p[0]);self.assertTrue(j[0]['sensor_disagreement']);r=reduce(p,1)['cells'][0]['primary_post_both_same_segment_gap2']
    self.assertEqual((r['paid_with_external_label'],r['personal_external_bit_disagreements']),(1,1))
    self.assertAlmostEqual(r['conditional_personal_equal_pair_mse']['decimal'],.0625)
    self.assertAlmostEqual(r['external_equal_pair_mse']['native_marginal']['decimal'],.3125)
 def test_mismatch_and_duplicate_rejected(self):
    p=fixture()[0];p['external_diagnostic']['rows'][0]['perceptual_target']=19
    with self.assertRaises(ValueError):join(p)
    p=fixture();p[1]['pair']=p[0]['pair']
    with self.assertRaises(ValueError):reduce(p,1)
 def test_ineligible_query_no_external_label(self):
    p=fixture()[0];z=p['personal_feedback_diagnostic']['rows'][1];z.update(defined_forecast=False,target_capture=None,gap=None,target_storage_status='INELIGIBLE_GEOMETRY',disposition='NOT_REGISTERED')
    p['external_diagnostic']['rows'].pop();j=join(p);self.assertEqual(len(j),2);self.assertIsNone(j[1]['external_loss']);self.assertIsNone(j[1]['personal_loss'])
if __name__=='__main__':unittest.main()
