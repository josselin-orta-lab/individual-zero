"""Verify the exact prospective files, without claim or native exposure."""
from pathlib import Path
import copy
import unittest
from tools.i3_origin_marginal_fresh_switch_agreement_dev import contract as C
from tools.i3_origin_marginal_fresh_switch_agreement_dev.design import design
from tools.i3_origin_marginal_fresh_switch_agreement_dev.prepare_claim import canonical_read,verify_reports,candidate_bytes,prior_refs
from tools.i3_origin_marginal_fresh_switch_agreement_dev.scan_history import validate_refs

REPO=Path(__file__).resolve().parents[2]
DOC=REPO/C.STUDY
PINS={'PLAN.json': '317c1148f79bbbc85dd7edd8a21653affb7b16766b94a930fcb08d627fd3501c', 'COORDINATE_CANDIDATE.json': '01c12db5b274a867df0efe72e20a6a40bbb93385cc72afe68c73948ac3544b18', 'HISTORY_CANDIDATE_SCAN.json': '07a2a13b8cca29398cffcacbf53303596cbfa37094fc4e1b0017591b61f53a4c', 'RESTORED_PAYLOAD_SCAN.json': 'b7a075278fae52de0085e4653ecb3f7b963932aa9af219b379c14935d1a4d5b5', 'HISTORY_REFS.json': '652a7fc68897116e65f2d6952ddd9d2bf89bd092dcbd9b867300d3e1445d98d9', 'REFRESH_RECEIPT.json': 'c8a07f4dc1c7a1985c6938ca33e0c1037c27c4595b5c2f7943c5effc24597f2e'}
BASE='63747700fc5a2a6b8438e4d564c6252366a55f0b'
REF_COUNT=365
HISTORY_OBJECTS=68386
HISTORY_BLOBS=21317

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
        self.assertEqual(self.plan['gate']['primary_descriptive'],'DETACHED_NEWEST_TWO_DISJOINT_PAID_RING8_BETA11_POST_SWITCH_BOTH_SAME_BLOCK_GAP3_BY_PROFILE_AND_BLOCK_INCLUDE_ZERO_SUPPORT_NO_POOLING_GATE')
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
        self.assertEqual(ns,'a7d17619f5d0266c4f3456c952a9e9346bf32306e27e6686b0ab9baef128fdaf')
        self.assertEqual(len(prior_refs()),60)
        refresh=canonical_read(self.raw['REFRESH_RECEIPT.json'])
        self.assertEqual(refresh['status'],'VERIFIED_BEFORE_AFTER_AND_RETAINED')
        self.assertEqual(refresh['reviewed_main'],BASE)
        self.assertEqual(refresh['heads_tags'],REF_COUNT)
        self.assertEqual(refresh['pull_heads'],1468)
        history=canonical_read(self.raw['HISTORY_CANDIDATE_SCAN.json'])
        self.assertEqual(refresh['head_map_sha256'],history['reviewed_live_ref_snapshot_sha256'])
        self.assertEqual(refresh['all_local_refs_sha256'],history['retained_refs_sha256'])
        payload=canonical_read(self.raw['RESTORED_PAYLOAD_SCAN.json'])
        self.assertEqual(history['global_freshness'],'NOT_ESTABLISHED')
        self.assertEqual(payload['global_freshness'],'NOT_ESTABLISHED')
        self.assertEqual(history['matching_blob_ids'],[])
        self.assertEqual(payload['matches'],[])
        self.assertEqual(payload['coordinate_conflicts'],[])
        self.assertEqual(payload['prior_coordinates'],4464)
        self.assertEqual(sum(x['consumed_coordinates'] for x in payload['stopped_reservations']),640)
        self.assertEqual(len(payload['stopped_reservations']),3)
        self.assertTrue(all(x['native_lives']==0 and x['consumed_coordinates'] in (160,320) for x in payload['stopped_reservations']))
        self.assertEqual(payload['totals'],{'stored_files':8472,'stored_bytes':216948419,'decoded_originals':1600,'decoded_original_bytes':1236919593})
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
