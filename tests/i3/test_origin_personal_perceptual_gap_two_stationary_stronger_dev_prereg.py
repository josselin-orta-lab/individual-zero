"""Verify the exact prospective files, without claim or native exposure."""
from pathlib import Path
import copy
import unittest
from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev import contract as C
from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev.design import design
from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev.prepare_claim import canonical_read,verify_reports,candidate_bytes,prior_refs
from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev.scan_history import validate_refs

REPO=Path(__file__).resolve().parents[2]
DOC=REPO/C.STUDY
PINS={'PLAN.json': 'fda0fc285936923584c4a727822c7de811cce4b216b19736bc11487d92295c19', 'COORDINATE_CANDIDATE.json': '64feed746c66c7df921854e8c4cab8e491e535ce77e2680733bbceb9f78cf373', 'HISTORY_CANDIDATE_SCAN.json': '3882082549a6f088a20e6e5617eb8b4fe9487cfdc67e7b2d974d37179d10e684', 'RESTORED_PAYLOAD_SCAN.json': '13a8ada27e2156f00b6d60bdf00080afc4aa21acbcc47b91c4c6022b9251e16a', 'HISTORY_REFS.json': '2a85c0aa642bdfc596f2d52bea96e326695c9496692045c148fd23079b77379f', 'REFRESH_RECEIPT.json': 'c56e0e3a65e73fe95389efda5fef46f1eeb0ebd0ee17409601cc02492867e616'}
BASE='4a4c355d17d4a4201f0db6a29389c6cebe2c1ae6'
REF_COUNT=376
HISTORY_OBJECTS=73746
HISTORY_BLOBS=25148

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
        self.assertEqual(self.plan['gate']['primary_descriptive'],'EXTERNAL_ELIGIBLE_ACTUAL_AND_CONDITIONAL_PAID_PERSONAL_FEEDBACK_AFTER_CAPTURE12_SAME_BLOCK_GAP2_STATIONARY_DIRECTION_STRONGER_LATER_SEPARATE_SENSOR_DISAGREEMENT_AND_BLOCK_PROFILE_NO_POOLING_GATE')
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
        self.assertEqual(ns,'e2e75551fb542150a937cee7cfdeb4ed3c3496d71c7c9f17e2e73523c2a98a82')
        self.assertEqual(len(prior_refs()),70)
        refresh=canonical_read(self.raw['REFRESH_RECEIPT.json'])
        self.assertEqual(refresh['status'],'VERIFIED_BEFORE_AFTER_AND_RETAINED')
        self.assertEqual(refresh['reviewed_main'],BASE)
        self.assertEqual(refresh['heads_tags'],REF_COUNT)
        self.assertEqual(refresh['pull_heads'],1486)
        history=canonical_read(self.raw['HISTORY_CANDIDATE_SCAN.json'])
        self.assertEqual(refresh['head_map_sha256'],history['reviewed_live_ref_snapshot_sha256'])
        self.assertEqual(refresh['all_local_refs_sha256'],history['retained_refs_sha256'])
        payload=canonical_read(self.raw['RESTORED_PAYLOAD_SCAN.json'])
        self.assertEqual(history['global_freshness'],'NOT_ESTABLISHED')
        self.assertEqual(payload['global_freshness'],'NOT_ESTABLISHED')
        self.assertEqual(history['matching_blob_ids'],[])
        self.assertEqual(payload['matches'],[])
        self.assertEqual(payload['coordinate_conflicts'],[])
        self.assertEqual(payload['prior_coordinates'],6064)
        self.assertEqual(sum(x['consumed_coordinates'] for x in payload['stopped_reservations']),640)
        self.assertEqual(len(payload['stopped_reservations']),3)
        self.assertTrue(all(x['native_lives']==0 and x['consumed_coordinates'] in (160,320) for x in payload['stopped_reservations']))
        self.assertEqual(payload['totals'],{'decoded_original_bytes': 1825989051, 'decoded_originals': 2240, 'stored_bytes': 321242898, 'stored_files': 12032})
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
