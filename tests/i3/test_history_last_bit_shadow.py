import copy,unittest
from tools import i3_history_last_bit_shadow as S

def fixture(bit=False,p=.25,s=4.,f=0.,other=.8):
 bill={'cycles':0,'simulated_steps':2,'memory_items':0,'replays':0};v=p*s+(1.-p)*f;bonus=.1
 row={'tick':3,'score':{'base_return':v,'total_score':v+bonus,'curiosity_bonus_applied':bonus,'risk_penalty_applied':0.},'offer':{'probability':p},'after_decision':{'map_known':True,'target_visible':False,'map_water':bit},'branches':[{'branch':k,'complete':True,'probability':p,'return_value':x,'work_delta':bill.copy()} for k,x in [('success',s),('failure',f)]],'decision_work':bill|{'simulated_steps':4},'target_admitted':False,'previous_observation_age_ticks':2}
 native={'option':'move:E','info':{'observer':{'score_witness':[{'option':S.TARGET,'total_score':v+bonus},{'option':'move:E','total_score':other}]}}};return row,native
class Contracts(unittest.TestCase):
 def test_dry_mask_fixed_roster_not_native_outcome(self):
  a,b=fixture();v=S.one(a,b);self.assertEqual(v['difference'],1.);self.assertTrue(v['strict_top_changed']);self.assertTrue(v['factual_strict_top']);self.assertFalse(v['shadow_strict_top']);self.assertFalse(v['factual_target_admitted']);self.assertEqual(v['counterfactual_paid_work'],'NOT_EXECUTED');self.assertEqual(v['counterfactual_winner'],'NOT_RUN')
 def test_wet_replaces_fraction_with_one_only(self):
  a,b=fixture(bit=True);v=S.one(a,b);self.assertEqual(v['last_bit_shadow_probability'],1.);self.assertAlmostEqual(v['difference'],-3.);self.assertEqual(v['factual_branch_work']['simulated_steps'],4)
 def test_signed_and_equal_returns(self):
  a,b=fixture(s=0.,f=4.);self.assertAlmostEqual(S.one(a,b)['difference'],-1.);a,b=fixture(s=2.,f=2.);self.assertEqual(S.one(a,b)['difference'],0.)
 def test_visible_or_no_score_not_a_shadow_row(self):
  a,b=fixture();a['after_decision']['target_visible']=True;self.assertIsNone(S.one(a,b));a,b=fixture();a['score']=None;self.assertIsNone(S.one(a,b))
 def test_fail_inconsistent_native_paid_score(self):
  a,b=fixture();a['score']['total_score']=99.;self.assertRaises(ValueError,S.one,a,b);a,b=fixture();a['branches'][1]['complete']=False;self.assertRaises(ValueError,S.one,a,b);a,b=fixture();a['decision_work']['simulated_steps']=3;self.assertRaises(ValueError,S.one,a,b);a,b=fixture();b['info']['observer']['score_witness'].append(copy.deepcopy(b['info']['observer']['score_witness'][0]));self.assertRaises(ValueError,S.one,a,b)
if __name__=='__main__':unittest.main()
