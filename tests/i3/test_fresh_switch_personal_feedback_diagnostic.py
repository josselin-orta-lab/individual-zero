import unittest
from tools.i3_fresh_switch_personal_feedback_diagnostic import disjoint_calibration,paid_feedback,summarize
class Witness(unittest.TestCase):
    def test_paid_and_unknown_distinct(self):
        t=dict(t=5,status='OBSERVED_PREDECISION_WORLD_BIT',origin_wet=True)
        self.assertEqual(paid_feedback(dict(status='STAMP_STORED',visible_bit=True),t,5),'PAID_TARGET_STAMP_MATCH')
        self.assertEqual(paid_feedback(dict(status='STAMP_STORED',visible_bit=False),t,5),'PAID_TARGET_STAMP_MISMATCH')
        self.assertEqual(paid_feedback(dict(status='NO_VISIBLE_OBSERVATION'),t,5),'NO_VISIBLE_OBSERVATION')
        self.assertEqual(paid_feedback(dict(status='NO_PROCESSING_BUDGET'),t,5),'NO_PROCESSING_BUDGET')
    def test_wrong_tick(self):
        with self.assertRaises(ValueError):paid_feedback(dict(status='NO_VISIBLE_OBSERVATION'),dict(t=5,status='OBSERVED_PREDECISION_WORLD_BIT',origin_wet=True),6)
    def test_disjoint_older(self):
        self.assertEqual(disjoint_calibration(dict(all_edge_ids=[[1,4],[2,5],[4,7],[5,8]],edge_ids=[[4,7],[5,8]],source_paid_capture=8)),0)
        self.assertEqual(disjoint_calibration(dict(all_edge_ids=[[1,4],[2,5],[6,9],[7,10]],edge_ids=[[6,9],[7,10]],source_paid_capture=10)),2)
    def test_older_overlap_source(self):
        self.assertEqual(disjoint_calibration(dict(all_edge_ids=[[1,4],[2,5],[6,9],[7,10]],edge_ids=[[6,9],[7,10]],source_paid_capture=4)),1)
    def test_exact_frozen_summary(self):
        import hashlib,json
        from pathlib import Path
        from tools import i3_fresh_switch_personal_feedback_diagnostic as D
        root=Path(D.__file__).resolve().parents[1]
        s=root/'docs/research/studies/i3-internal-twenty-eight-cohort-three-stops-ledger-20261231'
        raw=(s/'PERSONAL_FEEDBACK_DIAGNOSTIC.json').read_bytes();v=json.loads(raw)
        self.assertEqual(hashlib.sha256(raw).hexdigest(),'3f5ebe76da1c9764b4facc6aa80bb29f9ab04dd6d0be1f67f3d3a75e84d5c931')
        self.assertEqual(v['readout_sha256'],hashlib.sha256((s/'FRESH_SWITCH_AGREEMENT_READOUT.json').read_bytes()).hexdigest())
        self.assertEqual(summarize(v['rows']),v['all_actual'])
        p=[r for r in v['rows'] if r['gap']==3 and r['same_segment'] is True and r['post_both'] is True]
        self.assertEqual(summarize(p),v['primary'])
        self.assertEqual(v['primary']['feedback_status'],{'NO_VISIBLE_OBSERVATION':79,'PAID_TARGET_STAMP_MATCH':57})
        self.assertEqual(v['primary']['two_earlier_disjoint_edges'],0)
        self.assertIn('NOT_ACTUAL_ARRIVAL',v['scope'])
if __name__=='__main__':unittest.main()
