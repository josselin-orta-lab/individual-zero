import copy,unittest
from tools.i3_origin_personal_feedback_dev.cohort_readout import reduce,join
def fixture():
 p=[]
 for b in ('primary','technical-repeat'):
  for d in ('low-to-high','high-to-low'):
   a={'issue_tick':17,'source_paid_capture':16,'target_capture':19,'gap':3,'support':2,'defined_forecast':True,'target_storage_status':'STAMP_STORED','disposition':'SETTLED_PERSONAL_PAID_CAPTURE','paid_bit':True,'squared_error':'1/16'}
   z=dict(a,issue_tick=18,source_paid_capture=17,target_capture=20,target_storage_status='NO_VISIBLE_OBSERVATION',disposition='DUE_WITHOUT_PAID_CAPTURE',paid_bit=None,squared_error=None)
   e=[dict(t=r['issue_tick'],arrival_tick=r['target_capture'],arrival_gap=3,support=2,elapsed_gap=1,actual_future_bit=True,baseline_p=.5,wet=2) for r in (a,z)]
   p.append(dict(pair=b+'/'+d,block=b,profile=d,status='DEV_MATCHED_FEEDBACK_OBSERVER_PARITY_WITNESSED',external_diagnostic={'rows':e},personal_feedback_diagnostic={'rows':[a,z]}))
 return p
class Readout(unittest.TestCase):
 def test_different_denominators(self):
    r=reduce(fixture(),1);self.assertEqual(r['total_measured_rows'],8);self.assertFalse(r['coverage_only_all_four'])
    for c in r['cells']:
      r=c['primary_post_both_same_segment_gap3'];self.assertEqual((r['external_actual_labels'],r['paid_returns'],r['distinct_paid_captures']),(2,1,1))
 def test_missing_not_scored(self):
    p=fixture()[0];p['personal_feedback_diagnostic']['rows'][1]['squared_error']='1/4'
    with self.assertRaises(ValueError):join(p)
 def test_mismatch_and_duplicate(self):
    p=fixture()[0];p['external_diagnostic']['rows'][0]['actual_future_bit']=False
    with self.assertRaises(ValueError):join(p)
    p=fixture();p[1]['pair']=p[0]['pair']
    with self.assertRaises(ValueError):reduce(p,1)
if __name__=='__main__':unittest.main()
