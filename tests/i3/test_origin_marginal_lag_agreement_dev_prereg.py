"""Verify the exact prospective files, without claim or native exposure."""
from pathlib import Path
import copy
import unittest
from tools.i3_origin_marginal_lag_agreement_dev import contract as C
from tools.i3_origin_marginal_lag_agreement_dev.design import design
from tools.i3_origin_marginal_lag_agreement_dev.prepare_claim import canonical_read,verify_reports,candidate_bytes,prior_refs
from tools.i3_origin_marginal_lag_agreement_dev.scan_history import validate_refs

REPO=Path(__file__).resolve().parents[2]
DOC=REPO/C.STUDY
PINS={'PLAN.json': 'bff234161faac7a4dc2768d86afa461ba60c669fe3e29cab4b73a45104e74fa5', 'COORDINATE_CANDIDATE.json': '9cbc4a5e123ea4a6d7b9a409a05b4c10ec328b1f63f5e3f5468c87682f46f3e8', 'HISTORY_CANDIDATE_SCAN.json': 'fd0267ddce09e5ed620b2bdd0daed60edc4ae65f7cc6ec5bb8c5603d35670d1f', 'RESTORED_PAYLOAD_SCAN.json': '0017c046b5fa46568c1ed2e7473e3edc23e573441bf0171a60070e1574bf460a', 'HISTORY_REFS.json': '0a9ae3d3a816a33b27898fe511a509eebb0ba9ef9cfb01509af7a72eff89bf9a', 'REFRESH_RECEIPT.json': '5a3d3f1ded7167f8e24c4cd6fb03ebd398fbd5638c8d0f06f52b3bbf8f2a56c1'}
BASE='0388b3828cde50a9295a04567590deafbb47be04'
REF_COUNT=359
HISTORY_OBJECTS=66191
HISTORY_BLOBS=19764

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
        self.assertEqual(self.plan['gate']['primary_descriptive'],'DETACHED_PAID_RING8_AGREEMENT_BETA11_GAP3_WITHIN_CAPTURE_BLOCK_BY_PROFILE_AND_BLOCK_SAME_ACTUAL_LABELS_INCLUDE_ZERO_SUPPORT')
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
        self.assertEqual(ns,'a72dffaa2c2f34389581582984aebc43f3f01f5794a7659a31148921658d00e2')
        self.assertEqual(len(prior_refs()),54)
        refresh=canonical_read(self.raw['REFRESH_RECEIPT.json'])
        self.assertEqual(refresh['status'],'VERIFIED_BEFORE_AFTER_AND_RETAINED')
        self.assertEqual(refresh['reviewed_main'],BASE)
        self.assertEqual(refresh['heads_tags'],REF_COUNT)
        self.assertEqual(refresh['pull_heads'],1459)
        history=canonical_read(self.raw['HISTORY_CANDIDATE_SCAN.json'])
        self.assertEqual(refresh['head_map_sha256'],history['reviewed_live_ref_snapshot_sha256'])
        self.assertEqual(refresh['all_local_refs_sha256'],history['retained_refs_sha256'])
        payload=canonical_read(self.raw['RESTORED_PAYLOAD_SCAN.json'])
        self.assertEqual(history['global_freshness'],'NOT_ESTABLISHED')
        self.assertEqual(payload['global_freshness'],'NOT_ESTABLISHED')
        self.assertEqual(history['matching_blob_ids'],[])
        self.assertEqual(payload['matches'],[])
        self.assertEqual(payload['coordinate_conflicts'],[])
        self.assertEqual(payload['prior_coordinates'],3504)
        self.assertEqual(len(payload['stopped_reservations']),2)
        self.assertTrue(all(x['native_lives']==0 and x['consumed_coordinates']==160 for x in payload['stopped_reservations']))
        self.assertEqual(payload['totals'],{'stored_files':7048,'stored_bytes':178039758,'decoded_originals':1344,'decoded_original_bytes':1019297380})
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
