"""Verify the exact prospective files, without claim or native exposure."""
from pathlib import Path
import copy
import unittest
from tools.i3_origin_marginal_prevalence_dev import contract as C
from tools.i3_origin_marginal_prevalence_dev.design import design
from tools.i3_origin_marginal_prevalence_dev.prepare_claim import canonical_read,verify_reports,candidate_bytes,prior_refs
from tools.i3_origin_marginal_prevalence_dev.scan_history import validate_refs

REPO=Path(__file__).resolve().parents[2]
DOC=REPO/C.STUDY
PINS={'PLAN.json': '0615c1c0276d97f1e3399fac5b1d5a66afc7a88e5a32912c6e37b1b663e06c09', 'COORDINATE_CANDIDATE.json': '85f92715a13a3d50bf76e85c91dcfae7a59c21be2befd2438edb4150b5d5fed1', 'HISTORY_CANDIDATE_SCAN.json': '177ff32f1d44c599e133e1a07563ec1e5ef0f282b91e663b3a81c029146e081c', 'RESTORED_PAYLOAD_SCAN.json': '0dd668b460e39d7dec880625a557e897890470cb5474a9afda90a8faacd06e30', 'HISTORY_REFS.json': '9b479b6ea1738007ca999d86ab2463189452c863bb1ca4c292364ec78f47e5eb', 'REFRESH_RECEIPT.json': 'f44d7aafa39e1a36b5406f598ae5cc3987fe771667d0656b7f31cab2956bf8ef'}
BASE='5e39a38f1e46f270f45fe5755e5142ece9bb115c'
REF_COUNT=349
HISTORY_OBJECTS=61194
HISTORY_BLOBS=16199

class Preregistered(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw={name:(DOC/name).read_bytes() for name in PINS}
        cls.plan=canonical_read(cls.raw['PLAN.json'])

    def test_exact_prospective_files_and_design(self):
        for name,sha in PINS.items():
            self.assertEqual(C.h(self.raw[name]),sha)
        coords=C.check_plan(self.plan)
        self.assertEqual(len(coords),240)
        self.assertEqual(len(self.plan['units']),96)
        self.assertEqual(self.plan['prereg_base_commit'],BASE)
        self.assertEqual(self.plan['disposition'],'PREREGISTRATION_ONLY_NOT_CONSUMED')
        self.assertEqual(self.plan['scientific_verdict'],'NOT_ISSUED')
        self.assertEqual(self.plan['source_lock'],C.SOURCE_LOCK)
        self.assertEqual(self.plan['prior_stopped_reservations'],C.STOPS)
        self.assertEqual(self.plan['gate']['performance'],'NOT_TESTED')
        self.assertEqual(self.plan['gate']['primary_descriptive'],'BETA11_MARGINAL_VS_BASELINE_AND_CONSTANT_SAME_SUPPORTED_PLANNED_ROWS_BY_PREVALENCE_AND_BLOCK')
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
        self.assertEqual(ns,'683f64d870b7336eba4af2d7a02af31ebc406572d2b634406df92244f555b39a')
        self.assertEqual(len(prior_refs()),44)
        refresh=canonical_read(self.raw['REFRESH_RECEIPT.json'])
        self.assertEqual(refresh['status'],'VERIFIED_BEFORE_AFTER_AND_RETAINED')
        self.assertEqual(refresh['reviewed_main'],BASE)
        self.assertEqual(refresh['heads_tags'],REF_COUNT)
        self.assertEqual(refresh['pull_heads'],1444)
        history=canonical_read(self.raw['HISTORY_CANDIDATE_SCAN.json'])
        self.assertEqual(refresh['head_map_sha256'],history['reviewed_live_ref_snapshot_sha256'])
        self.assertEqual(refresh['all_local_refs_sha256'],history['retained_refs_sha256'])
        payload=canonical_read(self.raw['RESTORED_PAYLOAD_SCAN.json'])
        self.assertEqual(history['global_freshness'],'NOT_ESTABLISHED')
        self.assertEqual(payload['global_freshness'],'NOT_ESTABLISHED')
        self.assertEqual(history['matching_blob_ids'],[])
        self.assertEqual(payload['matches'],[])
        self.assertEqual(payload['coordinate_conflicts'],[])
        self.assertEqual(payload['prior_coordinates'],1984)
        self.assertEqual(len(payload['stopped_reservations']),2)
        self.assertTrue(all(x['native_lives']==0 and x['consumed_coordinates']==160 for x in payload['stopped_reservations']))
        self.assertEqual(payload['totals'],{'stored_files':3664,'stored_bytes':86023714,'decoded_originals':736,'decoded_original_bytes':504167700})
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
