"""Synthetic local receipts isolate the reconciliation states without any life."""

from hashlib import sha256
from pathlib import Path
import tempfile
import unittest

from i3.lab.engineering_attempt_readback import read_local_attempt
from i3.lab.engineering_batch_reservation import batch_bytes, reserve_batch, consume_batch_attempt
from i3.runtime import birth_reservation as birth
from i3.runtime import engineering_step_ledger as ledger


def claim(index=11):
    return birth.make_reservation(birth_index=index, life_seed=index+123,
                                  source_sha256="1"*64, world_sha256="2"*64,
                                  genome_sha256="3"*64)


class LocalAttemptReadbackTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.batch = Path(tmp.name) / "batch"
        self.unit = Path(tmp.name) / "unit"
        self.batch.mkdir()
        self.unit.mkdir()
        self.claim = claim()
        meta = {"allocation_sha256": "4"*64, "inventory_sha256": "5"*64}
        claims = (self.claim,)
        self.batch_sha = sha256(batch_bytes(claims, **meta)).hexdigest()
        reserve_batch(self.batch, claims, expected_batch_sha256=self.batch_sha, **meta)

    def read(self, **kwargs):
        options = dict(expected_batch_sha256=self.batch_sha, claim=self.claim, planned_horizon=1)
        return read_local_attempt(self.batch, self.unit, **(options | kwargs))

    def consume(self):
        consume_batch_attempt(self.batch, expected_batch_sha256=self.batch_sha, claim=self.claim)

    def prepare_one(self):
        self.consume()
        birth.reserve(self.unit, self.claim)
        body = [90., 89., 88., 87., 86.]
        view = ledger.initialize(self.unit, self.claim, horizon=1, initial_body=body)
        self.assertEqual(self.read().disposition, "NATIVE_OPEN")
        p = ledger.prepare(self.unit, self.claim, expected_head=view["head_sha256"],
                           intent={"schema": ledger.INTENT_SCHEMA, "tick_before": 0,
                                   "body_before": body, "action": "attendre", "param": None,
                                   "decision_work": {"cycles": 0, "simulated_steps": 0,
                                                     "memory_items": 0, "replays": 0}})
        return p, body

    def test_no_attempt_attempt_only_and_native_reservation_are_distinct(self):
        self.assertEqual(self.read().disposition, "NO_ATTEMPT_OBSERVED")
        with self.assertRaisesRegex(PermissionError, "expected terminal"):
            self.read(expected_terminal_head="0"*64)
        self.consume()
        self.assertEqual(self.read().disposition, "ATTEMPT_ONLY")
        self.assertEqual(tuple(self.unit.iterdir()), ())
        birth.reserve(self.unit, self.claim)
        self.assertEqual(self.read().disposition, "NATIVE_RESERVED_NO_LEDGER")
        with self.assertRaisesRegex(PermissionError, "no retry"):
            self.consume()

    def test_native_receipt_without_consumed_attempt_is_not_admitted(self):
        birth.reserve(self.unit, self.claim)
        with self.assertRaisesRegex(PermissionError, "without a consumed"):
            self.read()

    def test_foreign_claim_and_wrong_native_directory_are_rejected(self):
        with self.assertRaisesRegex(PermissionError, "not a member"):
            self.read(claim=claim(12))
        self.consume()
        birth.reserve(self.unit, claim(12))
        with self.assertRaisesRegex(PermissionError, "matching claim"):
            self.read()

    def test_prepared_motor_is_never_reinterpreted_as_empty_or_terminal(self):
        self.prepare_one()
        with self.assertRaisesRegex(PermissionError, "uncertain prepared motor"):
            self.read()
        with self.assertRaisesRegex(PermissionError, "no retry"):
            self.consume()

    def test_only_exact_terminal_head_with_matching_horizon_is_reported_as_match(self):
        p, body = self.prepare_one()
        receipt = {"schema": ledger.RECEIPT_SCHEMA, "phase": "POST_PAID_LEARNING",
                   "tick": 1, "action": "attendre", "param": None,
                   "body_after_motor": body, "body_after_paid_learning": body,
                   "decision_paid": {"energy": 0., "vigilance": 0.},
                   "learning_paid": {"energy": 0., "vigilance": 0.},
                   "death_causes": [], "world_state_sha256": "6"*64,
                   "mind_state_sha256": "7"*64}
        head = ledger.seal(self.unit, self.claim, expected_head=p["prior_head_sha256"],
                           seal_token=p["seal_token"], receipt=receipt)["head_sha256"]
        self.assertEqual(self.read().disposition, "SEALED_LOCAL_UNATTESTED")
        with self.assertRaisesRegex(PermissionError, "expected terminal"):
            self.read(expected_terminal_head="0"*64)
        with self.assertRaisesRegex(PermissionError, "horizon"):
            self.read(planned_horizon=2, expected_terminal_head=head)
        result = self.read(expected_terminal_head=head)
        self.assertEqual((result.disposition, result.native_ticks, result.native_terminal),
                         ("SEALED_LOCAL_MATCH", 1, "CENSORED"))
