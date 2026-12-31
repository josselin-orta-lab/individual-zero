"""Verify the exact prospective files, without claim or native exposure."""
from pathlib import Path
import copy
import unittest
from tools.i3_origin_personal_feedback_dev import contract as C
from tools.i3_origin_personal_feedback_dev.design import design
from tools.i3_origin_personal_feedback_dev.prepare_claim import canonical_read,verify_reports,candidate_bytes,prior_refs
from tools.i3_origin_personal_feedback_dev.scan_history import validate_refs

REPO=Path(__file__).resolve().parents[2]
DOC=REPO/C.STUDY
PINS={'PLAN.json': '9a7591c10dcb2ce89f5fba529512e90d1155ee10f8ccd22716647dea10964e6b', 'COORDINATE_CANDIDATE.json': '8d5d3439fa1deb059801783ab9a03aa9f3038e20334cbcddba56126995bbf974', 'HISTORY_CANDIDATE_SCAN.json': '6de057b10fba54323eccdb1c5caeac41206c54c20a62618567fc50b4e29e74a8', 'RESTORED_PAYLOAD_SCAN.json': 'cf215ba99917f8551ac71a24e787d365bc994eef2847b9a0dc6be3cfc6b2f27f', 'HISTORY_REFS.json': '2c3be400628f4274d1cf75a3d70bba4dbc67aee05f0c9bb2b46014ae82d72c2e', 'REFRESH_RECEIPT.json': '39ac2d6847dbe1fe8850267ac41c641a646f0ffd1419131e588b13edcbc51b05'}
BASE='4d198811ca76a0957b7702ce96498cc82efaab8c'
REF_COUNT=368
HISTORY_OBJECTS=69476
HISTORY_BLOBS=22089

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
        self.assertEqual(self.plan['gate']['performance'],'NOT_TESTED')
        self.assertEqual(self.plan['gate']['primary_descriptive'],'EXTERNAL_ALL_ACTUAL_AND_CONDITIONAL_PAID_PERSONAL_FEEDBACK_POST_SWITCH_BOTH_SAME_BLOCK_GAP3_SEPARATE_BY_BLOCK_DIRECTION_NO_POOLING_GATE')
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
        self.assertEqual(ns,'8a1d2fe1d248186e8e1d24d1ba8b7357c21ce0d95f68fdb7049754c22d201f54')
        self.assertEqual(len(prior_refs()),62)
        refresh=canonical_read(self.raw['REFRESH_RECEIPT.json'])
        self.assertEqual(refresh['status'],'VERIFIED_BEFORE_AFTER_AND_RETAINED')
        self.assertEqual(refresh['reviewed_main'],BASE)
        self.assertEqual(refresh['heads_tags'],REF_COUNT)
        self.assertEqual(refresh['pull_heads'],1473)
        history=canonical_read(self.raw['HISTORY_CANDIDATE_SCAN.json'])
        self.assertEqual(refresh['head_map_sha256'],history['reviewed_live_ref_snapshot_sha256'])
        self.assertEqual(refresh['all_local_refs_sha256'],history['retained_refs_sha256'])
        payload=canonical_read(self.raw['RESTORED_PAYLOAD_SCAN.json'])
        self.assertEqual(history['global_freshness'],'NOT_ESTABLISHED')
        self.assertEqual(payload['global_freshness'],'NOT_ESTABLISHED')
        self.assertEqual(history['matching_blob_ids'],[])
        self.assertEqual(payload['matches'],[])
        self.assertEqual(payload['coordinate_conflicts'],[])
        self.assertEqual(payload['prior_coordinates'],4784)
        self.assertEqual(sum(x['consumed_coordinates'] for x in payload['stopped_reservations']),640)
        self.assertEqual(len(payload['stopped_reservations']),3)
        self.assertTrue(all(x['native_lives']==0 and x['consumed_coordinates'] in (160,320) for x in payload['stopped_reservations']))
        self.assertEqual(payload['totals'],{'decoded_original_bytes': 1347088232, 'decoded_originals': 1728, 'stored_bytes': 236632967, 'stored_files': 9184})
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
