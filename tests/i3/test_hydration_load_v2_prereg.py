"""Verify the exact prospective files, without claim or native exposure."""
from pathlib import Path
import copy
import unittest
from tools.i3_hydration_load_v2_dev import contract as C
from tools.i3_hydration_load_v2_dev.design import design
from tools.i3_hydration_load_v2_dev.prepare_claim import canonical_read,verify_reports,candidate_bytes,prior_refs
from tools.i3_hydration_load_v2_dev.scan_history import validate_refs

REPO=Path(__file__).resolve().parents[2]
DOC=REPO/C.STUDY
PINS={'PLAN.json': '054e3f907d1933eb6d67e8ca3b64b06c9cbc3782452f1aa5dcbb3e85afe2e552', 'COORDINATE_CANDIDATE.json': '875d3ce8a3cc410c695af35e2e2b8b274c56287d73c9933f0bd09cbda152d4c8', 'HISTORY_CANDIDATE_SCAN.json': '80162e6dcf6b20b88a4efb8bc25012c14cc148b0727006f5302495dd19e00b6f', 'RESTORED_PAYLOAD_SCAN.json': '7e1823126e5c8cc2f9a08c7271c699719e05767a50befc7aaaf88bc936d695c7', 'HISTORY_REFS.json': 'ef145c5dc063f397ac9aa880503b2c4841f6b81a1f25dcc82db549e8cfd5ce2e'}
BASE='13db228b2dfe063568104a087dd61d95b7cf2949'
REF_COUNT=337
HISTORY_OBJECTS=58193
HISTORY_BLOBS=14144

class Preregistered(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw={name:(DOC/name).read_bytes() for name in PINS}
        cls.plan=canonical_read(cls.raw['PLAN.json'])

    def test_exact_five_prospective_files_and_design(self):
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
        self.assertEqual(ns,'0f83804f2035c1cc8e144b7f89341a7eb5ea3ad4c68249183f63023351c862f5')
        self.assertEqual(len(prior_refs()),32)
        history=canonical_read(self.raw['HISTORY_CANDIDATE_SCAN.json'])
        payload=canonical_read(self.raw['RESTORED_PAYLOAD_SCAN.json'])
        self.assertEqual(history['global_freshness'],'NOT_ESTABLISHED')
        self.assertEqual(payload['global_freshness'],'NOT_ESTABLISHED')
        self.assertEqual(history['matching_blob_ids'],[])
        self.assertEqual(payload['matches'],[])
        self.assertEqual(payload['coordinate_conflicts'],[])
        self.assertEqual(payload['prior_coordinates'],1024)
        self.assertEqual(payload['stopped_reservations'][0]['native_lives'],0)
        self.assertEqual(payload['stopped_reservations'][0]['consumed_coordinates'],160)
        self.assertEqual(payload['totals'],{'stored_files':1864,'stored_bytes':35504315,'decoded_originals':416,'decoded_original_bytes':230496191})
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
