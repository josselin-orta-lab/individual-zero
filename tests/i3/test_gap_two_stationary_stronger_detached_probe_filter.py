import unittest,copy
from tools.i3_gap_two_stationary_stronger_detached_probe_filter import summarize
def fixture():
 r={'supported_label_rows':8,'supported_label_pairs':4,'label_rows':10,'rows':11,'engineering_coverage':True,'equal_pair_mse':{'conditional':{'exact':'1/8'},'native':{'exact':'1/5'},'constant':{'exact':'1/4'}}}
 return {'schema':'i3-dev-detached-perceptual-gap-two-conditional-agreement-probe/v1','scientific_verdict':'NOT_ISSUED','cells':[{'block':b,'profile':p,'primary':{'external_bit':copy.deepcopy(r),'personal_bit':copy.deepcopy(r)}} for b in ('primary','technical-repeat') for p in ('steady-strong-low','steady-strong-high')]}
class T(unittest.TestCase):
 def test_all_pass_not_activation(self):self.assertEqual(summarize(fixture())['status'],'DETACHED_FILTER_PASS_CONSIDER_FUTURE_COSTED_PROTOCOL_NOT_ACTIVATION')
 def test_one_missing(self):
  x=fixture();x['cells'][0]['primary']['personal_bit']['supported_label_rows']=7;x['cells'][0]['primary']['personal_bit']['engineering_coverage']=False
  self.assertEqual(summarize(x)['status'],'INCOMPLETE_DETACHED_SUPPORT_NO_ACTIVATION')
 def test_one_worse(self):
  x=fixture();x['cells'][0]['primary']['external_bit']['equal_pair_mse']['conditional']['exact']='1/4'
  self.assertEqual(summarize(x)['status'],'DETACHED_GAIN_NOT_CONSISTENT_NO_ACTIVATION')
 def test_bad_flag(self):
  x=fixture();x['cells'][0]['primary']['external_bit']['engineering_coverage']=False
  with self.assertRaises(ValueError):summarize(x)
if __name__=='__main__':unittest.main()
