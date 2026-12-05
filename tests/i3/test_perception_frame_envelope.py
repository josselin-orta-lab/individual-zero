import unittest
from dataclasses import replace
from i3.lab.perception_frame_evidence import prepare, settle
from i3.lab.perception_frame_envelope import CommittedTick, evidence_digest, verify_digest

def frame(tick, epoch, wet=True):
    charge = dict(requested=0.1, paid=0.1, unpaid=0)
    return settle(prepare(epoch=epoch, tick_before=tick - 1, origin=(0, 0),
                          processed=True, encoded={(0, 0): wet}), committed_tick=tick,
                  decision_accounting=dict(energy=charge, vigilance=charge))

class Detached(unittest.TestCase):
    def setUp(self):
        self.rows = (CommittedTick(1, '1'*64, frame(1, 1)),
                     CommittedTick(2, '2'*64, None),
                     CommittedTick(3, '3'*64, frame(3, 2)))
        self.args = dict(unit_id='dev:one', manifest_id='a'*64, native_head='b'*64,
                         expected_steps=tuple(x.native_step_sha256 for x in self.rows),
                         rows=self.rows, partial=False)

    def test_paid_epochs_skip_denied_tick(self):
        digest=evidence_digest(**self.args)
        verify_digest(digest, **self.args)
        self.assertEqual(digest, evidence_digest(**self.args))
        self.assertIsNone(self.rows[1].frame)

    def test_distinct_assignments_and_terminal_hashes(self):
        digest=evidence_digest(**self.args)
        for override in ({'unit_id':'dev:two'}, {'native_head':'c'*64}, {'manifest_id':'d'*64}):
            with self.subTest(override=override), self.assertRaises(ValueError):
                verify_digest(digest, **(self.args | override))

    def test_mutation_detected_against_stored_digest(self):
        digest=evidence_digest(**self.args)
        bad=(replace(self.rows[0], frame=frame(1,1,False)), *self.rows[1:])
        with self.assertRaises(ValueError):
            verify_digest(digest, **(self.args | {'rows':bad}))

    def test_refuses_duplicate_reorder_wrong_step_and_wrong_epoch(self):
        for bad in ((self.rows[0],self.rows[0],self.rows[2]), self.rows[::-1],
                    (replace(self.rows[0],native_step_sha256='4'*64), *self.rows[1:]),
                    (*self.rows[:2], replace(self.rows[2],frame=frame(3,3)))):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                evidence_digest(**(self.args | {'rows':bad}))

    def test_partial_prefix_never_silent_complete(self):
        truncated=self.args | {'rows':self.rows[:1]}
        with self.assertRaises(ValueError):
            evidence_digest(**truncated)
        self.assertNotEqual(evidence_digest(**self.args),
                            evidence_digest(**(truncated | {'partial':True})))
        with self.assertRaises(ValueError):
            evidence_digest(**(self.args | {'rows': (self.rows[0],self.rows[2]), 'partial':True}))

    def test_strict_scope_and_step_index(self):
        for override in ({'expected_steps': ([], '2'*64, '3'*64)},
                         {'expected_steps': ('1'*64, '1'*64, '3'*64)},
                         {'partial':1}, {'rows':(replace(self.rows[0], tick=True), *self.rows[1:])}):
            with self.subTest(override=override), self.assertRaises(ValueError):
                evidence_digest(**(self.args | override))
