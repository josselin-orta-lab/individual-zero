"""Guard tests only; no accepted ticket or native life."""
import unittest
from unittest.mock import patch
from i3.runtime import personal_perceptual_feedback_admission as A,personal_feedback_admission as OLD
from i3.runtime.life import run_life
FLAGS=dict(keep_trace=True,observer_decision_diagnostics=True,observer_full_competition=True,observer_mind_digest=True)
class PerceptualFeedbackAdmission(unittest.TestCase):
    def test_refuse_missing_and_legacy_ticket(self):
        for p in A.POLICIES:
            for t in (None,object.__new__(OLD.Ticket)):
                with self.subTest(p=p,t=t),patch('i3.runtime.life.build_manifest',side_effect=AssertionError('manifest should not be built')),patch('i3.runtime.life.World',side_effect=AssertionError('world should not open')):
                    with self.assertRaises(PermissionError):run_life({},None,1,1,protocol=A.PROTOCOL,decision_policy=p,admission=t,**FLAGS)
    def test_foreign_protocol_incomplete_and_reference(self):
        t=object.__new__(A.Ticket)
        with patch('i3.runtime.life.build_manifest',side_effect=AssertionError('manifest should not be built')):
            with self.assertRaises(PermissionError):run_life({},None,1,1,protocol=OLD.PROTOCOL,decision_policy=A.MASKED_POLICY,admission=t,**FLAGS)
            with self.assertRaises(PermissionError):run_life({},None,1,1,protocol=A.PROTOCOL,decision_policy=A.MASKED_POLICY,admission=t)
            with self.assertRaises(PermissionError):run_life({},None,1,1,protocol=A.PROTOCOL,decision_policy='reference')
            with self.assertRaises(PermissionError):run_life({},None,1,1,protocol=A.PROTOCOL,decision_policy=A.MASKED_POLICY,admission=t,observer_resource_acquisition=True,**FLAGS)
    def test_new_ticket_cannot_enter_frozen_arrival_policy(self):
        t=object.__new__(A.Ticket)
        with patch('i3.runtime.life.build_manifest',side_effect=AssertionError('manifest should not be built')):
            with self.assertRaises(PermissionError):run_life({},None,1,1,protocol=OLD.PROTOCOL,decision_policy=OLD.MASKED_POLICY,admission=t,**FLAGS)
            with self.assertRaises(PermissionError):run_life({},None,1,1,protocol=A.PROTOCOL,decision_policy=OLD.MASKED_POLICY,admission=t,**FLAGS)
    def test_unminted_never_enters_world(self):
        t=object.__new__(A.Ticket)
        with patch('i3.runtime.life.build_manifest',return_value={}),patch('i3.runtime.life.World',side_effect=AssertionError('world should not open')):
            with self.assertRaises(PermissionError):run_life({},None,1,1,protocol=A.PROTOCOL,decision_policy=A.MASKED_POLICY,admission=t,**FLAGS)
    def test_distinct_review_identity(self):
        args=dict(allocation_sha256='a'*64,exclusion_sha256='b'*64,binding_sha256='c'*64,marker_commit='d'*40,source_commit='e'*40,source_sha256='f'*64,arm_index=1,world_seed=2,genome_seed=3,life_seed=4,world_sha256='1'*64,genome_sha256='2'*64,horizon=48)
        self.assertEqual(A.Review(**args,policy=A.MASKED_POLICY).protocol,A.PROTOCOL)
        with self.assertRaises(PermissionError):OLD.Review(**args,policy=A.MASKED_POLICY)
        with self.assertRaises(PermissionError):A.Review(**args,policy=OLD.TRUTH_MASKED_POLICY)
        with self.assertRaises(PermissionError):A.Review(**args,policy=A.MASKED_POLICY,protocol=OLD.PROTOCOL)
if __name__=='__main__':unittest.main()
