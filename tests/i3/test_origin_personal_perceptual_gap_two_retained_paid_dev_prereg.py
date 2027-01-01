"""Verify the exact prospective files, without claim or native exposure."""
from pathlib import Path
import copy
import unittest
from tools.i3_origin_personal_perceptual_gap_two_retained_paid_dev import contract as C
from tools.i3_origin_personal_perceptual_gap_two_retained_paid_dev.design import design
from tools.i3_origin_personal_perceptual_gap_two_retained_paid_dev.prepare_claim import canonical_read,verify_reports,candidate_bytes,prior_refs
from tools.i3_origin_personal_perceptual_gap_two_retained_paid_dev.scan_history import validate_refs

REPO=Path(__file__).resolve().parents[2]
DOC=REPO/C.STUDY
PINS={'PLAN.json': '076ce01b5ce91b2b3bcdf7496c1cc62e568dbfe9d4ea8a3d1dcd0d8f6a1ba988', 'COORDINATE_CANDIDATE.json': '745dc8e9b7b7a971892926b813b2691300916cf8ab0b076b429ea569cebab005', 'HISTORY_CANDIDATE_SCAN.json': '806641643f90b661409a4251c2a45101954a3a45e38d25f8f646b3e62966a89a', 'RESTORED_PAYLOAD_SCAN.json': '965f6131c1a02e46b640538c8641ac221f8b77ad6d3f39b9b2dd96b441f2664c', 'HISTORY_REFS.json': '78fab6c23c397dc6ff4968110e69eaa8f3e88e057c681d79538fced5f66ca4b2', 'REFRESH_RECEIPT.json': '9ee6595724449c159eca8a757a36c1b2941e49a6f9be65b4079f57631ed39f2e'}
BASE='ac7d19deba256fa9dfe00ebd429c39871b774cb0'
REF_COUNT=378
HISTORY_OBJECTS=74824
HISTORY_BLOBS=25927

class Preregistered(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw={name:(DOC/name).read_bytes() for name in PINS}
        cls.plan=canonical_read(cls.raw['PLAN.json'])

    def test_exact_prospective_files_and_design(self):
        for name,sha in PINS.items():
            self.assertEqual(C.h(self.raw[name]),sha)
        coords=C.check_plan(self.plan)
        self.assertEqual(len(coords),800)
        self.assertEqual(len(self.plan['units']),320)
        self.assertEqual(self.plan['prereg_base_commit'],BASE)
        self.assertEqual(self.plan['disposition'],'PREREGISTRATION_ONLY_NOT_CONSUMED')
        self.assertEqual(self.plan['scientific_verdict'],'NOT_ISSUED')
        self.assertEqual(self.plan['source_lock'],C.SOURCE_LOCK)
        self.assertEqual(self.plan['prior_stopped_reservations'],C.STOPS)
        self.assertEqual(self.plan['gate']['performance'], 'NO_NATIVE_POLICY_GAIN_TEST_DETACHED_RETAINED_AND_RECENT_LAG2_PROBES_ONLY')
        self.assertEqual(self.plan['gate']['primary_descriptive'],'EXTERNAL_ELIGIBLE_ACTUAL_AND_CONDITIONAL_PAID_PERSONAL_FEEDBACK_AFTER_CAPTURE12_SAME_BLOCK_GAP2_RETAINED_PAID_STABLE_BALANCED_SWITCH_SEPARATE_SENSOR_DISAGREEMENT_AND_BLOCK_PROFILE_NO_POOLING_GATE')
        self.assertEqual(self.plan['gate']['engineering_feedback_coverage'], 'MINIMUM_8_SETTLED_FORECASTS_4_PAIRS_PER_CELL_DESCRIPTIVE_NO_ADAPTIVE_GATE')
        self.assertEqual(self.plan['gate']['retry'],False)
        self.assertEqual(candidate_bytes(self.plan),self.raw['COORDINATE_CANDIDATE.json'])
        from tools.i3_origin_personal_perceptual_gap_two_retained_paid_dev.schedule_structures import design as structures,canon as structural_canon
        self.assertEqual(C.h(structural_canon(structures())),'e99ba9a2e03d0593285e3028b74744d00cbaea0de5832a8a238266b034334276')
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
        self.assertEqual(ns,'8a3b1c4e1223f97b81a5251f36e8f16a73ac872c3209b3856450e3c4e1ea0f58')
        self.assertEqual(len(prior_refs()),72)
        refresh=canonical_read(self.raw['REFRESH_RECEIPT.json'])
        self.assertEqual(refresh['status'],'VERIFIED_BEFORE_AFTER_AND_RETAINED')
        self.assertEqual(refresh['reviewed_main'],BASE)
        self.assertEqual(refresh['heads_tags'],REF_COUNT)
        self.assertEqual(refresh['pull_heads'],1489)
        history=canonical_read(self.raw['HISTORY_CANDIDATE_SCAN.json'])
        self.assertEqual(refresh['head_map_sha256'],history['reviewed_live_ref_snapshot_sha256'])
        self.assertEqual(refresh['all_local_refs_sha256'],history['retained_refs_sha256'])
        payload=canonical_read(self.raw['RESTORED_PAYLOAD_SCAN.json'])
        self.assertEqual(history['global_freshness'],'NOT_ESTABLISHED')
        self.assertEqual(payload['global_freshness'],'NOT_ESTABLISHED')
        self.assertEqual(history['matching_blob_ids'],[])
        self.assertEqual(payload['matches'],[])
        self.assertEqual(payload['coordinate_conflicts'],[])
        self.assertEqual(payload['prior_coordinates'],6384)
        self.assertEqual(sum(x['consumed_coordinates'] for x in payload['stopped_reservations']),640)
        self.assertEqual(len(payload['stopped_reservations']),3)
        self.assertTrue(all(x['native_lives']==0 and x['consumed_coordinates'] in (160,320) for x in payload['stopped_reservations']))
        self.assertEqual(payload['totals'],{'decoded_original_bytes': 1944045157, 'decoded_originals': 2368, 'stored_bytes': 342463075, 'stored_files': 12744})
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
