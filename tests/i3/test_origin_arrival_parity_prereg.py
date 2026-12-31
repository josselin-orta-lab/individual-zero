"""Verify the exact prospective files, without claim or native exposure."""
from pathlib import Path
import copy
import unittest
from tools.i3_origin_arrival_dev import contract as C
from tools.i3_origin_arrival_dev.design import design
from tools.i3_origin_arrival_dev.prepare_claim import canonical_read,verify_reports,candidate_bytes,prior_refs
from tools.i3_origin_arrival_dev.scan_history import validate_refs

REPO=Path(__file__).resolve().parents[2]
DOC=REPO/C.STUDY
PINS={'PLAN.json': 'f0f066c2d89813e17de99a8fede74eb6b4c45907923fe191c6e69c0425ae54db', 'COORDINATE_CANDIDATE.json': '2123f81fdd4afcf0b6cb73e33ce761dd0a83e7bcc822d35639c391d6aa174671', 'HISTORY_CANDIDATE_SCAN.json': '228a344f8877baa98147e6b3c994dcd43bad875d0ca030fb1a9df44fd4d41821', 'RESTORED_PAYLOAD_SCAN.json': '4a1c42781f859dd84fceabf10e9415c6cf0d12b7866ebda3d274058ff80b7906', 'HISTORY_REFS.json': '002a1cd035aa74b6e1cfe79aab90d01fc97a26f7db69f0679f8f247b5405370c', 'REFRESH_RECEIPT.json': '96ffc50c38ae7e70303ff850a32fa0f10db942d279a690bf3918218a35ddb9bd'}
BASE='583d3e2522d84e083b102554c0dcf3496f91ad0a'
REF_COUNT=341
HISTORY_OBJECTS=59351
HISTORY_BLOBS=14948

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
        self.assertEqual(ns,'d6af9289947181a96e6ec22191220b3926ca212a2200c33273805927bf46db63')
        self.assertEqual(len(prior_refs()),36)
        refresh=canonical_read(self.raw['REFRESH_RECEIPT.json'])
        self.assertEqual(refresh['status'],'VERIFIED_BEFORE_AFTER_AND_RETAINED')
        self.assertEqual(refresh['reviewed_main'],BASE)
        self.assertEqual(refresh['heads_tags'],REF_COUNT)
        self.assertEqual(refresh['pull_heads'],1430)
        history=canonical_read(self.raw['HISTORY_CANDIDATE_SCAN.json'])
        self.assertEqual(refresh['head_map_sha256'],history['reviewed_live_ref_snapshot_sha256'])
        self.assertEqual(refresh['all_local_refs_sha256'],history['retained_refs_sha256'])
        payload=canonical_read(self.raw['RESTORED_PAYLOAD_SCAN.json'])
        self.assertEqual(history['global_freshness'],'NOT_ESTABLISHED')
        self.assertEqual(payload['global_freshness'],'NOT_ESTABLISHED')
        self.assertEqual(history['matching_blob_ids'],[])
        self.assertEqual(payload['matches'],[])
        self.assertEqual(payload['coordinate_conflicts'],[])
        self.assertEqual(payload['prior_coordinates'],1344)
        self.assertEqual(payload['stopped_reservations'][0]['native_lives'],0)
        self.assertEqual(payload['stopped_reservations'][0]['consumed_coordinates'],160)
        self.assertEqual(payload['totals'],{'stored_files':2584,'stored_bytes':56107995,'decoded_originals':544,'decoded_original_bytes':338225574})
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
