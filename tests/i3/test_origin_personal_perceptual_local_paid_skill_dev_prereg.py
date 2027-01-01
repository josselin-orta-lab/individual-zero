"""Exact prospective preregistration pins only; no native or external write."""
import json,unittest
from pathlib import Path
from tools.i3_origin_personal_perceptual_local_paid_skill_dev import contract as C
from tools.i3_origin_personal_perceptual_local_paid_skill_dev.prepare_claim import canonical_read,verify_reports,candidate_bytes,prior_refs
from tools.i3_origin_personal_perceptual_local_paid_skill_dev.design import design
from tools.i3_origin_personal_perceptual_local_paid_skill_dev.schedule_structures import design as structure
ROOT=Path(__file__).resolve().parents[2]
DOC=ROOT/C.STUDY
PINS={'PLAN.json': 'bccd24ee808984c4d27007de86b6bc51ef04ce2f02bed11772105fbff7005efd', 'COORDINATE_CANDIDATE.json': '15e309b89f7d4b7528667dd033076556f0d89646e089f15e4968ccbc592e6eff', 'HISTORY_CANDIDATE_SCAN.json': '8bdd1df31996a651c909eca44c72d6127284711e79259c59cc8b55d6f820df60', 'RESTORED_PAYLOAD_SCAN.json': 'db9e5afff60ebc749bf558a55045cc169577f33ae749c1721789dba9966dcf66', 'HISTORY_REFS.json': '59b60be68dddddfd57884d233d745eb04ab41df7b2adf301b0d00dbb59fd08fc', 'REFRESH_RECEIPT.json': '737550e8d805dfed06443c2dd933b8522fb90d0c860d3400a74c417232f7d105'}
BASE='b964aeed825b733899cbb7028647e7e6bfaf3492'
REF_COUNT=380
HISTORY_OBJECTS=77359
HISTORY_BLOBS=27768
PULL_COUNT=1493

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
        self.assertEqual(C.h(C.canon(structure())+b'\n'),'3e6038fce562e3d3dec0b245b1d6803f9bd5410c58831255057b58a6867cd4c6')
        self.assertEqual(self.plan['gate'],C.GATE)
        self.assertEqual(self.plan['scientific_verdict'],'NOT_ISSUED')
    def test_exact_scopes_and_totals(self):
        r,cs,ns=verify_reports(self.plan,self.raw['HISTORY_CANDIDATE_SCAN.json'],self.raw['RESTORED_PAYLOAD_SCAN.json'],self.raw['HISTORY_REFS.json'])
        self.assertEqual((len(r),len(prior_refs())),(REF_COUNT,74))
        self.assertEqual(r['refs/heads/main'],BASE)
        self.assertEqual(cs,'15e309b89f7d4b7528667dd033076556f0d89646e089f15e4968ccbc592e6eff')
        self.assertEqual(ns,'15581b849760fae233b935b7948864c8c4744464500a0269b90250ba33f8f517')
        h=canonical_read(self.raw['HISTORY_CANDIDATE_SCAN.json']);p=canonical_read(self.raw['RESTORED_PAYLOAD_SCAN.json']);f=canonical_read(self.raw['REFRESH_RECEIPT.json'])
        self.assertEqual((h['reachable_objects'],h['blob_count'],f['pull_heads']),(HISTORY_OBJECTS,HISTORY_BLOBS,PULL_COUNT))
        self.assertEqual(p['totals'],{'stored_files':14512,'stored_bytes':395536300,'decoded_originals':2688,'decoded_original_bytes':2244244998})
        self.assertEqual(p['prior_coordinates'],7184);self.assertEqual(p['matches'],[]);self.assertEqual(p['coordinate_conflicts'],[])
        self.assertEqual(f['head_map_sha256'],h['reviewed_live_ref_snapshot_sha256'])
        self.assertEqual(f['all_local_refs_sha256'],h['retained_refs_sha256'])
    def test_bad_history_refuses(self):
        d=canonical_read(self.raw['HISTORY_CANDIDATE_SCAN.json']);d['matching_blob_ids']=['0'*40]
        with self.assertRaises((ValueError,TypeError,KeyError,PermissionError)):
            verify_reports(self.plan,C.canon(d)+b'\n',self.raw['RESTORED_PAYLOAD_SCAN.json'],self.raw['HISTORY_REFS.json'])
if __name__=='__main__':unittest.main()
