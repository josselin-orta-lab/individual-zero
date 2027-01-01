"""Static exact evidence ledger checks; no native execution or network."""
import hashlib,json,unittest
from pathlib import Path
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev import stopped_prior as S
from tools import i3_internal_thirty_four_four_stops_dev_ledger as V
ROOT=Path(__file__).resolve().parents[2]
class FiveStopLedger(unittest.TestCase):
    def setUp(self):
        p=ROOT/S.HERE;self.b=(p/'COHORT_LEDGER.json').read_bytes()
        self.r=json.loads(self.b);self.old=json.loads((ROOT/V.HERE/'COHORT_LEDGER.json').read_bytes());self.reg=S.registry(p/'STOP_REGISTRY.json')
        self.reader=(p/'STOP_READER_DUAL_RESULT.json').read_bytes();self.remote=(p/'STOP_CONNECTOR_READBACK.json').read_bytes()
    def test_exact_published_evidence(self):
        self.assertEqual(hashlib.sha256(self.b).hexdigest(),'63473f078ca216ac023e66269f65e63938535133520189b50f9dc6a16397e1c1')
        self.assertEqual(hashlib.sha256(self.reader).hexdigest(),'210f1f7bb35490c737e8f0aa36952959b7acf5312cfdfc9881466c34e3b9b4dd')
        self.assertEqual(hashlib.sha256(self.remote).hexdigest(),'2e328e374772d8fd76cbf3fec6d61eea7a623b40a88caf0e4077704bc6a8b39a')
    def test_unchanged_complete_corpora(self):
        self.assertEqual(self.r['totals'],self.old['totals'])
        self.assertEqual((self.r['totals']['studies'],self.r['totals']['assigned'],self.r['totals']['motor_ticks'],self.r['totals']['paired_seed_count']),(34,2688,122752,1264))
        self.assertIs(self.r['completed_study_report_unchanged'],True)
    def test_five_consumed_stops(self):
        self.assertEqual(self.r['stopped_reservations'][:4],self.old['stopped_reservations'])
        self.assertEqual(self.r['previous_report_sha256'],'88a2ea85c32c4d4a8b991e85c67333531d75d8672b52dd52bf8f8f5b045d95cc')
        d=self.r['stopped_reservations'][4];self.assertEqual(d,json.loads(self.reader)['summary'])
        self.assertIsNone(d['runner_exit_code']);self.assertIs(d['preflight_git_present'],True)
        self.assertEqual((d['preclaim_fetched_refs'],d['postclaim_fetched_refs']),(78,0))
        self.assertEqual(d['files'],28)
        self.assertEqual((self.r['known_consumed_coordinates'],self.r['stopped_coordinates'],self.r['known_coordinate_set_sha256']),(10384,3840,'23e574aac328c27b4f9f7dec4fcf0c0bf62af1fa5004f1f57ecf5d349ed93e45'))
        self.assertEqual(sum(r['consumed_coordinates'] for r in self.r['stopped_reservations']),3840)
        self.assertTrue(all(r['native_lives']==0 and r['motor_ticks']==0 for r in self.r['stopped_reservations']))
    def test_non_admission(self):
        self.assertEqual(self.r['scientific_verdict'],'NOT_ISSUED')
        self.assertEqual(self.r['external_independence'],'NOT_ESTABLISHED')
        self.assertEqual(self.r['combined_gate'],'NONE')
        p=json.loads(self.remote);self.assertEqual(p['commit'],S.STOP);self.assertEqual(len(p['verified_blobs']),16)
if __name__=='__main__':unittest.main()
