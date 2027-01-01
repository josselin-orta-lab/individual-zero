"""Exact prospective preregistration pins only; no native or external write."""
import json,unittest
from pathlib import Path
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev import contract as C
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev.prepare_claim import canonical_read,verify_reports,candidate_bytes,prior_refs
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev.design import design
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev.schedule_structures import design as structure
ROOT=Path(__file__).resolve().parents[2]
DOC=ROOT/C.STUDY
PINS={'PLAN.json': 'feafacf9c145ff85cab82c8daee880ba32fbb540ebd9df9d199ef86bd0fdbb9b', 'COORDINATE_CANDIDATE.json': '6a33146d1278579ac710d8d89eb28d0e28bb71b3f275a4543d8d7f64af703010', 'HISTORY_CANDIDATE_SCAN.json': 'a630315f634fd9b2a15f652f25e8327aca3bf3c621a23131f0c36a0b10221133', 'RESTORED_PAYLOAD_SCAN.json': 'f2044bcb78fcbcf1bb4e64840e75ac24d5e394ed3475cadc57f19a3c6235affa', 'HISTORY_REFS.json': '9c16dd3e36d78b7e7e3cbf3dfe6f3f6f644f788e0b25e00d38b64648ee0ecb6d', 'REFRESH_RECEIPT.json': '0fde3d5ab095cc67c4b4a2ed9f6de67214f7410962b62645465314399da28935', 'PAYLOAD_REVIEW_RECEIPT.json': 'b55673a3dadbf38e69038890d05b501972b891ddafa0b0c8894a86fea188d978'}
BASE='e93eb0c00816eb9f7ce8563bc80552f8185df264'
REF_COUNT=382
HISTORY_OBJECTS=77493
HISTORY_BLOBS=27837
PULL_COUNT=1498

class Prereg(unittest.TestCase):
    def setUp(self):
        self.raw={n:(DOC/n).read_bytes() for n in PINS}
        self.plan=canonical_read(self.raw['PLAN.json'])
    def test_exact_pins_design_and_candidate(self):
        self.assertEqual({n:C.h(b) for n,b in self.raw.items()},PINS)
        self.assertEqual(self.plan['prereg_base_commit'],BASE)
        self.assertEqual(len(C.check_plan(self.plan)),1600)
        self.assertEqual(len(self.plan['units']),640)
        self.assertEqual(candidate_bytes(self.plan),self.raw['COORDINATE_CANDIDATE.json'])
        self.assertEqual(C.h(C.canon(design())+b'\n'),C.DESIGN_SHA)
        self.assertEqual(C.h(C.canon(structure())+b'\n'),'33c068bf75a18d9cbd4e795157fff5a40225afc5f819ec137012cd5fa92fa687')
        self.assertEqual(self.plan['gate'],C.GATE)
        self.assertEqual(self.plan['scientific_verdict'],'NOT_ISSUED')
    def test_exact_scopes_and_totals(self):
        r,cs,ns=verify_reports(self.plan,self.raw['HISTORY_CANDIDATE_SCAN.json'],self.raw['RESTORED_PAYLOAD_SCAN.json'],self.raw['HISTORY_REFS.json'])
        self.assertEqual((len(r),len(prior_refs())),(REF_COUNT,76))
        self.assertEqual(r['refs/heads/main'],BASE)
        self.assertEqual(cs,'6a33146d1278579ac710d8d89eb28d0e28bb71b3f275a4543d8d7f64af703010')
        self.assertEqual(ns,'31854d5977309545d585ca322937aeef7e14abde67320c7343ed90e4f2738f44')
        h=canonical_read(self.raw['HISTORY_CANDIDATE_SCAN.json']);p=canonical_read(self.raw['RESTORED_PAYLOAD_SCAN.json']);f=canonical_read(self.raw['REFRESH_RECEIPT.json'])
        self.assertEqual((h['reachable_objects'],h['blob_count'],f['pull_heads']),(HISTORY_OBJECTS,HISTORY_BLOBS,PULL_COUNT))
        self.assertEqual(p['totals'],{'stored_files':14512,'stored_bytes':395536300,'decoded_originals':2688,'decoded_original_bytes':2244244998})
        self.assertEqual(p['prior_coordinates'],8784);self.assertEqual(p['matches'],[]);self.assertEqual(p['coordinate_conflicts'],[])
        self.assertEqual(f['head_map_sha256'],h['reviewed_live_ref_snapshot_sha256'])
        self.assertEqual(f['all_local_refs_sha256'],h['retained_refs_sha256'])
    def test_bad_history_refuses(self):
        d=canonical_read(self.raw['HISTORY_CANDIDATE_SCAN.json']);d['matching_blob_ids']=['0'*40]
        with self.assertRaises((ValueError,TypeError,KeyError,PermissionError)):
            verify_reports(self.plan,C.canon(d)+b'\n',self.raw['RESTORED_PAYLOAD_SCAN.json'],self.raw['HISTORY_REFS.json'])
if __name__=='__main__':unittest.main()
