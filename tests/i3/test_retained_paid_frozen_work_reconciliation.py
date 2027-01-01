"""Static pins and exact arithmetic, not a native audit."""
import hashlib,json,unittest
from fractions import Fraction as F
from pathlib import Path
from tools import i3_retained_paid_frozen_work_decomposition as W
from tools import i3_retained_paid_frozen_terminal_reconciliation as T
ROOT=Path(__file__).resolve().parents[2]/'docs/research/studies/i3-dev-retained-paid-frozen-work-reconciliation-20270101'
class Reconciliation(unittest.TestCase):
    def setUp(self):
        a=(ROOT/'WORK_DECOMPOSITION.json').read_bytes();b=(ROOT/'TERMINAL_FUNNEL.json').read_bytes()
        self.assertEqual(hashlib.sha256(a).hexdigest(),'5e95074b6876fc156e6f01ccd04a1ac1d3eae050a1c928b41e5b0a61261b2254')
        self.assertEqual(hashlib.sha256(b).hexdigest(),'d4f17ba3be633e990e6366593b2c1b153305bff36972989123113641d63b78aa')
        self.work=json.loads(a);self.pending=json.loads(b)
    def test_exact_cost_subset_arithmetic(self):
        q=self.work['one_arm_per_pair']
        for k in ('energy','vigilance'):
            self.assertEqual(sum(F(v[k]) for v in q['component_costs'].values()),F(q['feedback_'+k]))
            self.assertEqual(F(q['feedback_fraction_of_recorded_decision_'+k]),F(q['feedback_'+k])/F(q['decision_'+k]))
        self.assertEqual(q['feedback_energy'],'306883/2500')
        self.assertEqual(q['feedback_vigilance'],'5809/20')
    def test_cell_phase_reconciliation(self):
        q=self.work['one_arm_per_pair'];cells=self.work['cells']
        self.assertEqual(len({(v['block'],v['profile']) for v in cells}),10)
        for k in ('ticks','registered','settled','missing_at_due','expired','distinct_paid_capture_ticks'):
            self.assertEqual(q[k],sum(v['summary'][k] for v in cells))
            for v in cells:self.assertEqual(v['summary'][k],sum(p[k] for p in v['phase_summaries']))
        for k in ('feedback_energy','feedback_vigilance','decision_energy','decision_vigilance'):
            self.assertEqual(F(q[k]),sum(F(v['summary'][k]) for v in cells))
            for v in cells:self.assertEqual(F(v['summary'][k]),sum(F(p[k]) for p in v['phase_summaries']))
    def test_receipt_funnel_denominators(self):
        c=self.pending['counts'];q=self.work['one_arm_per_pair']
        self.assertEqual((c['registered'],c['settled'],c['missing'],c['expired'],c['terminal_pending'],c['distinct_capture']),(730,547,179,0,4,540))
        self.assertEqual(c['registered'],sum(c[k] for k in ('settled','missing','expired','terminal_pending')))
        self.assertEqual(q['terminal_pending_count_derived_from_verified_debt_conservation'],c['terminal_pending'])
        self.assertEqual(sum(x['forecasts'] for x in self.pending['terminal_pending_breakdown']),4)
        self.assertTrue(any(x['target_storage']=='STAMP_STORED' and x['target_process']=='PROCESS_UNFUNDED_APPRAISAL_PAID' for x in self.pending['terminal_pending_breakdown']))
    def test_no_new_score_or_counterfactual(self):
        self.assertEqual(self.work['scientific_verdict'],'NOT_ISSUED');self.assertEqual(self.pending['scientific_verdict'],'NOT_ISSUED')
        self.assertFalse(self.work['new_candidate_cost_estimated'])
        self.assertTrue(self.pending['no_actual_label_inferred'])
        self.assertEqual(self.work['source_sha256'],W.PIN);self.assertEqual(self.pending['source_pins'],T.PINS)
if __name__=='__main__':unittest.main()
