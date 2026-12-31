"""Verify the exact prospective files, without claim or native exposure."""
from pathlib import Path
import copy
import unittest
from tools.i3_alternative_content_dev import contract as C
from tools.i3_alternative_content_dev.design import design
from tools.i3_alternative_content_dev.prepare_claim import canonical_read,verify_reports,candidate_bytes,prior_refs
from tools.i3_alternative_content_dev.scan_history import validate_refs

REPO=Path(__file__).resolve().parents[2]
DOC=REPO/C.STUDY
PINS={
    'PLAN.json':'74660835c071e2e44007c27add5e8c25685310f7111554fb72fc9d2c377011e8',
    'COORDINATE_CANDIDATE.json':'767889b6de7f3641497465a3e988d53f2f1a1bbcc0960eddc4aa44acb61d6936',
    'HISTORY_CANDIDATE_SCAN.json':'473cc29c8d45fa379ace30246dcc4276fa362b04b263a3e5d35fc1b8ebc64f46',
    'RESTORED_PAYLOAD_SCAN.json':'5a06dcf3411574b3c0e56b0b60ad0ffaeb49a19f6fd5964a3d1db8e98c230bb5',
    'HISTORY_REFS.json':'82c2b132c9f908c9e8018cf6bfdd21995d8d71fb96c2f8e151c3c152daea092f',
}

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
        self.assertEqual(self.plan['prereg_base_commit'],'92f04704a0a5f677b3acf8903d69661159f7c0cf')
        self.assertEqual(self.plan['disposition'],'PREREGISTRATION_ONLY_NOT_CONSUMED')
        self.assertEqual(self.plan['scientific_verdict'],'NOT_ISSUED')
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
        self.assertEqual(len(refs),331)
        self.assertEqual(cs,PINS['COORDINATE_CANDIDATE.json'])
        self.assertEqual(ns,'d2bf1b5c98b7dc4e57f170fdb0978db7b9c2d684cd091d5b958658fc14849940')
        self.assertEqual(len(prior_refs()),26)
        history=canonical_read(self.raw['HISTORY_CANDIDATE_SCAN.json'])
        payload=canonical_read(self.raw['RESTORED_PAYLOAD_SCAN.json'])
        self.assertEqual(history['global_freshness'],'NOT_ESTABLISHED')
        self.assertEqual(payload['global_freshness'],'NOT_ESTABLISHED')
        self.assertEqual(history['matching_blob_ids'],[])
        self.assertEqual(payload['matches'],[])
        self.assertEqual(payload['coordinate_conflicts'],[])
        self.assertEqual(payload['totals'],{'stored_files':1144,'stored_bytes':20248672,'decoded_originals':288,'decoded_original_bytes':123772964})
        self.assertEqual(history['reachable_objects'],56975)
        self.assertEqual(history['blob_count'],13328)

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
