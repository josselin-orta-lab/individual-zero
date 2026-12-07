"""Round-trip synthetic paid receipts without creating a native life."""

from dataclasses import replace
from hashlib import sha256
from pathlib import Path
import tempfile
import unittest

from i3.lab.engineering_batch_reservation import batch_bytes, reserve_batch, consume_batch_attempt
from i3.lab.perception_frame_envelope import CommittedTick, evidence_digest
from i3.lab.perception_frame_evidence import prepare as frame_prepare, settle
from i3.lab.perception_return_batch_coverage import DetachedCoverage, read_return_batch_coverage
from i3.lab.perception_return_dev_allocation import allocation
from i3.lab.perception_site_return import ReturnStatus
from i3.runtime import engineering_step_ledger as ledger
from i3.runtime.birth_reservation import make_reservation, reserve
from i3.runtime.provenance import canonical


class BatchCoverageTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.batch, self.unit = root / "batch", root / "unit"
        self.batch.mkdir()
        self.unit.mkdir()
        data = allocation()
        rows = data["units"]
        data["source_sha256"] = "a"*64  # Deliberately never the candidate source identity.
        claims = tuple(make_reservation(
            birth_index=row["claim"]["birth_index"], life_seed=row["claim"]["life_seed"],
            source_sha256=data["source_sha256"], world_sha256=row["claim"]["world_sha256"],
            genome_sha256=row["claim"]["genome_sha256"],
        ) for row in rows)
        for row, claim in zip(rows, claims, strict=True):
            row.update(claim=claim.payload(), identity_sha256=claim.identity_sha256)
        self.payload = (canonical(data) + "\n").encode("ascii")
        self.allocation_sha = sha256(self.payload).hexdigest()
        self.claim, self.label = claims[0], rows[0]["unit"]
        meta = dict(allocation_sha256=self.allocation_sha, inventory_sha256="0"*64)
        self.batch_sha = sha256(batch_bytes(claims, **meta)).hexdigest()
        reserve_batch(self.batch, claims, expected_batch_sha256=self.batch_sha, **meta)
        consume_batch_attempt(self.batch, expected_batch_sha256=self.batch_sha, claim=self.claim)
        reserve(self.unit, self.claim)
        ledger.initialize(self.unit, self.claim, horizon=24, initial_body=[90.0]*5)

    def publish(self, frames=((0, True), (2, True), (0, False))):
        rows = []
        debit = {"energy": 0.125, "vigilance": 0.25}
        cost = {k: {"requested": v, "paid": v, "unpaid": 0} for k, v in debit.items()}
        for t, (x, wet) in enumerate(frames, 1):
            v = ledger.inspect(self.unit, self.claim)
            p = ledger.prepare(self.unit, self.claim, expected_head=v["head_sha256"],
                               intent=dict(schema=ledger.INTENT_SCHEMA, tick_before=t-1,
                                           body_before=v["last_body"], action="attendre", param=None,
                                           decision_work=dict(cycles=1, simulated_steps=0,
                                                              memory_items=0, replays=0)))
            body = list(v["last_body"])
            body[0] -= debit["energy"]
            body[4] -= debit["vigilance"]
            dead = t == len(frames)
            if dead:
                body[2] = 0.0
            receipt = dict(schema=ledger.RECEIPT_SCHEMA, tick=t, phase="POST_PAID_LEARNING",
                           action="attendre", param=None, body_after_motor=body,
                           body_after_paid_learning=body, decision_paid=debit,
                           learning_paid=dict(energy=0, vigilance=0),
                           death_causes=["zero_water"] if dead else [],
                           world_state_sha256="d"*64, mind_state_sha256="e"*64)
            result = ledger.seal(self.unit, self.claim, expected_head=p["prior_head_sha256"],
                                 seal_token=p["seal_token"], receipt=receipt)
            f = frame_prepare(epoch=t, tick_before=t-1, origin=(x, 0), processed=True,
                              encoded={(x, 0): wet})
            rows.append(CommittedTick(t, result["head_sha256"],
                                     settle(f, committed_tick=t, decision_accounting=cost)))
        return tuple(rows)

    def proof(self, rows, partial=False):
        v = ledger.inspect(self.unit, self.claim)
        digest = evidence_digest(unit_id=self.label, manifest_id=self.allocation_sha,
                                 native_head=v["head_sha256"],
                                 expected_steps=tuple(e["head"] for e in v["events"]),
                                 rows=rows, partial=partial)
        return DetachedCoverage(rows, partial, digest)

    def read(self, proof=None, include_head=True):
        head = ledger.inspect(self.unit, self.claim)["head_sha256"]
        result = read_return_batch_coverage(
            self.batch, allocation=self.payload, expected_allocation_sha256=self.allocation_sha,
            expected_batch_sha256=self.batch_sha, unit_directories={self.label: self.unit},
            expected_terminal_heads={self.label: head} if include_head else {},
            detached={self.label: proof} if proof is not None else {},
        )
        self.assertEqual(tuple(map(len, result.execution_blocks)), (8, 8))
        units = [u for b in result.execution_blocks for u in b]
        self.assertEqual(sum(r.evidence == "TERMINAL_NOT_VERIFIED" for r in units[1:]), 15)
        return units[0]

    def test_paid_dry_return_is_distinct_from_terminal_and_other_units(self):
        rows = self.publish()
        result = self.read(self.proof(rows))
        self.assertEqual(result.assigned.native.native_terminal, "DEAD")
        self.assertEqual(result.evidence, "COVERAGE_VERIFIED")
        self.assertEqual(result.return_result.status, ReturnStatus.OBSERVED)
        self.assertIs(result.return_result.opportunity.last_water, True)
        self.assertIs(result.return_result.water, False)
        self.assertEqual(self.read().evidence, "COVERAGE_MISSING")
        self.assertEqual(self.read(self.proof(rows), include_head=False).evidence,
                         "TERMINAL_NOT_VERIFIED")

    def test_terminal_and_valid_partial_evidence_are_not_dry(self):
        rows = self.publish()
        result = self.read(self.proof(rows[:2], partial=True))
        self.assertEqual(result.return_result.status, ReturnStatus.INCOMPLETE_EVIDENCE)
        self.assertIsNone(result.return_result.water)

    def test_matching_local_head_cannot_admit_bad_digest_or_forged_cost(self):
        rows = self.publish()
        forged = rows[:-1] + (replace(rows[-1], frame=replace(rows[-1].frame,
                                                             decision_paid=(3.0, 3.0))),)
        for proof in (replace(self.proof(rows), expected_digest="0"*64), self.proof(forged)):
            result = self.read(proof)
            self.assertEqual(result.evidence, "COVERAGE_INVALID")
            self.assertIsNone(result.return_result)

    def test_death_without_opportunity_is_not_dry(self):
        result = self.read(self.proof(self.publish(((0, True),))))
        self.assertEqual(result.assigned.native.native_terminal, "DEAD")
        self.assertEqual(result.return_result.status, ReturnStatus.NO_OPPORTUNITY)
        self.assertIsNone(result.return_result.water)
