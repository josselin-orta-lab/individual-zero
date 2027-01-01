import copy,unittest
from tools.i3_origin_personal_perceptual_gap_two_retained_paid_dev.retention_filter import summarize,PROFILES,BLOCKS,LABELS

def fixture():
    r={'label_available':10,'common_support':{'rows':8,'pairs':4,'engineering_coverage':True,'equal_pair_mse':{'retained':'1/8','recent':'1/4','native':'1/5','constant':'1/4'}}}
    return {'schema':'i3-dev-detached-retained-paid-lag2-comparison/v1','scientific_verdict':'NOT_ISSUED','activation':'NOT_AUTHORIZED','primary':{'scientific_verdict':'NOT_ISSUED','activation':'NOT_AUTHORIZED','cells':[{'block':b,'profile':p,**{k:copy.deepcopy(r) for k in LABELS}} for b in BLOCKS for p in PROFILES]}}
class T(unittest.TestCase):
 def test_all_pass_not_activation(self):
    r=summarize(fixture());self.assertEqual((r['covered_comparisons'],r['passed_comparisons']),(20,20));self.assertEqual(r['activation'],'NOT_AUTHORIZED')
 def test_neutral_deterioration_no_pooled_rescue(self):
    f=fixture();f['primary']['cells'][1]['external_bit']['common_support']['equal_pair_mse']['retained']='1/3';r=summarize(f);self.assertEqual(r['passed_comparisons'],19);self.assertEqual(r['status'],'DETACHED_FILTER_NO_POSITIVE_ELIGIBILITY_NO_ACTIVATION')
 def test_stable_tie_fails_but_control_tie_passes(self):
    f=fixture();f['primary']['cells'][0]['external_bit']['common_support']['equal_pair_mse']['retained']='1/4';f['primary']['cells'][1]['external_bit']['common_support']['equal_pair_mse']['retained']='1/4';r=summarize(f);self.assertEqual(r['passed_comparisons'],19)
 def test_missing_coverage_not_success(self):
    f=fixture();f['primary']['cells'][4]['personal_bit']['common_support'].update(rows=0,pairs=0,engineering_coverage=False,equal_pair_mse=dict.fromkeys(('retained','recent','native','constant')));r=summarize(f);self.assertEqual((r['covered_comparisons'],r['passed_comparisons']),(19,19))
 def test_reject_bad_roster_and_wrong_flag(self):
    f=fixture();f['primary']['cells'].pop()
    with self.assertRaises(ValueError):summarize(f)
    f=fixture();f['primary']['cells'][0]['external_bit']['common_support']['engineering_coverage']=False
    with self.assertRaises(ValueError):summarize(f)
if __name__=='__main__':unittest.main()
