"""Verify the exact prospective files, without claim or native exposure."""
from pathlib import Path
import copy
import unittest
from tools.i3_origin_personal_perceptual_gap_two_stationary_dev import contract as C
from tools.i3_origin_personal_perceptual_gap_two_stationary_dev.design import design
from tools.i3_origin_personal_perceptual_gap_two_stationary_dev.prepare_claim import canonical_read,verify_reports,candidate_bytes,prior_refs
from tools.i3_origin_personal_perceptual_gap_two_stationary_dev.scan_history import validate_refs

REPO=Path(__file__).resolve().parents[2]
DOC=REPO/C.STUDY
PINS={'PLAN.json': '3341c1e5076484144b07ce9e24db910f88ea91118a593c2f6cef29ebcc8f7eb8', 'COORDINATE_CANDIDATE.json': '90e078420f4451bbf6217fba3ed923adcccc2111265170bd2074d7c411a69980', 'HISTORY_CANDIDATE_SCAN.json': 'ad62cac50d0b0b26f126c729e44a8c072f082c054c578372dbb6a561b6a4b8ce', 'RESTORED_PAYLOAD_SCAN.json': '987130f609f4cf3882a547c163ae46797ca5d18d8913bef1de7816be66e48944', 'HISTORY_REFS.json': 'bfaa33104450ee6281974454287d15114b6a1764c66053bb8a950a25a2e19548', 'REFRESH_RECEIPT.json': 'e533c8fbc82c49ddbd0b7f67b684d04ce7d062cd88e90d888a54abcd077e80c3'}
BASE='ef392e13c5c0d74607f98a716ea594e5a88585fc'
REF_COUNT=374
HISTORY_OBJECTS=72681
HISTORY_BLOBS=24382

class Preregistered(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw={name:(DOC/name).read_bytes() for name in PINS}
        cls.plan=canonical_read(cls.raw['PLAN.json'])

    def test_exact_prospective_files_and_design(self):
        for name,sha in PINS.items():
            self.assertEqual(C.h(self.raw[name]),sha)
        coords=C.check_plan(self.plan)
        self.assertEqual(len(coords),320)
        self.assertEqual(len(self.plan['units']),128)
        self.assertEqual(self.plan['prereg_base_commit'],BASE)
        self.assertEqual(self.plan['disposition'],'PREREGISTRATION_ONLY_NOT_CONSUMED')
        self.assertEqual(self.plan['scientific_verdict'],'NOT_ISSUED')
        self.assertEqual(self.plan['source_lock'],C.SOURCE_LOCK)
        self.assertEqual(self.plan['prior_stopped_reservations'],C.STOPS)
        self.assertEqual(self.plan['gate']['performance'], 'NO_NATIVE_POLICY_GAIN_TEST_DETACHED_LAG2_CONDITIONAL_PROBE_ONLY')
        self.assertEqual(self.plan['gate']['primary_descriptive'],'EXTERNAL_ELIGIBLE_ACTUAL_AND_CONDITIONAL_PAID_PERSONAL_FEEDBACK_AFTER_CAPTURE12_SAME_BLOCK_GAP2_STATIONARY_SEPARATE_SENSOR_DISAGREEMENT_AND_BLOCK_PROFILE_NO_POOLING_GATE')
        self.assertEqual(self.plan['gate']['engineering_feedback_coverage'], 'MINIMUM_8_SETTLED_FORECASTS_4_PAIRS_PER_CELL_DESCRIPTIVE_NO_ADAPTIVE_GATE')
        self.assertEqual(self.plan['gate']['retry'],False)
        self.assertEqual(candidate_bytes(self.plan),self.raw['COORDINATE_CANDIDATE.json'])
        draft=design()
        self.assertEqual(C.h(C.canon(draft)+b'\n'),self.plan['design_sha256'])
        self.assertTrue(C.exact(draft['units'],self.plan['units']))
        self.assertFalse((DOC/'CONSUMED_ONCE.json').exists())
        self.assertFalse((DOC/'originals').exists())

    def test_exact_exclusion_reports_and_scope(self):
        refs,cs,ns=verify_reports(self.plan,self.raw['HISTORY_CANDIDATE_SCAN.json'],
                                   self.raw['RESTORED_PAYLOAD_SCAN.json'],self.raw['HISTORY_REFS.json'])
        self.assertEqual(refs['refs/heads/main'],self.plan['prereg_base_commit'])
        self.assertEqual(len(refs),REF_COUNT)
        self.assertEqual(cs,PINS['COORDINATE_CANDIDATE.json'])
        self.assertEqual(ns,'8268ed3152120d93c08ba7fc9285da67c28b7f4c28270ac3442a7eb130cb22fe')
        self.assertEqual(len(prior_refs()),68)
        refresh=canonical_read(self.raw['REFRESH_RECEIPT.json'])
        self.assertEqual(refresh['status'],'VERIFIED_BEFORE_AFTER_AND_RETAINED')
        self.assertEqual(refresh['reviewed_main'],BASE)
        self.assertEqual(refresh['heads_tags'],REF_COUNT)
        self.assertEqual(refresh['pull_heads'],1483)
        history=canonical_read(self.raw['HISTORY_CANDIDATE_SCAN.json'])
        self.assertEqual(refresh['head_map_sha256'],history['reviewed_live_ref_snapshot_sha256'])
        self.assertEqual(refresh['all_local_refs_sha256'],history['retained_refs_sha256'])
        payload=canonical_read(self.raw['RESTORED_PAYLOAD_SCAN.json'])
        self.assertEqual(history['global_freshness'],'NOT_ESTABLISHED')
        self.assertEqual(payload['global_freshness'],'NOT_ESTABLISHED')
        self.assertEqual(history['matching_blob_ids'],[])
        self.assertEqual(payload['matches'],[])
        self.assertEqual(payload['coordinate_conflicts'],[])
        self.assertEqual(payload['prior_coordinates'],5744)
        self.assertEqual(sum(x['consumed_coordinates'] for x in payload['stopped_reservations']),640)
        self.assertEqual(len(payload['stopped_reservations']),3)
        self.assertTrue(all(x['native_lives']==0 and x['consumed_coordinates'] in (160,320) for x in payload['stopped_reservations']))
        self.assertEqual(payload['totals'],{'decoded_original_bytes': 1704937983, 'decoded_originals': 2112, 'stored_bytes': 299853726, 'stored_files': 11320})
        self.assertEqual(history['reachable_objects'],HISTORY_OBJECTS)
        self.assertEqual(history['blob_count'],HISTORY_BLOBS)

    def test_mismatch_ref_or_candidate_fails_closed(self):
        h=canonical_read(self.raw['HISTORY_CANDIDATE_SCAN.json'])
        h['candidate_sha256']='0'*64
        with self.assertRaises((ValueError,TypeError)):
            verify_reports(self.plan,C.canon(h)+b'\n',self.raw['RESTORED_PAYLOAD_SCAN.json'],self.raw['HISTORY_REFS.json'])
        refs=canonical_read(self.raw['HISTORY_REFS.json'])
        with self.assertRaises((ValueError,PermissionError)):
            validate_refs(refs|{C.CLAIM_REF:'a'*40},prior_refs())
        with self.assertRaises((ValueError,PermissionError)):
            validate_refs(refs|{'refs/heads/i3-dev-unknown-consumed-once':'a'*40},prior_refs())


if __name__=='__main__':unittest.main()
