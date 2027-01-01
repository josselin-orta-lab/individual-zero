"""Supplied synthetic event chains only; never launch a native Life."""
import copy,unittest
from test_personal_perceptual_feedback_native_chain_draft import fixture,check,END
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev.score_external import score_life
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev.score_personal import summarize
class FeedbackReadout(unittest.TestCase):
    def test_paid_return_diagnostic_on_supplied_chain(self):
        w,t,h=fixture(rich=True);semantic=check(w,t,h);v=summarize(t,w['rows'],semantic)
        self.assertEqual(v['registered_debts'],semantic['feedback_registered']);self.assertGreater(v['distinct_paid_target_captures'],0);self.assertIsNotNone(v['conditional_personal_mse'])
        self.assertNotIn('actual_future_bit',v['rows'][0]);self.assertEqual(v['scientific_verdict'],'NOT_ISSUED')
        self.assertEqual(sum(v['target_storage_coverage'].values()),v['defined_paid_forecasts']);self.assertGreaterEqual(v['paid_target_opportunities'],semantic['feedback_settled'])
    def test_nominal_perceptual_external_target_is_not_arrival(self):
        w,t,h,truth,ctx,world=fixture(rich=True,external=True,include_world=True);sem=check(w,t,h);personal=summarize(t,w['rows'],sem)
        ext=score_life(witness=truth,external=ctx|{'horizon':len(t)},settled_rows=w['rows'],trace=t,world=world,native_terminal_head=END,terminal='censored',steps_lived=len(t))
        self.assertGreater(len(ext['rows']),0)
        rows={r['t']:r for r in ext['rows']}
        for z in personal['rows']:
            if z['defined_forecast'] and z['target_capture']<=len(t):
                r=rows[z['issue_tick']];self.assertEqual(r['arrival_target']-1,r['perceptual_target']);self.assertEqual(r['perceptual_target'],z['target_capture']);self.assertIs(r['actual_future_bit'],True)
    def test_unfunded_has_no_score(self):
        w,t,h=fixture(unfunded=True);semantic=check(w,t,h);v=summarize(t,w['rows'],semantic);self.assertEqual(v['measured_queries'],0);self.assertIsNone(v['conditional_personal_mse'])
    def test_wrong_semantics_rejected(self):
        w,t,h=fixture(rich=True);r=check(w,t,h);a=copy.deepcopy(r);a['feedback_registered']+=1
        with self.assertRaises((ValueError,PermissionError)):summarize(t,w['rows'],a)
if __name__=='__main__':unittest.main()
