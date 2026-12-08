"""One-shot I3 native engineering cycle, no M11 or scientific birth claims."""
from dataclasses import replace
from pathlib import Path
import sqlite3
import json
import os
import subprocess
import socket
import time
from contextlib import contextmanager, closing
from collections.abc import Mapping
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier, Event, current_thread
import sys
import tempfile
import unittest
from unittest.mock import patch

from i3.lab.dev_worlds import dev_long_corridor
from i3.modules.body import BodyLaws
from i3.modules.genome import midpoint
from i3.modules.world import World, WorldSpec
from i3.runtime.engineering_step_ledger import (
    inspect as inspect_steps, DB_NAME as STEP_DB_NAME, REMOTE_MODE,
)
from i3.runtime import engineering_rollback_witness as witness
from i3.runtime import native_engineering_session as native
from i3.runtime.engineering_remote_witness import RemoteEngineeringWitness
from i3.runtime.life import run_life
from i3.runtime.native_engineering_session import (
    NativeEngineeringSession, make_engineering_claim, state_hash,
)


class _AccountingExportUnavailable(Mapping):
    def __init__(self, data):
        self.data = data
    def __getitem__(self, key):
        return self.data[key]
    def __iter__(self):
        raise ValueError("observer cannot copy accounting channel")
    def __len__(self):
        return len(self.data)

class NativeEngineeringStepTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.genome = midpoint()
        self.seed = 7719
        self.spec = dev_long_corridor()

    def begin(self, *, index=1, spec=None, horizon=3, root=None, witness_dir=None, remote=None):
        spec = spec if spec is not None else self.spec
        root = root if root is not None else self.root
        claim = make_engineering_claim(birth_index=index, genome=self.genome,
                                       spec=spec, life_seed=self.seed)
        return NativeEngineeringSession.begin(
            root, claim, genome=self.genome, spec=spec, horizon=horizon,
            witness_directory=witness_dir, remote_witness=remote)

    def test_real_paid_motor_learning_step_and_complete_local_receipt(self):
        session = self.begin(horizon=3)
        initial_body = tuple(session.world.body)
        witnessed = []
        for tick in range(1, 4):
            event = session.step()
            witnessed.append(event)
            ledger = inspect_steps(self.root, session.claim)
            self.assertEqual(ledger["sequence"], tick)
            self.assertEqual(ledger["last_body"], list(session.world.body))
            self.assertEqual(event["receipt"]["tick"], tick)
            self.assertEqual(event["receipt"]["phase"], "POST_PAID_LEARNING")
            self.assertEqual(event["receipt"]["world_state_sha256"], state_hash(session.world))
            self.assertEqual(event["receipt"]["mind_state_sha256"], state_hash(session.mind))
            self.assertFalse(event["durable_m11"])
            self.assertFalse(event["cold_recovery_available"])
            self.assertFalse(event["scientific_world_authorized"])
            self.assertEqual(ledger["head_sha256"], event["head_sha256"])
            if event["terminal"] != "OPEN":
                break
        self.assertNotEqual(initial_body, session.world.body)
        self.assertTrue(witnessed)
        self.assertEqual(witnessed[-1]["terminal"], "CENSORED")
        with self.assertRaises(PermissionError):
            session.step()

    def test_original_reference_life_matches_native_engineering_motor_receipts(self):
        # Only existing explicitly DEVELOPMENT fixture, no old cohort index.
        control = run_life(self.genome, self.spec, self.seed, 3,
                           protocol="I3_ENGINEERING_PARITY_NO_SCIENCE",
                           keep_trace=True, decision_policy="reference")
        session = self.begin(horizon=3)
        events = [session.step() for _ in range(control["steps_lived"])]
        self.assertEqual(len(events), control["steps_lived"])
        self.assertEqual([x["action"] for x in events],
                         [x["action"] for x in control["trace"]])
        self.assertEqual([x["param"] for x in events],
                         [x["param"] for x in control["trace"]])
        self.assertEqual([x["receipt"]["body_after_paid_learning"] for x in events],
                         [x["body"] for x in control["trace"]])
        self.assertEqual(list(round(v, 6) for v in session.world.body),
                         control["final_body"])
        self.assertEqual(events[-1]["terminal"],
                         "DEAD" if control["terminal"] == "dead" else "CENSORED")

    def test_engineering_observation_is_neutral_and_paid(self):
        from i3.lab.perception_frame_evidence import prepare, settle

        self.seed = 981672544
        (self.root / "observed").mkdir()
        (self.root / "control").mkdir()
        observed = self.begin(index=601, root=self.root / "observed", horizon=4)
        control = self.begin(index=602, root=self.root / "control", horizon=4)
        for t in range(4):
            expected_here = observed.world.capture()["here"][0]
            before = observed.mind.pos
            event, obs = observed.step_with_perception()
            plain = control.step()
            for field in ("pos", "action", "param", "sequence", "receipt", "terminal"):
                self.assertEqual(event[field], plain[field])
            self.assertNotIn("retained", event["receipt"])
            retained = obs["retained"]
            self.assertEqual(retained.origin, before)
            frame = prepare(epoch=t + 1, tick_before=t, origin=before,
                            processed=True, encoded=dict(retained.cells))
            self.assertIs(dict(frame.cells)[before], expected_here)
            paid = settle(frame, committed_tick=event["sequence"],
                          decision_accounting=obs["decision_accounting"]).decision_paid
            self.assertEqual(paid, tuple(event["receipt"]["decision_paid"][k]
                                         for k in ("energy", "vigilance")))
            self.assertTrue(all(amount > 0 for amount in paid))
        self.assertEqual(event["terminal"], "CENSORED")
        with self.assertRaises(PermissionError):
            observed.step_with_perception()

    def test_processing_denial_exports_no_previous_cells_or_debit(self):
        spec = replace(self.spec, body=(0.04, *self.spec.body[1:]))
        self.seed = 981672545
        session = self.begin(index=604, spec=spec, horizon=1)
        event, obs = session.step_with_perception()
        self.assertIsNone(obs["retained"].cells)
        self.assertEqual(event["receipt"]["decision_paid"], {"energy": 0.0, "vigilance": 0.0})
        self.assertTrue(all(amount == 0 for channel in obs["decision_accounting"].values()
                            for amount in channel.values()))

    def test_observer_fault_is_distinct_from_failed_native_commit(self):
        session = self.begin(index=603, horizon=3)
        with patch("i3.runtime.native_engineering_session.project_retained_perception",
                   side_effect=ValueError("injected observation failure")):
            event, obs = session.step_with_perception()
        self.assertEqual(obs, {"error": "DECISION_OBSERVATION_FAILED"})
        self.assertEqual(inspect_steps(self.root, session.claim)["head_sha256"],
                         event["head_sha256"])
        self.assertEqual(event["sequence"], 1)
        with patch.object(World, "step", side_effect=RuntimeError("injected motor failure")):
            with self.assertRaisesRegex(RuntimeError, "injected motor"):
                session.step_with_perception()
        with self.assertRaisesRegex(PermissionError, "uncertain prepared motor"):
            inspect_steps(self.root, session.claim)
        with self.assertRaises(PermissionError):
            session.step_with_perception()

    def test_reconstructed_perception_survives_earlier_observer_error(self):
        # The first step was committed, but its detached observation is lost.
        # Reconstruction must not rewrite that receipt or synthesize the frame.
        self.seed = 981672544
        control_path, writer_path, anchor = (
            self.root / k for k in ("control", "resume", "witness")
        )
        for path in (control_path, writer_path, anchor):
            path.mkdir()
        control = self.begin(index=601, root=control_path, horizon=4)
        writer = self.begin(index=602, root=writer_path, horizon=4, witness_dir=anchor)

        def compare_events(actual, expected):
            for field in ("pos", "action", "param", "sequence", "receipt", "terminal"):
                self.assertEqual(actual[field], expected[field], field)

        expected, expected_obs = control.step_with_perception()
        self.assertIsNotNone(expected_obs["retained"].cells)
        with patch("i3.runtime.native_engineering_session.project_retained_perception",
                   side_effect=ValueError("injected observation failure")):
            first, dropped = writer.step_with_perception()
        compare_events(first, expected)
        self.assertEqual(dropped, {"error": "DECISION_OBSERVATION_FAILED"})
        self.assertNotIn("retained", first["receipt"])
        claim = writer.claim
        prior = inspect_steps(writer_path, claim)
        self.assertEqual(prior["sequence"], 1)
        self.assertEqual(prior["head_sha256"], first["head_sha256"])
        del writer

        resumed = NativeEngineeringSession.reconstruct(
            writer_path, claim, genome=self.genome, spec=self.spec, witness_directory=anchor)
        self.assertEqual(inspect_steps(writer_path, claim), prior)
        for seq in (2, 3, 4):
            expected, expected_obs = control.step_with_perception()
            event, obs = resumed.step_with_perception()
            compare_events(event, expected)
            self.assertEqual(obs, expected_obs)
            self.assertIsNotNone(obs["retained"].cells)
            self.assertEqual(event["sequence"], seq)
            self.assertTrue(all(v > 0 for v in event["receipt"]["decision_paid"].values()))
        self.assertEqual(event["terminal"], "CENSORED")
        final = inspect_steps(writer_path, claim)
        self.assertEqual(final["sequence"], 4)
        self.assertEqual(len(final["events"]), 4)
        self.assertEqual(final["events"][0], prior["events"][0])

    def test_accounting_export_failure_keeps_motor_and_paid_receipt(self):
        self.seed = 981672544
        control_dir = self.root / "control"
        writer_dir = self.root / "writer"
        anchor_dir = self.root / "witness"
        for p in (control_dir, writer_dir, anchor_dir):
            p.mkdir()
        control = self.begin(index=601, root=control_dir, horizon=2)
        writer = self.begin(index=602, root=writer_dir, horizon=2, witness_dir=anchor_dir)
        expected, expected_obs = control.step_with_perception()
        self.assertIsNotNone(expected_obs["retained"].cells)
        orig_step = World.step
        def step_without_export(world, *args, **kwargs):
            result = orig_step(world, *args, **kwargs)
            data = result["cognitive_accounting"]["energy"]
            result["cognitive_accounting"]["energy"] = _AccountingExportUnavailable(data)
            return result
        with patch.object(World, "step", step_without_export):
            actual, obs = writer.step_with_perception()
        self.assertEqual(obs, {"error": "ACCOUNTING_OBSERVATION_FAILED"})
        for key in ("pos", "action", "param", "sequence", "receipt", "terminal"):
            self.assertEqual(actual[key], expected[key], key)
        self.assertTrue(all(x > 0 for x in actual["receipt"]["decision_paid"].values()))
        self.assertEqual(inspect_steps(writer_dir, writer.claim)["head_sha256"],
                         actual["head_sha256"])
        second, second_obs = writer.step_with_perception()
        control_second, control_obs = control.step_with_perception()
        self.assertEqual(second["receipt"], control_second["receipt"])
        self.assertEqual(second_obs, control_obs)
        self.assertEqual(second["terminal"], "CENSORED")

    def test_missing_paid_amount_is_not_an_observer_only_error(self):
        self.seed = 981672544
        writer = self.begin(index=602, horizon=2)
        orig_step = World.step
        def step_without_paid(world, *args, **kwargs):
            result = orig_step(world, *args, **kwargs)
            del result["cognitive_accounting"]["energy"]["paid"]
            return result
        with patch.object(World, "step", step_without_paid):
            with self.assertRaisesRegex(KeyError, "paid"):
                writer.step_with_perception()
        self.assertEqual(writer.world.t, 1)
        with self.assertRaisesRegex(PermissionError, "uncertain prepared motor"):
            inspect_steps(self.root, writer.claim)
        with self.assertRaises(PermissionError):
            writer.step_with_perception()

    def test_second_step_export_failure_preserves_restart_receipt_chain(self):
        self.seed = 981672544
        control_root, journal, anchor = (self.root / p for p in ("control", "journal", "anchor"))
        for path in (control_root, journal, anchor):
            path.mkdir()
        control = self.begin(index=611, root=control_root, horizon=4)
        writer = self.begin(index=612, root=journal, horizon=4, witness_dir=anchor)
        first, first_capture = writer.step_with_perception()
        ref1, ref1_capture = control.step_with_perception()
        self.assertEqual(first["receipt"], ref1["receipt"])
        self.assertIsNotNone(first_capture["retained"].cells)
        self.assertEqual(first_capture, ref1_capture)
        ref2, ref2_capture = control.step_with_perception()
        self.assertIsNotNone(ref2_capture["retained"].cells)
        original = World.step
        def fail_only_accounting_export(world, *args, **kwargs):
            result = original(world, *args, **kwargs)
            data = result["cognitive_accounting"]["energy"]
            result["cognitive_accounting"]["energy"] = _AccountingExportUnavailable(data)
            return result
        with patch.object(World, "step", fail_only_accounting_export):
            step2, capture2 = writer.step_with_perception()
        self.assertEqual(capture2, {"error": "ACCOUNTING_OBSERVATION_FAILED"})
        self.assertEqual(step2["receipt"], ref2["receipt"])
        self.assertTrue(all(v > 0 for v in step2["receipt"]["decision_paid"].values()))
        claim = writer.claim
        prior = inspect_steps(journal, claim)
        self.assertEqual(prior["sequence"], 2)
        self.assertEqual(prior["head_sha256"], step2["head_sha256"])
        del writer
        resumed = NativeEngineeringSession.reconstruct(
            journal, claim, genome=self.genome, spec=self.spec, witness_directory=anchor)
        self.assertEqual(inspect_steps(journal, claim), prior)
        for seq in (3, 4):
            expected, expected_capture = control.step_with_perception()
            event, capture = resumed.step_with_perception()
            for field in ("pos", "action", "param", "sequence", "receipt", "terminal"):
                self.assertEqual(event[field], expected[field], field)
            self.assertEqual(event["sequence"], seq)
            self.assertEqual(capture, expected_capture)
            self.assertIsNotNone(capture["retained"].cells)
        final = inspect_steps(journal, claim)
        self.assertEqual(final["events"][:2], prior["events"])
        self.assertEqual(final["sequence"], 4)
        self.assertEqual(event["terminal"], "CENSORED")

    def test_prepared_interrupted_motor_cannot_replay(self):
        session = self.begin(horizon=2)
        with patch.object(World, "step", side_effect=RuntimeError("injected motor failure")):
            with self.assertRaisesRegex(RuntimeError, "injected motor"):
                session.step()
        with self.assertRaisesRegex(PermissionError, "uncertain prepared motor"):
            inspect_steps(self.root, session.claim)
        with self.assertRaises(PermissionError):
            session.step()
        with self.assertRaises(PermissionError):
            self.begin(horizon=2)  # cannot rebirth same local index

    def test_binding_to_exact_source_world_genome_before_reservation(self):
        claim = make_engineering_claim(birth_index=4, genome=self.genome,
                                       spec=self.spec, life_seed=self.seed)
        changed = replace(self.spec, name="not-the-same-world")
        with self.assertRaises(PermissionError):
            NativeEngineeringSession.begin(
                self.root, claim, genome=self.genome, spec=changed, horizon=2)
        self.assertFalse((self.root / "i3_birth_reservations.sqlite3").exists())
        bad_genome = midpoint()
        bad_genome["genes"]["alpha"] += 0.001
        with self.assertRaises(PermissionError):
            NativeEngineeringSession.begin(
                self.root, claim, genome=bad_genome, spec=self.spec, horizon=2)
        self.assertFalse((self.root / "i3_birth_reservations.sqlite3").exists())
        with self.assertRaises(ValueError):
            NativeEngineeringSession.begin(
                self.root, claim, genome=self.genome, spec=self.spec, horizon=101)

    def test_virgin_unpaid_mind_mutation_rejected_before_prepare_or_motor(self):
        session = self.begin(horizon=3)
        session.mind.values[0][0] += 0.0001
        with patch.object(World, "step", side_effect=AssertionError(
                "virgin motor must not run")) as motor:
            with self.assertRaisesRegex(PermissionError, "unsealed native genesis"):
                session.step()
        motor.assert_not_called()
        ledger = inspect_steps(self.root, session.claim)
        self.assertEqual(ledger["sequence"], 0)
        self.assertEqual(ledger["events"], [])
        self.assertEqual(session.world.t, 0)
        with self.assertRaises(PermissionError):
            session.step()

    def test_virgin_hidden_world_mutation_rejected_before_prepare_or_motor(self):
        session = self.begin(horizon=3)
        # Hidden token-effect laws are never in the first-person capture,
        # and changing them must not bypass the native birth state pin.
        session.world.effects["forged-unobserved-token"] = (3.0, 0.0)
        with patch.object(World, "step", side_effect=AssertionError(
                "virgin motor must not run")) as motor:
            with self.assertRaisesRegex(PermissionError, "unsealed native genesis"):
                session.step()
        motor.assert_not_called()
        ledger = inspect_steps(self.root, session.claim)
        self.assertEqual(ledger["sequence"], 0)
        self.assertEqual(ledger["events"], [])
        self.assertEqual(session.world.t, 0)

    def test_reconstructed_virgin_state_also_denies_unpaid_mutation(self):
        session = self.begin(horizon=3)
        reconstructed = NativeEngineeringSession.reconstruct(
            self.root, session.claim, genome=self.genome, spec=self.spec)
        reconstructed.mind.values[0][0] += 0.0001
        with patch.object(World, "step", side_effect=AssertionError(
                "virgin motor must not run")) as motor:
            with self.assertRaisesRegex(PermissionError, "unsealed native genesis"):
                reconstructed.step()
        motor.assert_not_called()
        self.assertEqual(inspect_steps(self.root, session.claim)["sequence"], 0)

    def test_mutated_in_process_mind_state_fails_before_second_motor(self):
        session = self.begin(horizon=3)
        session.step()
        before_t = session.world.t
        session.mind.values[0][0] += 0.0001
        with self.assertRaisesRegex(PermissionError, "in-memory native state"):
            session.step()
        self.assertEqual(session.world.t, before_t)
        self.assertEqual(inspect_steps(self.root, session.claim)["sequence"], before_t)

    def test_real_physical_death_is_irreversible(self):
        terminal_spec = WorldSpec(
            name="engineering-inevitable-water-death", width=1, height=1,
            spawn=(0, 0), body=(75.0, 60.0, 0.1, 80.0, 80.0),
            laws=BodyLaws(water_decay=4.0))
        session = self.begin(spec=terminal_spec, horizon=3)
        out = session.step()
        self.assertEqual(out["terminal"], "DEAD")
        self.assertIn("zero_water", out["receipt"]["death_causes"])
        self.assertEqual(out["receipt"]["learning_paid"],
                         {"energy": 0.0, "vigilance": 0.0})
        with self.assertRaises(PermissionError):
            session.step()

    def test_deterministic_reconstruction_matches_uninterrupted_world(self):
        first = self.begin(horizon=4)
        old_receipts = [first.step()["receipt"] for _ in range(2)]
        claim = first.claim
        del first
        recovered = NativeEngineeringSession.reconstruct(
            self.root, claim, genome=self.genome, spec=self.spec)
        self.assertEqual(recovered.world.t, 2)
        self.assertEqual(recovered.head, inspect_steps(self.root, claim)["head_sha256"])
        with tempfile.TemporaryDirectory() as other:
            independent = self.begin(index=2, horizon=4, root=Path(other))
            for expected in old_receipts:
                self.assertEqual(independent.step()["receipt"], expected)
            expected_next = independent.step()
        actual_next = recovered.step()
        self.assertEqual(actual_next["receipt"], expected_next["receipt"])
        self.assertEqual(actual_next["pos"], expected_next["pos"])
        self.assertEqual(actual_next["terminal"], expected_next["terminal"])

    def test_new_python_process_reconstructs_then_commits_one_more_step(self):
        original = self.begin(horizon=4)
        original.step()
        script = '''\
from pathlib import Path
import sqlite3
import json
from i3.lab.dev_worlds import dev_long_corridor
from i3.modules.genome import midpoint
from i3.runtime.native_engineering_session import NativeEngineeringSession,make_engineering_claim
root = Path(%r)
spec,genome = dev_long_corridor(),midpoint()
claim = make_engineering_claim(birth_index=1,genome=genome,spec=spec,life_seed=7719)
reconstructed = NativeEngineeringSession.reconstruct(root,claim,genome=genome,spec=spec)
assert reconstructed.world.t == 1
print(json.dumps(reconstructed.step(),sort_keys=True))
''' % str(self.root)
        repo = Path(__file__).resolve().parents[2]
        env = dict(os.environ)
        env["PYTHONPATH"] = str(repo / "src") + os.pathsep + env.get("PYTHONPATH", "")
        done = subprocess.run([sys.executable, "-c", script], cwd=repo,
                              env=env, text=True, capture_output=True, timeout=40)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        recovered_result = json.loads(done.stdout.strip())
        self.assertEqual(recovered_result["sequence"], 2)
        self.assertEqual(inspect_steps(self.root, original.claim)["sequence"], 2)
        with self.assertRaises(PermissionError):
            original.step()  # stale owner cannot commit another motor

    def test_two_native_writers_share_one_prepared_motor(self):
        for hold_before_seal in (True, False):
            with self.subTest(hold_before_seal=hold_before_seal):
                root = self.root / str(hold_before_seal)
                root.mkdir()
                writer = self.begin(root=root, horizon=3)
                competitor = NativeEngineeringSession.reconstruct(
                    root, writer.claim, genome=self.genome, spec=self.spec)
                before = inspect_steps(root, writer.claim)
                self.assertEqual(writer.head, competitor.head)
                self.assertEqual(before["sequence"], 0)

                rendezvous = Barrier(2, timeout=5)
                motor_entered, writer_finished, competitor_checked = Event(), Event(), Event()
                native_prepare, native_step = native.prepare, World.step
                prepare_attempts, committed_preparations, motors = [], [], []

                def prepare(*args, **kwargs):
                    # Label the worker, not the native intent (which must be identical).
                    label = ("writer" if current_thread().name.startswith("winner")
                             else "competitor")
                    prepare_attempts.append((label, kwargs["expected_head"], kwargs["intent"]))
                    rendezvous.wait()
                    try:
                        if label == "competitor":
                            ready = motor_entered if hold_before_seal else writer_finished
                            if not ready.wait(5):
                                raise AssertionError("winner did not reach expected phase")
                        result = native_prepare(*args, **kwargs)
                        committed_preparations.append(label)
                        return result
                    finally:
                        if label == "competitor":
                            competitor_checked.set()

                def world_step(world, *args, **kwargs):
                    motors.append(world)
                    if world is writer.world:
                        motor_entered.set()
                        if hold_before_seal and not competitor_checked.wait(5):
                            raise AssertionError("competitor did not check PREPARED")
                    return native_step(world, *args, **kwargs)

                def run_writer():
                    try:
                        return writer.step()
                    finally:
                        writer_finished.set()

                with (patch.object(native, "prepare", prepare),
                      patch.object(World, "step", world_step),
                      ThreadPoolExecutor(1, thread_name_prefix="winner") as winner_pool,
                      ThreadPoolExecutor(1, thread_name_prefix="loser") as loser_pool):
                    winner = winner_pool.submit(run_writer)
                    loser = loser_pool.submit(competitor.step)
                    pattern = ("uncertain prepared motor" if hold_before_seal
                               else "stale writer or terminal")
                    with self.assertRaisesRegex(PermissionError, pattern):
                        loser.result(timeout=12)
                    result = winner.result(timeout=12)

                attempts = {label: (head, intent) for label, head, intent in prepare_attempts}
                self.assertEqual(len(prepare_attempts), 2)
                self.assertEqual(attempts["writer"], attempts["competitor"])
                self.assertEqual(attempts["writer"][0], before["head_sha256"])
                self.assertEqual(committed_preparations, ["writer"])
                self.assertEqual(len(motors), 1)
                self.assertIs(motors[0], writer.world)
                self.assertEqual(competitor.world.t, 0)
                final = inspect_steps(root, writer.claim)
                self.assertEqual(final["sequence"], 1)
                self.assertEqual(final["head_sha256"], result["head_sha256"])
                self.assertEqual([x["receipt"] for x in final["events"]], [result["receipt"]])
                self.assertEqual(final["terminal"], "OPEN")
                with self.assertRaisesRegex(PermissionError, "failed or terminal"):
                    competitor.step()

    def _assert_reconstruct_rejects_advancing_head(self, writer):
        root, claim = writer.directory, writer.claim
        writer.step()
        initial = inspect_steps(root, claim)
        original_capture = World.capture
        advanced = []
        options = dict(genome=self.genome, spec=self.spec,
                       witness_directory=writer.witness_directory,
                       remote_witness=writer.remote_witness)

        def capture(world):
            # Advance another session at a deterministic boundary during
            # detached replay, without sleeps or retries.
            if world is not writer.world and not advanced:
                advanced.append(writer.step())
            return original_capture(world)

        with patch.object(World, "capture", capture):
            with self.assertRaisesRegex(PermissionError, "head changed during reconstruction"):
                NativeEngineeringSession.reconstruct(root, claim, **options)
        self.assertEqual(len(advanced), 1)
        latest = inspect_steps(root, claim)
        self.assertEqual(latest["sequence"], initial["sequence"] + 1)
        self.assertEqual(latest["head_sha256"], advanced[0]["head_sha256"])
        self.assertEqual(latest["events"][:1], initial["events"])
        self.assertEqual(latest["terminal"], "OPEN")
        stable = NativeEngineeringSession.reconstruct(root, claim, **options)
        self.assertEqual(stable.head, latest["head_sha256"])
        self.assertEqual(stable.world.t, latest["sequence"])

    def test_reconstruct_rejects_head_advanced_during_detached_replay(self):
        for anchored in (False, True):
            with self.subTest(anchored=anchored), tempfile.TemporaryDirectory() as work:
                root = Path(work) / "ledger"
                root.mkdir()
                anchor = Path(work) / "anchor" if anchored else None
                if anchor is not None:
                    anchor.mkdir()
                self._assert_reconstruct_rejects_advancing_head(
                    self.begin(root=root, horizon=4, witness_dir=anchor))

    def test_remote_reconstruct_rejects_head_advanced_during_detached_replay(self):
        with self.remote_authority() as (remote, _, _, _):
            self._assert_reconstruct_rejects_advancing_head(
                self.begin(horizon=4, remote=remote))

    def test_uncertain_or_terminal_history_is_never_reconstructed(self):
        session = self.begin(horizon=2)
        with patch.object(World, "step", side_effect=RuntimeError("crash after prepare")):
            with self.assertRaises(RuntimeError):
                session.step()
        with self.assertRaisesRegex(PermissionError, "uncertain prepared motor"):
            NativeEngineeringSession.reconstruct(
                self.root, session.claim, genome=self.genome, spec=self.spec)
        with tempfile.TemporaryDirectory() as other:
            old = self.begin(index=9, horizon=1, root=Path(other))
            self.assertEqual(old.step()["terminal"], "CENSORED")
            with self.assertRaisesRegex(PermissionError, "terminal"):
                NativeEngineeringSession.reconstruct(
                    Path(other), old.claim, genome=self.genome, spec=self.spec)

    def test_separate_witness_survives_new_process_and_binds_native_steps(self):
        with tempfile.TemporaryDirectory() as anchor_dir:
            local_witness = Path(anchor_dir)
            session = self.begin(horizon=4, witness_dir=local_witness)
            session.step()
            first = witness.verify(local_witness, self.root, session.claim)
            self.assertEqual(first["sequence"], 1)
            self.assertFalse(first["off_host_monotonic"])
            with self.assertRaisesRegex(PermissionError, "cannot be bypassed"):
                NativeEngineeringSession.reconstruct(
                    self.root, session.claim, genome=self.genome, spec=self.spec)
            script = '''from pathlib import Path
import json
from i3.lab.dev_worlds import dev_long_corridor
from i3.modules.genome import midpoint
from i3.runtime.native_engineering_session import NativeEngineeringSession,make_engineering_claim
root,external = Path(%r),Path(%r)
spec,genome = dev_long_corridor(),midpoint()
claim = make_engineering_claim(birth_index=1,genome=genome,spec=spec,life_seed=7719)
reconstructed = NativeEngineeringSession.reconstruct(root,claim,genome=genome,spec=spec,
                                                       witness_directory=external)
print(json.dumps(reconstructed.step(),sort_keys=True))
''' % (str(self.root), str(local_witness))
            repo = Path(__file__).resolve().parents[2]
            env = dict(os.environ)
            env["PYTHONPATH"] = str(repo / "src") + os.pathsep + env.get("PYTHONPATH", "")
            done = subprocess.run([sys.executable, "-c", script], cwd=repo,
                                  env=env, text=True, capture_output=True, timeout=40)
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            self.assertEqual(json.loads(done.stdout)["sequence"], 2)
            self.assertEqual(witness.verify(local_witness, self.root, session.claim)["sequence"], 2)
            with self.assertRaises(PermissionError):
                session.step()  # stale original process cannot apply motor

    def test_old_complete_ledger_rejected_against_newer_separate_witness(self):
        with tempfile.TemporaryDirectory() as anchor_dir:
            session = self.begin(horizon=4, witness_dir=Path(anchor_dir))
            session.step()
            backup = self.root / "old.sqlite3"
            with sqlite3.connect(self.root / STEP_DB_NAME) as src:
                with sqlite3.connect(backup) as dst:
                    src.backup(dst)
            session.step()
            self.assertEqual(witness.verify(anchor_dir, self.root, session.claim)["sequence"], 2)
            os.replace(backup, self.root / STEP_DB_NAME)
            for ending in ("-wal", "-shm"):
                candidate = self.root / (STEP_DB_NAME + ending)
                if candidate.exists():
                    candidate.unlink()
            # The old ledger is internally consistent, but it is NOT latest.
            self.assertEqual(inspect_steps(self.root, session.claim)["sequence"], 1)
            with self.assertRaisesRegex(PermissionError, "witness rejects"):
                NativeEngineeringSession.reconstruct(
                    self.root, session.claim, genome=self.genome, spec=self.spec,
                    witness_directory=anchor_dir)

    def test_crash_before_witness_prepare_cannot_execute_native_motor(self):
        with tempfile.TemporaryDirectory() as anchor_dir:
            session = self.begin(horizon=3, witness_dir=Path(anchor_dir))
            with patch.object(witness, "prepared", side_effect=RuntimeError("witness unavailable")):
                with patch.object(World, "step", side_effect=AssertionError("motor executed")):
                    with self.assertRaisesRegex(RuntimeError, "witness unavailable"):
                        session.step()
            with self.assertRaisesRegex(PermissionError, "uncertain prepared motor"):
                NativeEngineeringSession.reconstruct(
                    self.root, session.claim, genome=self.genome, spec=self.spec,
                    witness_directory=anchor_dir)

    def test_after_seal_before_witness_commit_fails_closed(self):
        with tempfile.TemporaryDirectory() as anchor_dir:
            session = self.begin(horizon=3, witness_dir=Path(anchor_dir))
            with patch.object(witness, "committed", side_effect=RuntimeError("seal witness crash")):
                with self.assertRaisesRegex(RuntimeError, "seal witness crash"):
                    session.step()
            self.assertEqual(inspect_steps(self.root, session.claim)["sequence"], 1)
            with self.assertRaisesRegex(PermissionError, "witness rejects"):
                NativeEngineeringSession.reconstruct(
                    self.root, session.claim, genome=self.genome, spec=self.spec,
                    witness_directory=anchor_dir)

    @contextmanager
    def remote_authority(self):
        # Separate real server process and durable database, loopback test only.
        with tempfile.TemporaryDirectory() as outside:
            key = bytes(range(32))
            authority_id = "d" * 64
            with socket.socket() as sock:
                sock.bind(("127.0.0.1", 0))
                port = sock.getsockname()[1]
            repo = Path(__file__).resolve().parents[2]
            env = dict(os.environ)
            env["PYTHONPATH"] = str(repo / "src") + os.pathsep + env.get("PYTHONPATH", "")
            service = subprocess.Popen([
                sys.executable, "-m", "i3.lab.engineering_remote_authority",
                "--database", str(Path(outside)/"remote.sqlite3"),
                "--authority-id", authority_id, "--key-hex", key.hex(),
                "--port", str(port)], cwd=repo, env=env,
                stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            try:
                for _ in range(120):
                    if service.poll() is not None:
                        self.fail("remote authority quit: " + service.stderr.read().decode())
                    try:
                        with socket.create_connection(("127.0.0.1", port), .2):
                            break
                    except OSError:
                        time.sleep(.03)
                else:
                    self.fail("remote authority did not start")
                client = RemoteEngineeringWitness(
                    "http://127.0.0.1:%d" % port,
                    key=key, authority_id=authority_id,
                    allow_test_loopback_http=True, timeout=1)
                yield client, port, key, authority_id
            finally:
                service.terminate()
                service.wait(timeout=5)
                service.stderr.close()

    def test_remote_cas_native_paid_motor_and_second_process_restart(self):
        with self.remote_authority() as (remote, port, key, aid):
            session = self.begin(horizon=4, remote=remote)
            first = session.step()
            self.assertEqual(first["witness_mode"], REMOTE_MODE)
            self.assertTrue(first["remote_witness_transport"])
            self.assertFalse(first["independent_m11_antirollback"])
            script = '''from pathlib import Path
import json
from i3.lab.dev_worlds import dev_long_corridor
from i3.modules.genome import midpoint
from i3.runtime.native_engineering_session import NativeEngineeringSession,make_engineering_claim
from i3.runtime.engineering_remote_witness import RemoteEngineeringWitness
root=Path(%r)
client=RemoteEngineeringWitness("http://127.0.0.1:%d",key=bytes.fromhex(%r),
    authority_id=%r,allow_test_loopback_http=True)
spec,genome=dev_long_corridor(),midpoint()
claim=make_engineering_claim(birth_index=1,genome=genome,spec=spec,life_seed=7719)
session=NativeEngineeringSession.reconstruct(root,claim,genome=genome,spec=spec,
                                             remote_witness=client)
print(json.dumps(session.step(),sort_keys=True))
''' % (str(self.root), port, key.hex(), aid)
            repo = Path(__file__).resolve().parents[2]
            env = dict(os.environ)
            env["PYTHONPATH"] = str(repo / "src") + os.pathsep + env.get("PYTHONPATH", "")
            done = subprocess.run([sys.executable,"-c",script],cwd=repo,env=env,
                                  text=True,capture_output=True,timeout=40)
            self.assertEqual(done.returncode,0,done.stdout+done.stderr)
            self.assertEqual(json.loads(done.stdout)["sequence"],2)
            self.assertEqual(remote.verify(session.claim,inspect_steps(self.root,session.claim))["sequence"],2)
            with self.assertRaises(PermissionError):
                session.step() # stale process cannot act, even with credentials

    def test_common_local_birth_and_ledger_rollback_blocked_by_remote(self):
        with self.remote_authority() as (remote,*_):
            session = self.begin(horizon=4,remote=remote)
            session.step()
            snapshots=[]
            for name in ("i3_birth_reservations.sqlite3", STEP_DB_NAME):
                saved = self.root/("backup_"+name)
                with closing(sqlite3.connect(self.root/name)) as src:
                    with closing(sqlite3.connect(saved)) as dst:
                        src.backup(dst)
                snapshots.append((name,saved))
            session.step()
            for name,saved in snapshots:
                os.replace(saved,self.root/name)
                for suffix in ("-wal","-shm"):
                    extra=self.root/(name+suffix)
                    if extra.exists(): extra.unlink()
            old = inspect_steps(self.root,session.claim)
            self.assertEqual(old["sequence"],1)
            with self.assertRaisesRegex(PermissionError,"remote authority rejects"):
                NativeEngineeringSession.reconstruct(self.root,session.claim,
                    genome=self.genome,spec=self.spec,remote_witness=remote)
            with self.assertRaises(PermissionError):
                session.step()

    def test_remote_prepare_failure_never_executes_native_motor(self):
        with self.remote_authority() as (remote,*_):
            session = self.begin(horizon=3,remote=remote)
            with patch.object(remote,"prepared",side_effect=PermissionError("lost authority")):
                with patch.object(World,"step",side_effect=AssertionError("motor executed")):
                    with self.assertRaisesRegex(PermissionError,"lost authority"):
                        session.step()
            with self.assertRaisesRegex(PermissionError,"uncertain prepared motor"):
                NativeEngineeringSession.reconstruct(self.root,session.claim,
                    genome=self.genome,spec=self.spec,remote_witness=remote)

    def test_after_local_commit_remote_unacknowledged_stays_blocked(self):
        with self.remote_authority() as (remote,*_):
            session = self.begin(horizon=3,remote=remote)
            with patch.object(remote,"committed",side_effect=PermissionError("ack lost")):
                with self.assertRaisesRegex(PermissionError,"ack lost"):
                    session.step()
            self.assertEqual(inspect_steps(self.root,session.claim)["sequence"],1)
            with self.assertRaisesRegex(PermissionError,"remote authority rejects"):
                NativeEngineeringSession.reconstruct(self.root,session.claim,
                    genome=self.genome,spec=self.spec,remote_witness=remote)

    def _assert_reconstruct_after_witness_commit_return_lost(self, session, anchor):
        # Both durable heads advance before the caller loses the return.
        commit = anchor.committed
        motors = []
        real_step = World.step

        def count_step(world, *args, **kwargs):
            motors.append(world)
            return real_step(world, *args, **kwargs)

        def commit_then_lose_return(*args, **kwargs):
            commit(*args, **kwargs)
            raise TimeoutError("witness committed but caller lost the return")

        root, claim = session.directory, session.claim
        options = dict(genome=self.genome, spec=self.spec,
                       witness_directory=session.witness_directory,
                       remote_witness=session.remote_witness)
        genesis = session.head
        with patch.object(World, "step", count_step):
            with patch.object(anchor, "committed", side_effect=commit_then_lose_return):
                with self.assertRaisesRegex(TimeoutError, "caller lost the return"):
                    session.step()
            self.assertEqual(len(motors), 1)
            self.assertIs(motors[0], session.world)
            self.assertEqual(session.head, genesis)
            self.assertEqual(session.world.t, 1)
            view = inspect_steps(root, claim)
            self.assertEqual(view["sequence"], 1)
            self.assertNotEqual(view["head_sha256"], genesis)
            if session.remote_witness is not None:
                witness_view = anchor.verify(claim, view)
            else:
                witness_view = anchor.verify(session.witness_directory, root, claim, view)
            self.assertEqual(witness_view["sequence"], 1)
            with self.assertRaisesRegex(PermissionError, "failed or terminal"):
                session.step()
            self.assertEqual(len(motors), 1)

        # Detached reconstruction must preserve the existing receipt and
        # admit only sequence 2 next.
        recovered = NativeEngineeringSession.reconstruct(root, claim, **options)
        self.assertEqual(recovered.world.t, 1)
        self.assertEqual(recovered.head, view["head_sha256"])
        self.assertEqual(inspect_steps(root, claim), view)
        self.assertEqual(recovered.step()["sequence"], 2)
        latest = inspect_steps(root, claim)
        self.assertEqual(latest["sequence"], 2)
        self.assertEqual(latest["events"][:1], view["events"])

    def test_local_witness_commit_return_lost_recovers_at_durable_head(self):
        with tempfile.TemporaryDirectory() as anchor_dir:
            session = self.begin(horizon=3, witness_dir=Path(anchor_dir))
            self._assert_reconstruct_after_witness_commit_return_lost(session, witness)

    def test_remote_witness_commit_return_lost_recovers_at_durable_head(self):
        with self.remote_authority() as (remote, *_):
            session = self.begin(horizon=3, remote=remote)
            self._assert_reconstruct_after_witness_commit_return_lost(session, remote)

    def test_remote_mode_is_bound_and_cannot_degrade_to_local_or_none(self):
        with self.remote_authority() as (remote,*_):
            session = self.begin(horizon=4,remote=remote)
            session.step()
            with self.assertRaisesRegex(PermissionError,"cannot be bypassed"):
                NativeEngineeringSession.reconstruct(self.root,session.claim,
                    genome=self.genome,spec=self.spec)
            with tempfile.TemporaryDirectory() as d:
                with self.assertRaisesRegex(PermissionError,"cannot be bypassed"):
                    NativeEngineeringSession.reconstruct(self.root,session.claim,
                        genome=self.genome,spec=self.spec,witness_directory=Path(d))
            with self.assertRaises(ValueError):
                NativeEngineeringSession.begin(self.root,session.claim,
                    genome=self.genome,spec=self.spec,horizon=4,
                    witness_directory=Path(self.root.parent),remote_witness=remote)

    def test_no_cross_generation_or_m11_compatibility_entrypoint(self):
        import inspect
        from i3.runtime import native_engineering_session
        source = inspect.getsource(native_engineering_session)
        for forbidden in ("i1lab", "from i2", "import i1", "pickle", "active_generation"):
            self.assertNotIn(forbidden, source)
        self.assertFalse(hasattr(NativeEngineeringSession, "resume"))
        self.assertFalse(hasattr(NativeEngineeringSession, "recover"))


if __name__ == "__main__":
    unittest.main()
