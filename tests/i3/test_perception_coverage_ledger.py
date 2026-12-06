"""Synthetic sealed-ledger fixtures, not a World or native life."""
from dataclasses import replace
from pathlib import Path
import tempfile
import unittest

from i3.lab.perception_coverage_ledger import read_site_coverage
from i3.lab.perception_frame_envelope import CommittedTick, evidence_digest
from i3.lab.perception_frame_evidence import prepare as frame_prepare, settle
from i3.lab.perception_site_return import ReturnStatus
from i3.runtime.birth_reservation import make_reservation, reserve
from i3.runtime.engineering_step_ledger import (
    INTENT_SCHEMA, RECEIPT_SCHEMA, initialize, inspect, prepare, seal,
)


class CoverageLedgerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.claim = make_reservation(birth_index=10, life_seed=101, source_sha256="a"*64,
                                      world_sha256="b"*64, genome_sha256="c"*64)
        reserve(self.root, self.claim)
        initialize(self.root, self.claim, horizon=2, initial_body=[90.0]*5)

    def prepare_step(self):
        view = inspect(self.root, self.claim)
        intent = {"schema": INTENT_SCHEMA, "tick_before": view["sequence"],
                  "body_before": view["last_body"], "action": "attendre", "param": None,
                  "decision_work": {"cycles": 1, "simulated_steps": 0,
                                    "memory_items": 0, "replays": 0}}
        return view, prepare(self.root, self.claim, expected_head=view["head_sha256"],
                             intent=intent)

    def append_step(self, *, dead=False):
        view, p = self.prepare_step()
        debit = {"energy": 0.125, "vigilance": 0.25}
        body = view["last_body"].copy()
        body[0] -= debit["energy"]
        body[4] -= debit["vigilance"]
        if dead:
            body[2] = 0.0
        tick = view["sequence"] + 1
        receipt = {"schema": RECEIPT_SCHEMA, "tick": tick, "phase": "POST_PAID_LEARNING",
                   "action": "attendre", "param": None, "body_after_motor": body,
                   "body_after_paid_learning": body, "decision_paid": debit,
                   "learning_paid": {"energy": 0.0, "vigilance": 0.0},
                   "death_causes": ["zero_water"] if dead else [],
                   "world_state_sha256": "d"*64, "mind_state_sha256": "e"*64}
        sealed = seal(self.root, self.claim, expected_head=p["prior_head_sha256"],
                      seal_token=p["seal_token"], receipt=receipt)
        frame = frame_prepare(epoch=tick, tick_before=tick-1, origin=(0, 0),
                              processed=True, encoded={(0, 0): False})
        pay = {k: {"requested": v, "paid": v, "unpaid": 0} for k, v in debit.items()}
        return CommittedTick(tick, sealed["head_sha256"],
                             settle(frame, committed_tick=tick, decision_accounting=pay))

    def classify(self, rows, *, partial=False, horizon=2):
        view = inspect(self.root, self.claim)
        ids = {"unit_id": "DEV-test/1", "manifest_id": "1"*64}
        digest = evidence_digest(**ids, native_head=view["head_sha256"],
                                 expected_steps=tuple(e["head"] for e in view["events"]),
                                 rows=rows, partial=partial)
        return read_site_coverage(self.root, self.claim, planned_horizon=horizon,
                                  **ids, rows=rows, partial=partial, expected_digest=digest)

    def test_planned_horizon_completed(self):
        rows = (self.append_step(), self.append_step())
        result = self.classify(rows)
        self.assertEqual((result.native_terminal, result.native_ticks), ("CENSORED", 2))
        self.assertEqual(result.return_result.status, ReturnStatus.NO_OPPORTUNITY)
        with self.assertRaisesRegex(ValueError, "horizon differs"):
            self.classify(rows, horizon=1)

    def test_sealed_death_not_horizon_censoring(self):
        result = self.classify((self.append_step(dead=True),))
        self.assertEqual((result.native_terminal, result.native_ticks), ("DEAD", 1))
        self.assertIsNone(result.return_result.water)

    def test_complete_frame_prefix_does_not_make_an_open_ledger_complete(self):
        rows = (self.append_step(),)
        with self.assertRaisesRegex(ValueError, "terminal sealed"):
            self.classify(rows)

    def test_prepared_refused_before_any_classification(self):
        self.prepare_step()
        with self.assertRaisesRegex(PermissionError, "uncertain prepared"):
            read_site_coverage(self.root, self.claim, planned_horizon=2, unit_id="DEV-test/1",
                               manifest_id="1"*64, rows=(), partial=True, expected_digest="2"*64)

    def test_terminal_ledger_does_not_make_short_evidence_complete(self):
        first = self.append_step()
        self.append_step()
        self.assertEqual(self.classify((first,), partial=True).return_result.status,
                         ReturnStatus.INCOMPLETE_EVIDENCE)

    def test_recomputed_digest_does_not_excuse_missing_or_wrong_payment(self):
        first, last = self.append_step(), self.append_step()
        bad_cost = replace(last.frame, decision_paid=(0.5, 0.5))
        for frame in (None, bad_cost):
            with self.subTest(frame=frame), self.assertRaisesRegex(ValueError, "debit|payment"):
                self.classify((first, replace(last, frame=frame)))
