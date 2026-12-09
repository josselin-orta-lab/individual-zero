"""Integrated original-byte transport using existing DEV software fixtures only."""

from dataclasses import replace
from hashlib import sha256
import gzip
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from i3.lab.dev_worlds import dev_long_corridor
from i3.lab import engineering_batch_reservation as batch
from i3.modules.genome import midpoint
from i3.runtime import engineering_step_ledger as ledger
from i3.runtime import native_engineering_session as native
from tools import i3_dev_native_archive as archive


class NativeArchiveTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.batch = self.root / "batch"
        self.batch.mkdir()
        self.output = self.root / "unit"
        self.spec, self.genome = dev_long_corridor(), midpoint()
        self.allocation_sha = "9" * 64
        self.horizon = 4
        self.claim = native.make_engineering_claim(
            birth_index=771900, life_seed=7719, genome=self.genome, spec=self.spec)
        self.commit()

    def commit(self):
        meta = {"allocation_sha256": self.allocation_sha, "inventory_sha256": "7" * 64}
        self.batch_sha = sha256(batch.batch_bytes((self.claim,), **meta)).hexdigest()
        batch.reserve_batch(self.batch, (self.claim,), expected_batch_sha256=self.batch_sha, **meta)

    def args(self):
        return dict(claim=self.claim, unit_id="software/native-archive",
                    allocation_sha256=self.allocation_sha, batch_sha256=self.batch_sha,
                    horizon=self.horizon)

    def produce(self, **overrides):
        return archive.produce_committed_unit(
            self.output, self.batch, spec=self.spec, genome=self.genome, **(self.args() | overrides))

    def cold(self, result, **overrides):
        return archive.read_archived_unit(
            self.output, self.batch, expected_receipt_sha256=result["receipt_sha256"],
            **(self.args() | overrides))

    def records(self):
        return [json.loads(x) for x in gzip.decompress((self.output / archive.TRACE).read_bytes()).splitlines()]

    def test_paid_native_original_roundtrip_and_cold_never_runs_world(self):
        result = self.produce()
        self.assertEqual(result["receipt"]["status"], "NATIVE_TERMINAL")
        self.assertEqual(result["receipt"]["returned_steps"], 4)
        self.assertEqual(batch.inspect_batch_attempts(self.batch, self.batch_sha), (self.claim.birth_index,))
        before = {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        with patch.object(native.World, "__init__", side_effect=AssertionError("cold birth")), \
             patch.object(native.NativeEngineeringSession, "reconstruct", side_effect=AssertionError("replay")), \
             patch.object(batch, "consume_batch_attempt", side_effect=AssertionError("write")):
            cold = self.cold(result)
        self.assertEqual(cold["native_terminal"], "CENSORED")
        self.assertFalse(cold["perception_partial"])
        self.assertEqual(cold["native_ticks"], 4)
        self.assertEqual(before, {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob("*") if p.is_file()})
        for channel in ("energy", "vigilance"):
            self.assertGreater(cold["paid_totals"]["decision_paid"][channel], 0)
        copied = self.root / "restored"
        shutil.copytree(self.output, copied)
        self.output = copied
        self.assertEqual(archive.canonical(cold), archive.canonical(self.cold(result)))

    def test_consume_precedes_first_world_constructor_and_retry_is_denied(self):
        constructor = native.World
        def checked(spec):
            self.assertEqual(batch.inspect_batch_attempts(self.batch, self.batch_sha), (self.claim.birth_index,))
            return constructor(spec)
        with patch.object(native, "World", side_effect=checked):
            self.produce()
        self.output = self.root / "another"
        with patch.object(native, "World", side_effect=AssertionError("retry World")):
            with self.assertRaisesRegex(PermissionError, "already consumed"):
                self.produce()

    def test_observer_fault_does_not_change_native_receipts_or_fill_gap(self):
        control = self.produce()
        expected = [r["event"]["receipt"] for r in self.records()[1:-1]]
        self.batch = self.root / "other-batch"
        self.batch.mkdir()
        self.commit()  # Existing deterministic software fixture only, not a campaign retry.
        self.output = self.root / "observer-fault"
        projector = native.project_retained_perception
        count = []
        def fail_second(mind, info):
            count.append(1)
            if len(count) == 2:
                raise ValueError("detached observer failure")
            return projector(mind, info)
        with patch.object(native, "project_retained_perception", side_effect=fail_second):
            result = self.produce()
        self.assertEqual([r["event"]["receipt"] for r in self.records()[1:-1]], expected)
        self.assertEqual(result["receipt"]["native_head"], control["receipt"]["native_head"])
        cold = self.cold(result)
        self.assertTrue(cold["perception_partial"])
        self.assertEqual(cold["coverage"]["status"], "INCOMPLETE_EVIDENCE")
        self.assertIsNone(cold["coverage"]["water"])

    def test_native_interruption_preserves_prepared_and_burned_attempt(self):
        step = native.World.step
        calls = []
        def fail_second(world, *args, **kw):
            calls.append(1)
            if len(calls) == 2:
                raise RuntimeError("synthetic motor interruption")
            return step(world, *args, **kw)
        with patch.object(native.World, "step", new=fail_second):
            result = self.produce()
        self.assertEqual(result["receipt"]["status"], "NATIVE_INTERRUPTED")
        self.assertEqual(result["receipt"]["returned_steps"], 1)
        self.assertIsNone(result["receipt"]["terminal"])
        self.assertEqual(len(self.records()), 3)
        with self.assertRaisesRegex(PermissionError, "uncertain prepared motor"):
            ledger.inspect(self.output / "native", self.claim)
        cold = self.cold(result)
        self.assertEqual(cold["status"], "INCOMPLETE_NATIVE_EVIDENCE")
        self.assertIsNone(cold["coverage"])
        self.output = self.root / "illegal-retry"
        with self.assertRaisesRegex(PermissionError, "already consumed"):
            self.produce()

    def test_foreign_assignment_or_source_never_consumes_or_starts(self):
        with patch.object(native, "World", side_effect=AssertionError("birth before admission")):
            with self.assertRaisesRegex(PermissionError, "committed allocation"):
                self.produce(allocation_sha256="8"*64)
            self.spec = replace(self.spec, name="different native world")
            with self.assertRaisesRegex(PermissionError, "current source"):
                self.produce()
        self.assertEqual(batch.inspect_batch_attempts(self.batch, self.batch_sha), ())
        self.assertFalse(self.output.exists())

    def test_tampering_missing_store_and_wrong_assignment_are_rejected(self):
        result = self.produce()
        with self.assertRaisesRegex(PermissionError, "assignment"):
            self.cold(result, unit_id="software/wrong")
        with self.assertRaisesRegex(PermissionError, "assignment"):
            self.cold(result, horizon=5)
        raw_path = self.output / archive.TRACE
        original = raw_path.read_bytes()
        raw_path.write_bytes(original + b"untrusted")
        with self.assertRaisesRegex(PermissionError, "original bytes"):
            self.cold(result)
        raw_path.write_bytes(original)
        (self.output / "witness" / "i3_engineering_witness.sqlite3").unlink()
        with self.assertRaisesRegex(PermissionError, "original bytes"):
            self.cold(result)

    def test_low_budget_has_zero_paid_frame_not_dry_observation(self):
        self.spec = replace(self.spec, body=(0.04, *self.spec.body[1:]))
        self.claim = native.make_engineering_claim(
            birth_index=771901, life_seed=7719, genome=self.genome, spec=self.spec)
        self.horizon = 1
        self.batch = self.root / "low-budget-batch"
        self.batch.mkdir()
        self.commit()
        cold = self.cold(self.produce())
        self.assertEqual(cold["paid_totals"]["decision_paid"], {"energy": 0, "vigilance": 0})
        self.assertEqual(cold["coverage"]["status"], "NO_OPPORTUNITY")
        self.assertIsNone(cold["coverage"]["water"])

    def test_separate_cold_process_reads_exact_frozen_assignment(self):
        result = self.produce()
        assignment = self.root / "assignment.json"
        assignment.write_bytes(archive.canonical(result["receipt"]["assignment"]) + b"\n")
        completed = subprocess.run(
            [sys.executable, "-m", "tools.i3_dev_native_archive", "--directory", str(self.output),
             "--batch", str(self.batch), "--assignment", str(assignment),
             "--receipt-sha256", result["receipt_sha256"]],
            env={**os.environ, "PYTHONPATH": os.pathsep.join(sys.path)},
            check=True, capture_output=True, timeout=30)
        self.assertEqual(completed.stdout.strip(), archive.canonical(self.cold(result)))

    def test_archive_observer_matches_unobserved_native_controller(self):
        self.produce()
        original = [row["event"] for row in self.records()[1:-1]]
        control_root = self.root / "unobserved"
        control_root.mkdir()
        control = native.NativeEngineeringSession.begin(
            control_root, self.claim, spec=self.spec, genome=self.genome, horizon=self.horizon)
        for recorded in original:
            event = control.step()
            self.assertEqual(event["receipt"], recorded["receipt"])
            self.assertEqual((event["action"], event["param"], event["pos"]),
                             (recorded["action"], recorded["param"], recorded["pos"]))

    def test_irreversible_bodily_death_is_not_a_transport_interruption(self):
        self.spec = replace(self.spec, body=(80.0, 65.0, 0.01, 95.0, 100.0))
        self.claim = native.make_engineering_claim(
            birth_index=771902, life_seed=7721, genome=self.genome, spec=self.spec)
        self.commit()
        result = self.produce()
        cold = self.cold(result)
        self.assertEqual((result["receipt"]["status"], cold["native_terminal"]),
                         ("NATIVE_TERMINAL", "DEAD"))
        self.assertEqual(cold["native_ticks"], 1)
        self.assertEqual(len(self.records()), 3)
        self.assertFalse(cold["perception_partial"])


class FrozenBatchArchiveTests(unittest.TestCase):
    def test_cold_batch_preserves_all_sixteen_assignments_and_two_blocks(self):
        from i3.lab.perception_return_dev_allocation import allocation
        from i3.runtime.birth_reservation import make_reservation
        data = allocation()  # No native World constructor.
        original_ids = {row["identity_sha256"] for row in data["units"]}
        data["source_sha256"] = sha256(b"archive-cold-synthetic-roster/v1").hexdigest()
        fields = ("birth_index", "life_seed", "source_sha256", "world_sha256", "genome_sha256")
        claims = tuple(make_reservation(**{
            **{k: row["claim"][k] for k in fields}, "source_sha256": data["source_sha256"]})
            for row in data["units"])
        self.assertTrue(original_ids.isdisjoint(c.identity_sha256 for c in claims))
        for row, c in zip(data["units"], claims, strict=True):
            row.update(claim=c.payload(), identity_sha256=c.identity_sha256)
        raw = archive.canonical(data) + b"\n"
        meta = {"allocation_sha256": sha256(raw).hexdigest(), "inventory_sha256": "0" * 64}
        digest = sha256(batch.batch_bytes(claims, **meta)).hexdigest()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            batch.reserve_batch(root, claims, expected_batch_sha256=digest, **meta)
            kw = dict(allocation=raw, expected_allocation_sha256=meta["allocation_sha256"],
                      expected_batch_sha256=digest, unit_directories={}, expected_receipt_sha256={})
            with patch.object(native.World, "__init__", side_effect=AssertionError("cold birth")):
                result = archive.read_archived_return_batch(root, **kw)
            self.assertEqual(len(result["originals"]), 16)
            self.assertEqual({row["status"] for row in result["originals"]}, {"ORIGINAL_MISSING"})
            self.assertEqual(result["gate"]["disposition"], "INCOMPLETE_DEV_COVERAGE")
            self.assertEqual(len(result["gate"]["cells"]), 8)
            self.assertEqual(result["gate"]["covered_roots"], ())
            with self.assertRaisesRegex(ValueError, "outside"):
                archive.read_archived_return_batch(root, **(kw | {"unit_directories": {"foreign": root}}))
            self.assertEqual(batch.inspect_batch_attempts(root, digest), ())
            # A malformed per-unit original must stay in the assigned roster.
            label = data["units"][0]["unit"]
            batch.consume_batch_attempt(root, expected_batch_sha256=digest, claim=claims[0])
            broken = root / "broken-original"
            broken.mkdir()
            (broken / archive.RECEIPT).write_bytes(b"[]\n")
            result = archive.read_archived_return_batch(root, **(kw | {
                "unit_directories": {label: broken},
                "expected_receipt_sha256": {label: sha256(b"[]\n").hexdigest()},
            }))
            self.assertEqual(len(result["originals"]), 16)
            self.assertEqual(result["originals"][0]["status"], "ORIGINAL_INVALID")
            self.assertEqual(result["gate"]["disposition"], "INCOMPLETE_DEV_COVERAGE")
