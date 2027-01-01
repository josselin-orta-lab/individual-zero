"""Static exact evidence ledger checks; no native execution or network."""
import hashlib,json,unittest
from pathlib import Path
from tools.i3_origin_personal_perceptual_local_paid_skill_dev import stopped_prior as S
from tools import i3_internal_thirty_four_dev_ledger as V
ROOT=Path(__file__).resolve().parents[2]
class FourStopLedger(unittest.TestCase):
    def setUp(self):
        p=ROOT/S.HERE;self.b=(p/'COHORT_LEDGER.json').read_bytes()
        self.r=json.loads(self.b);self.old=json.loads((ROOT/V.HERE/'COHORT_LEDGER.json').read_bytes());self.reg=S.registry(p/'STOP_REGISTRY.json')
        self.reader=(p/'STOP_READER_DUAL_RESULT.json').read_bytes();self.remote=(p/'STOP_CONNECTOR_READBACK.json').read_bytes()
    def test_exact_published_evidence(self):
        self.assertEqual(hashlib.sha256(self.b).hexdigest(),'88a2ea85c32c4d4a8b991e85c67333531d75d8672b52dd52bf8f8f5b045d95cc')
        self.assertEqual(hashlib.sha256(self.reader).hexdigest(),'2618ae21f698a46bea61eb7ea0e93c7f316ced4df6c87eef9d38d6fee70024c2')
        self.assertEqual(hashlib.sha256(self.remote).hexdigest(),'b7cfb3c33239c4e37917c91059511dfc0464ea416d245b0e014a1abd097058e8')
    def test_unchanged_complete_corpora(self):
        self.assertEqual(self.r['totals'],self.old['totals'])
        self.assertEqual((self.r['totals']['studies'],self.r['totals']['assigned'],self.r['totals']['motor_ticks'],self.r['totals']['paired_seed_count']),(34,2688,122752,1264))
        self.assertIs(self.r['completed_study_report_unchanged'],True)
    def test_four_consumed_stops(self):
        self.assertEqual(self.r['stopped_reservations'][:3],self.old['stopped_reservations'])
        d=self.r['stopped_reservations'][3];self.assertEqual(d,json.loads(self.reader)['summary'])
        self.assertIsNone(d['runner_exit_code']);self.assertIs(d['preflight_git_present'],True)
        self.assertEqual((self.r['known_consumed_coordinates'],self.r['stopped_coordinates'],self.r['known_coordinate_set_sha256']),(8784,2240,'d6c3dd404fc43ffe0891fd4417dd4ae30b33d4cf9cc05252240c2c790446ee2b'))
        self.assertEqual(sum(r['consumed_coordinates'] for r in self.r['stopped_reservations']),2240)
        self.assertTrue(all(r['native_lives']==0 and r['motor_ticks']==0 for r in self.r['stopped_reservations']))
    def test_non_admission(self):
        self.assertEqual(self.r['scientific_verdict'],'NOT_ISSUED')
        self.assertEqual(self.r['external_independence'],'NOT_ESTABLISHED')
        self.assertEqual(self.r['combined_gate'],'NONE')
        p=json.loads(self.remote);self.assertEqual(p['commit'],S.STOP);self.assertEqual(len(p['verified_blobs']),14)
if __name__=='__main__':unittest.main()
