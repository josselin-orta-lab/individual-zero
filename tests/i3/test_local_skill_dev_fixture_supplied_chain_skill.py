import copy,unittest
from unittest.mock import patch
from test_personal_perceptual_feedback_native_chain_draft import fixture,END
from tools.i3_local_skill_dev_fixture.supplied_chain_skill import verify_supplied_chain
def run(w,t,h):return verify_supplied_chain(w,w['context'],t,h,END,'censored',len(t))
class Test(unittest.TestCase):
    def test_rich_fixture(self):
        w,t,h=fixture(rich=True);r=run(w,t,h)
        self.assertGreaterEqual(r['selected_paid_registers'],1);self.assertGreaterEqual(r['selected_settled_distinct_targets'],1)
        self.assertEqual(r['scope'],'SUPPLIED_CHAIN_FIXTURE_ONLY_NO_NATIVE_AUTHENTICATION_OR_ACTIVATION')
        self.assertEqual(r['scientific_verdict'],'NOT_ISSUED');self.assertEqual(len(r['rows']),12)
    def test_no_budget_no_evidence(self):
        w,t,h=fixture(unfunded=True);r=run(w,t,h)
        self.assertEqual(r['selected_paid_registers'],0);self.assertEqual(r['selected_settled_distinct_targets'],0)
        self.assertEqual(r['rows'][0]['next_tick_witness'],'INSUFFICIENT_PERSONALLY_SETTLED_DISTINCT_TARGETS_REFUSE')
    def test_corrupt_debit_fails_before_adapter(self):
        w,t,h=fixture(rich=True);t[4]['funding_phases']['decision']['body_after_debit'][0]+=1
        with patch('tools.i3_local_skill_dev_fixture.supplied_chain_skill.advance',side_effect=AssertionError('adapter accessed before proof')) as a:
            with self.assertRaises(ValueError):run(w,t,h)
            a.assert_not_called()
    def test_wrong_head_fails_before_adapter(self):
        w,t,h=fixture();h[1]='0'*64
        with patch('tools.i3_local_skill_dev_fixture.supplied_chain_skill.advance',side_effect=AssertionError('adapter accessed before proof')) as a:
            with self.assertRaises(ValueError):run(w,t,h)
            a.assert_not_called()
    def test_no_truth_input(self):
        w,t,h=fixture(rich=True);a,b,c,truth,ctx=fixture(rich=True,external=True)
        self.assertEqual((w,t,h),(a,b,c))
        self.assertEqual(run(w,t,h),run(a,b,c))
if __name__=='__main__':unittest.main()
