"""Verify the exact prospective files, without claim or native exposure."""
from pathlib import Path
import copy
import unittest
from tools.i3_origin_truth_cohort import contract as C
from tools.i3_origin_truth_dev.design import design
from tools.i3_origin_truth_cohort.prepare_claim import canonical_read,verify_reports,candidate_bytes,prior_refs
from tools.i3_origin_truth_cohort.scan_history import validate_refs

REPO=Path(__file__).resolve().parents[2]
DOC=REPO/C.STUDY
PINS={'PLAN.json': '00bdce4e8100bddd564635463bba4eee4be439ea1b556bec9e08c14596c8d9c1', 'COORDINATE_CANDIDATE.json': '18b83b806ba3acddf8acb9bcf37278da6aadad57d1deda8c288050cd734d76cd', 'HISTORY_CANDIDATE_SCAN.json': 'b12867bee8702e4eb0d0e035c89750a4dee49d5f9e390a3c795e63eb3a164d56', 'RESTORED_PAYLOAD_SCAN.json': '390e541ddbab21a024ab8c30ade7170f0a10dee1ecec7269a439739af40ae60b', 'HISTORY_REFS.json': '31d410affbc80b611263b436a5ecd456d7d05f78c3112adca785e87a982f5e42'}
BASE='7d4a40e5f933fb87a456d7bdb9f0525fd8824a69'
REF_COUNT=333
HISTORY_OBJECTS=57553
HISTORY_BLOBS=13721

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
        self.assertEqual(ns,'b7fb0b3ec7bfead3ef4e2074232a36ecff4db1c544871a96503349b1c3be955c')
        self.assertEqual(len(prior_refs()),28)
        history=canonical_read(self.raw['HISTORY_CANDIDATE_SCAN.json'])
        payload=canonical_read(self.raw['RESTORED_PAYLOAD_SCAN.json'])
        self.assertEqual(history['global_freshness'],'NOT_ESTABLISHED')
        self.assertEqual(payload['global_freshness'],'NOT_ESTABLISHED')
        self.assertEqual(history['matching_blob_ids'],[])
        self.assertEqual(payload['matches'],[])
        self.assertEqual(payload['coordinate_conflicts'],[])
        self.assertEqual(payload['totals'],{'stored_files':1504,'stored_bytes':27616077,'decoded_originals':352,'decoded_original_bytes':176651206})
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
