"""Prospective transport software tests; no source qualification or native Life."""
import unittest,sys,tempfile
from pathlib import Path
from tools.i3_origin_personal_perceptual_local_paid_skill_dev import contract as C
from tools.i3_origin_personal_perceptual_local_paid_skill_dev.design import design
from tools.i3_origin_personal_perceptual_local_paid_skill_dev.plan import build_plan
from tools.i3_origin_personal_perceptual_local_paid_skill_dev.prepare_claim import prior_refs
from tools.i3_origin_personal_perceptual_local_paid_skill_dev.scan_history import validate_refs
from tools.i3_origin_personal_perceptual_local_paid_skill_dev.verify import strata_readout
from tools.i3_origin_personal_perceptual_local_paid_skill_dev.pins import PINS,pins
from tools.i3_origin_personal_perceptual_local_paid_skill_dev.schedule_structures import design as structures
class TransportDraft(unittest.TestCase):
    def test_exact_design_and_gate(self):
        x=design()
        self.assertEqual(len(x['units']),640);self.assertEqual(len(C.coordinate_set(x['units'])),1600)
        self.assertEqual(C.h(C.canon(x)+b'\n'),C.DESIGN_SHA)
        self.assertEqual(x['gate'],C.GATE)
        for u in x['units']:C.check_world(u)
        self.assertEqual(len(structures()['cells']),64)
        self.assertEqual(structures()['prior_profile_set_sha256'],'b002914eea2c63344a8746a70608cbdd1a4b1eca0755e445157bfb1b9f6841f6')
    def test_matched_profile_controls(self):
        from tools.i3_origin_personal_perceptual_local_paid_skill_dev import schedule_structures as S
        d=structures();self.assertEqual(d['prior_unique_origin_profiles'],775);self.assertEqual(len(S.templates(12)),2);self.assertEqual(len(S.templates(18)),19740)
        used=S.prior_roster();self.assertEqual(len(used),775)
        for c in d['cells']:
            v=c['origin_profiles'];self.assertEqual(set(v),set(S.PROFILES))
            for j,(a,b,rates) in enumerate(((0,12,dict(zip('LNH',(3,6,9)))),(12,30,dict(zip('LNH',(5,9,13)))),(30,48,dict(zip('LNH',(5,9,13)))))):
                self.assertEqual(len({(tuple(bits[a:a+3]),tuple(bits[b-3:b]),S.agreement(bits[a:b],1),S.agreement(bits[a:b],3)) for bits in v.values()}),1)
                for name,bits in v.items():self.assertEqual(S.agreement(bits[a:b],2),8);self.assertEqual(sum(bits[a:b]),rates[S.PROFILES[name][j]])
            for bits in v.values():self.assertNotIn(tuple(bits),used);used.add(tuple(bits))
        self.assertEqual(len(used),1095)
    def test_placeholder_cannot_build_plan(self):
        from unittest.mock import patch
        from tools.i3_origin_personal_perceptual_local_paid_skill_dev import plan as P
        with patch.object(P,'SOURCE_LOCK',None),patch.object(P,'source_snapshot',side_effect=AssertionError('source snapshot must not run')):
            with self.assertRaises((ValueError,TypeError)):P.build_plan('a'*40)
    def test_prior_refs_and_unknown_operation(self):
        r=prior_refs();self.assertEqual(len(r),74)
        x=r|{'refs/heads/main':'a'*40};validate_refs(x,r)
        with self.assertRaises((ValueError,PermissionError)):validate_refs(x|{C.CLAIM_REF:'b'*40},r)
        with self.assertRaises((ValueError,PermissionError)):validate_refs(x|{'refs/heads/i3-dev-unknown-stopped':'b'*40},r)
        k=next(iter(r));bad=x|{k:'0'*40}
        with self.assertRaises((ValueError,PermissionError)):validate_refs(bad,r)
    def test_partial_strata_no_false_success(self):
        strata,coverage,cohort=strata_readout([],False)
        self.assertEqual(len(strata),40);self.assertFalse(coverage);self.assertIsNone(cohort)
        self.assertTrue(all(z['complete_pairs']==0 and z['primary']['paid_returns']==0 for z in strata))
    def test_pin_roster_exact(self):
        self.assertEqual(len(PINS),len(set(PINS)));self.assertEqual(set(pins()),set(PINS))
if __name__=='__main__':unittest.main()
