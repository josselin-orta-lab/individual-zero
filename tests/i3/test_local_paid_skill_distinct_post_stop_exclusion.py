"""Static and synthetic exclusion tests; do not launch or create live refs."""
from pathlib import Path
import unittest
from tools import i3_internal_dev_ledger as L
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev import scan_history as H,stops as S,scan_payload as P,coordinate_preview as C
ROOT=Path(__file__).resolve().parents[2]
class FourthStopExclusion(unittest.TestCase):
    def setUp(self):
        self.expected=H.prior_refs(ROOT,ROOT/'docs/research/studies/i3-internal-thirty-four-cohort-three-stops-ledger-20270101/REGISTRY.json')
        self.refs=self.expected|{'refs/heads/main':'018a45a37ccad9cb56236e319144db41163d9487'}
    def test_exact_four_stop_roster(self):
        self.assertEqual(len(self.expected),76)
        self.assertEqual(len(S.STOPS),4)
        self.assertEqual(len(S.refs()),8)
        self.assertIn(S.FOURTH['claim_ref'],self.expected)
        self.assertIn(S.FOURTH['stop_ref'],self.expected)
        H.validate_refs(self.refs,self.expected)
    def test_missing_or_changed_fourth_stop_ref(self):
        for k in (S.FOURTH['claim_ref'],S.FOURTH['stop_ref']):
            for v in (None,'0'*40):
                r=dict(self.refs)
                if v is None:r.pop(k)
                else:r[k]=v
                with self.assertRaises((ValueError,TypeError,PermissionError)):H.validate_refs(r,self.expected)
    def test_unexpected_operations_refuse(self):
        for k in (H.NEW_CLAIM,H.NEW_ORIGINALS,S.FOURTH['forbidden_originals_ref'],'refs/heads/i3-dev-unknown-consumed-once'):
            with self.assertRaises((ValueError,TypeError,PermissionError)):H.validate_refs(self.refs|{k:'a'*40},self.expected)
    def test_preview_coordinate_pin(self):
        nums=C.candidate();self.assertEqual(len(nums),1600)
        self.assertEqual(L.h(L.canon(sorted(nums))),'31854d5977309545d585ca322937aeef7e14abde67320c7343ed90e4f2738f44')
        self.assertEqual(len(S.REPORT['stopped_reservations']),4)
    def test_reject_prior_summary_not_exact(self):
        nums=sorted(C.candidate());raw=L.canon({'schema':P.P.SCHEMA,'purpose':'REVIEW_ONLY_NOT_RESERVATION','coordinates':nums,'design_sha256':'33c068bf75a18d9cbd4e795157fff5a40225afc5f819ec137012cd5fa92fa687'})
        for r in ({'schema':'incorrect'}, {'schema':'i3-internal-dev-thirty-four-plus-three-stopped-payload-exclusion-review/v1','prior_coordinates':7184,'candidate_sha256':L.h(raw),'coordinate_set_sha256':L.h(L.canon(nums)),'stopped_reservations':[]}):
            with self.assertRaises((ValueError,TypeError,KeyError,PermissionError)):P.extend(r,raw,set(),Path('/not-read'))
if __name__=='__main__':unittest.main()
