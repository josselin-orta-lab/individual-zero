"""Verify the exact prospective files, without claim or native exposure."""
from pathlib import Path
import copy
import unittest
from tools.i3_stock_predictability_dev import contract as C
from tools.i3_stock_predictability_dev.design import design
from tools.i3_stock_predictability_dev.prepare_claim import canonical_read,verify_reports,candidate_bytes,prior_refs
from tools.i3_stock_predictability_dev.scan_history import validate_refs

REPO=Path(__file__).resolve().parents[2]
DOC=REPO/C.STUDY
PINS={'PLAN.json': '6db23cee0fa4011114bc48a3a7e40197ca069d5c1994b91f5ec30564dd935353', 'COORDINATE_CANDIDATE.json': '0b5d57100d0eea07fc09e7d1eb0c6569f33a4c2b4f4efbb41f8a697b75f12c71', 'HISTORY_CANDIDATE_SCAN.json': '6bba47c566560aec1bb76a09d879f5d188a7be23e3cf1cb5802a78014237148d', 'RESTORED_PAYLOAD_SCAN.json': 'a684f1fa38073261790d248b64f4266109334baa4ffbabd5a4db05bc90261c9a', 'HISTORY_REFS.json': 'd9f3f342e2ec66846af517fcb82840327eea3b80000d12f48d03a052191f11a1', 'REFRESH_RECEIPT.json': '200d5ab4f327e71c2b72f608908e72647bfd59b9d6ca3736bf0de77716a050e0'}
BASE='384c49ff6c6a64649819babe47fd4ddc2e87f20d'
REF_COUNT=339
HISTORY_OBJECTS=58765
HISTORY_BLOBS=14547

class Preregistered(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw={name:(DOC/name).read_bytes() for name in PINS}
        cls.plan=canonical_read(cls.raw['PLAN.json'])

    def test_exact_prospective_files_and_design(self):
        for name,sha in PINS.items():
            self.assertEqual(C.h(self.raw[name]),sha)
        coords=C.check_plan(self.plan)
        self.assertEqual(len(coords),160)
        self.assertEqual(len(self.plan['units']),64)
        self.assertEqual(self.plan['prereg_base_commit'],BASE)
        self.assertEqual(self.plan['disposition'],'PREREGISTRATION_ONLY_NOT_CONSUMED')
        self.assertEqual(self.plan['scientific_verdict'],'NOT_ISSUED')
        self.assertEqual(self.plan['source_lock'],C.SOURCE_LOCK)
        self.assertEqual(self.plan['prior_stopped_reservations'],[C.STOP])
        self.assertEqual(self.plan['gate']['performance'],'NOT_TESTED')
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
        self.assertEqual(ns,'b3f81f09291cc57da9e1f184212ed3b2006ee5ca1ff62f1fb9fd154caaa535c7')
        self.assertEqual(len(prior_refs()),34)
        refresh=canonical_read(self.raw['REFRESH_RECEIPT.json'])
        self.assertEqual(refresh['status'],'VERIFIED_BEFORE_AFTER_AND_RETAINED')
        self.assertEqual(refresh['reviewed_main'],BASE)
        self.assertEqual(refresh['heads_tags'],REF_COUNT)
        self.assertEqual(refresh['pull_heads'],1426)
        history=canonical_read(self.raw['HISTORY_CANDIDATE_SCAN.json'])
        self.assertEqual(refresh['head_map_sha256'],history['reviewed_live_ref_snapshot_sha256'])
        self.assertEqual(refresh['all_local_refs_sha256'],history['retained_refs_sha256'])
        payload=canonical_read(self.raw['RESTORED_PAYLOAD_SCAN.json'])
        self.assertEqual(history['global_freshness'],'NOT_ESTABLISHED')
        self.assertEqual(payload['global_freshness'],'NOT_ESTABLISHED')
        self.assertEqual(history['matching_blob_ids'],[])
        self.assertEqual(payload['matches'],[])
        self.assertEqual(payload['coordinate_conflicts'],[])
        self.assertEqual(payload['prior_coordinates'],1184)
        self.assertEqual(payload['stopped_reservations'][0]['native_lives'],0)
        self.assertEqual(payload['stopped_reservations'][0]['consumed_coordinates'],160)
        self.assertEqual(payload['totals'],{'stored_files':2224,'stored_bytes':45431489,'decoded_originals':480,'decoded_original_bytes':284413150})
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
