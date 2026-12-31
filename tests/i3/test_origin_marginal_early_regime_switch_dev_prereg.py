"""Verify the exact prospective files, without claim or native exposure."""
from pathlib import Path
import copy
import unittest
from tools.i3_origin_marginal_early_regime_switch_dev import contract as C
from tools.i3_origin_marginal_early_regime_switch_dev.design import design
from tools.i3_origin_marginal_early_regime_switch_dev.prepare_claim import canonical_read,verify_reports,candidate_bytes,prior_refs
from tools.i3_origin_marginal_early_regime_switch_dev.scan_history import validate_refs

REPO=Path(__file__).resolve().parents[2]
DOC=REPO/C.STUDY
PINS={'PLAN.json': '3f724ca8a57f4b3ba9ffa12955e4ad0b8064138c4e9846d9e953db7052918a1a', 'COORDINATE_CANDIDATE.json': '93bcb95718dd0accb2b5e5353a67eebb41dc7a1bdbebcb9194f91fab6108d2de', 'HISTORY_CANDIDATE_SCAN.json': '88dcc58481bc23d227d962f7d80b12beffcff95bdaf319dc79f5111d2fcb6ddc', 'RESTORED_PAYLOAD_SCAN.json': 'd4670dcf66bf8d73d4256dfcf9cc8d2213c2f9bd1fb3a6763ef04261d9419ceb', 'HISTORY_REFS.json': '4fcd835d9943aa17088aab12463a9f2ef8a8b0e3f429b3bfe724717252c9564d', 'REFRESH_RECEIPT.json': '70e5a3a57e0c807ce6e7ed91a12d823b3b398d8e8f5b6a9336a6fcf42b100889'}
BASE='6b1b7ba405b0dbfc4a91c758c4811e839bd13e49'
REF_COUNT=353
HISTORY_OBJECTS=63044
HISTORY_BLOBS=17514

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
        self.assertEqual(self.plan['gate']['primary_descriptive'],'BETA11_MARGINAL_VS_BASELINE_AND_CONSTANT_SAME_SUPPORTED_PLANNED_ROWS_BY_REGIME_BLOCK_TARGET_PHASE_AND_RETAINED_PAID_STAMP_RENEWAL')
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
        self.assertEqual(ns,'54eec77487bf063fa3a0b4ba74cf691895061de34b820b7881b0a606cd331678')
        self.assertEqual(len(prior_refs()),48)
        refresh=canonical_read(self.raw['REFRESH_RECEIPT.json'])
        self.assertEqual(refresh['status'],'VERIFIED_BEFORE_AFTER_AND_RETAINED')
        self.assertEqual(refresh['reviewed_main'],BASE)
        self.assertEqual(refresh['heads_tags'],REF_COUNT)
        self.assertEqual(refresh['pull_heads'],1450)
        history=canonical_read(self.raw['HISTORY_CANDIDATE_SCAN.json'])
        self.assertEqual(refresh['head_map_sha256'],history['reviewed_live_ref_snapshot_sha256'])
        self.assertEqual(refresh['all_local_refs_sha256'],history['retained_refs_sha256'])
        payload=canonical_read(self.raw['RESTORED_PAYLOAD_SCAN.json'])
        self.assertEqual(history['global_freshness'],'NOT_ESTABLISHED')
        self.assertEqual(payload['global_freshness'],'NOT_ESTABLISHED')
        self.assertEqual(history['matching_blob_ids'],[])
        self.assertEqual(payload['matches'],[])
        self.assertEqual(payload['coordinate_conflicts'],[])
        self.assertEqual(payload['prior_coordinates'],2544)
        self.assertEqual(len(payload['stopped_reservations']),2)
        self.assertTrue(all(x['native_lives']==0 and x['consumed_coordinates']==160 for x in payload['stopped_reservations']))
        self.assertEqual(payload['totals'],{'stored_files':4912,'stored_bytes':119776741,'decoded_originals':960,'decoded_original_bytes':692050374})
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
