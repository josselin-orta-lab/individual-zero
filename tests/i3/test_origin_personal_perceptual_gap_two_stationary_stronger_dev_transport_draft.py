"""Prospective transport software tests; no source qualification or native Life."""
import unittest,sys,tempfile
from pathlib import Path
from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev import contract as C
from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev.design import design
from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev.plan import build_plan
from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev.prepare_claim import prior_refs
from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev.scan_history import validate_refs
from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev.verify import strata_readout
from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev.pins import PINS,pins
from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev.schedule_structures import design as structures
class TransportDraft(unittest.TestCase):
    def test_exact_design_and_gate(self):
        x=design()
        self.assertEqual(len(x['units']),128);self.assertEqual(len(C.coordinate_set(x['units'])),320)
        self.assertEqual(C.h(C.canon(x)+b'\n'),C.DESIGN_SHA)
        self.assertEqual(x['gate'],C.GATE)
        for u in x['units']:C.check_world(u)
        self.assertEqual(len(structures()['cells']),32)
        self.assertEqual(structures()['prior_profile_set_sha256'],'2b00b681cb90bdc14f740cb6e52e9541024513e7d5be1db4f5863059613a0c77')
    def test_fixed_stronger_later_no_direction_flip(self):
        from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev import schedule_structures as S
        d=structures();self.assertEqual(d['prior_unique_origin_profiles'],551)
        self.assertIsNone(d['switch_after_capture'])
        self.assertEqual(len(S.templates(12)),8);self.assertEqual(len(S.templates(18)),48)
        used=S.prior_roster();self.assertEqual(len(used),551)
        for c in d['cells']:
            lo=c['origin_profiles']['steady-strong-low'];hi=c['origin_profiles']['steady-strong-high']
            self.assertIsNone(c['switch_after_capture']);self.assertEqual((len(lo),len(hi)),(48,48))
            for a,b,nl,nh in ((0,12,3,7),(12,30,3,13),(30,48,3,13)):
                l,u=lo[a:b],hi[a:b]
                self.assertEqual((S.agreement(l,2),S.agreement(u,2)),(nl,nh))
                self.assertEqual((sum(l),sum(u)),((b-a)//2,(b-a)//2))
                self.assertEqual((l[:3],l[-3:]),(u[:3],u[-3:]))
                self.assertEqual((S.agreement(l,1),S.agreement(l,3)),(S.agreement(u,1),S.agreement(u,3)))
            self.assertNotIn(tuple(lo),used);used.add(tuple(lo))
            self.assertNotIn(tuple(hi),used);used.add(tuple(hi))
        self.assertEqual(len(used),615)
    def test_placeholder_cannot_build_plan(self):
        from unittest.mock import patch
        from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev import plan as P
        with patch.object(P,'SOURCE_LOCK',None),patch.object(P,'source_snapshot',side_effect=AssertionError('source snapshot must not run')):
            with self.assertRaises((ValueError,TypeError)):P.build_plan('a'*40)
    def test_prior_refs_and_unknown_operation(self):
        r=prior_refs();self.assertEqual(len(r),70)
        x=r|{'refs/heads/main':'a'*40};validate_refs(x,r)
        with self.assertRaises((ValueError,PermissionError)):validate_refs(x|{C.CLAIM_REF:'b'*40},r)
        with self.assertRaises((ValueError,PermissionError)):validate_refs(x|{'refs/heads/i3-dev-unknown-stopped':'b'*40},r)
        k=next(iter(r));bad=x|{k:'0'*40}
        with self.assertRaises((ValueError,PermissionError)):validate_refs(bad,r)
    def test_partial_strata_no_false_success(self):
        strata,coverage,cohort=strata_readout([],False)
        self.assertEqual(len(strata),16);self.assertFalse(coverage);self.assertIsNone(cohort)
        self.assertTrue(all(z['complete_pairs']==0 and z['primary']['paid_returns']==0 for z in strata))
    def test_pin_roster_exact(self):
        self.assertEqual(len(PINS),len(set(PINS)));self.assertEqual(set(pins()),set(PINS))
if __name__=='__main__':unittest.main()
