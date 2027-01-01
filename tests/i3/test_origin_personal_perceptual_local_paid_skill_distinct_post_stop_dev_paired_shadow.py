import copy,unittest
from test_personal_perceptual_feedback_native_chain_draft import fixture,END
from i3.runtime.personal_transition_truth_observer import cold_verify as verify_truth
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev.paired_shadow import replay,attach_external
class Test(unittest.TestCase):
    def private(self):
        w,t,h,truth,ctx=fixture(rich=True,external=True)
        return w,t,h,replay(w,w['context'],t,h,END,'censored',len(t))
    def test_exact_private_chronology(self):
        w,t,h,r=self.private();self.assertGreaterEqual(r['registered'],1)
        self.assertEqual(len(r['selected'])+r['duplicates'],r['registered'])
        self.assertTrue(all('external_bit' not in x for x in r['selected']))
    def test_external_only_after_prediction(self):
        w,t,h,r=self.private();p=r['selected'][0];e={'t':p['issue'],'perceptual_target':p['target'],'perceptual_gap':p['gap'],'arrival_target':p['arrival_target'],'support':p['support'],'elapsed_gap':p['issue']-p['source'],'wet':int(__import__('fractions').Fraction(p['native_probability'])*(p['support']+2))-1,'actual_future_bit':False}
        # Different external target labels are accepted only in the detached
        # external join and must not alter already fixed probabilities.
        xs=[dict(e,t=z['issue'],perceptual_target=z['target'],perceptual_gap=z['gap'],arrival_target=z['arrival_target'],support=z['support'],elapsed_gap=z['issue']-z['source'],wet=int(__import__('fractions').Fraction(z['native_probability'])*(z['support']+2))-1) for z in r['selected'] if z['target']<=48]
        a=attach_external(r,xs,48)
        b=attach_external(r,[dict(z,actual_future_bit=True) for z in xs],48)
        self.assertEqual([{k:v for k,v in x.items() if k!='external_bit'} for x in a],[{k:v for k,v in x.items() if k!='external_bit'} for x in b])
    def test_missing_and_mismatch(self):
        _,_,_,r=self.private()
        with self.assertRaises((ValueError,TypeError)):attach_external(r,[],48)
        p=r['selected'][0];ext={'t':p['issue'],'perceptual_target':p['target']+1,'perceptual_gap':p['gap'],'arrival_target':p['arrival_target'],'support':p['support'],'elapsed_gap':p['issue']-p['source'],'wet':0,'actual_future_bit':False}
        with self.assertRaises((ValueError,TypeError)):attach_external(r,[ext],48)
if __name__=='__main__':unittest.main()
