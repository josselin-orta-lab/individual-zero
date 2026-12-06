"""Exercise the sealed observer path on engineering fixtures, never a cohort."""

from dataclasses import replace
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from i3.lab.dev_worlds import dev_long_corridor
from i3.lab.perception_coverage_ledger import read_site_coverage
from i3.lab.perception_frame_envelope import evidence_digest
from i3.lab.perception_native_adapter import NativePerceptionPrefix
from i3.lab.perception_site_return import ReturnStatus
from i3.modules.genome import midpoint
from i3.modules.world import World
from i3.runtime.engineering_step_ledger import inspect
from i3.runtime.native_engineering_session import NativeEngineeringSession, make_engineering_claim


class NativePerceptionPrefixTests(unittest.TestCase):
    def begin(self, index, horizon, *, low_energy=False):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        directory = Path(root.name)
        spec, genome = dev_long_corridor(), midpoint()
        if low_energy:
            spec = replace(spec, body=(0.04, *spec.body[1:]))
        claim = make_engineering_claim(birth_index=index, genome=genome,
                                       spec=spec, life_seed=780431270 + index)
        session = NativeEngineeringSession.begin(
            directory, claim, genome=genome, spec=spec, horizon=horizon)
        return directory, claim, session

    def cold_read(self, directory, claim, horizon, prefix):
        native = inspect(directory, claim)
        unit = {"unit_id": "software/native-adapter", "manifest_id": "9" * 64}
        bundle = {"rows": prefix.rows, "partial": prefix.partial}
        digest = evidence_digest(**unit, **bundle, native_head=native["head_sha256"],
                                 expected_steps=tuple(e["head"] for e in native["events"]))
        # The digest is accepted separately by the cold reader; this fixture
        # deliberately makes no claim of independent storage or M11 authority.
        return read_site_coverage(directory, claim, planned_horizon=horizon,
                                  expected_digest=digest, **unit, **bundle)

    def test_paid_native_prefix_to_cold_terminal_coverage(self):
        directory, claim, session = self.begin(7201, 4)
        prefix = NativePerceptionPrefix()
        self.assertTrue(prefix.partial)
        for t in range(1, 5):
            origin = session.mind.pos
            event, obs = session.step_with_perception()
            row = prefix.append(event, obs)
            self.assertEqual(row.native_step_sha256, event["head_sha256"])
            self.assertEqual(row.frame.pending.origin, origin)
            self.assertEqual(row.frame.pending.epoch, t)
            self.assertEqual(row.frame.pending.tick_before, t - 1)
        self.assertFalse(prefix.partial)
        result = self.cold_read(directory, claim, 4, prefix)
        self.assertEqual((result.native_terminal, result.native_ticks), ("CENSORED", 4))
        self.assertIsNot(result.return_result.status, ReturnStatus.INCOMPLETE_EVIDENCE)
        with self.assertRaisesRegex(ValueError, "already stopped"):
            prefix.append(event, obs)

    def test_zero_debit_is_denial_not_a_paid_observation(self):
        directory, claim, session = self.begin(7202, 1, low_energy=True)
        prefix = NativePerceptionPrefix()
        self.assertIsNone(prefix.append(*session.step_with_perception()).frame)
        self.assertFalse(prefix.partial)
        result = self.cold_read(directory, claim, 1, prefix)
        self.assertIs(result.return_result.status, ReturnStatus.NO_OPPORTUNITY)

    def test_observer_failure_retains_complete_prefix_only(self):
        directory, claim, session = self.begin(7203, 2)
        prefix = NativePerceptionPrefix()
        first = prefix.append(*session.step_with_perception())
        with patch("i3.runtime.native_engineering_session.project_retained_perception",
                   side_effect=ValueError("test observation fault")):
            native_event, observation = session.step_with_perception()
        self.assertEqual(native_event["terminal"], "CENSORED")
        with self.assertRaisesRegex(ValueError, "missing sealed perception"):
            prefix.append(native_event, observation)
        self.assertEqual(prefix.rows, (first,))
        result = self.cold_read(directory, claim, 2, prefix)
        self.assertEqual(result.native_ticks, 2)
        self.assertIs(result.return_result.status, ReturnStatus.INCOMPLETE_EVIDENCE)

    def test_prepared_motor_never_becomes_a_coverage_result(self):
        directory, claim, session = self.begin(7204, 2)
        prefix = NativePerceptionPrefix()
        first = prefix.append(*session.step_with_perception())
        with self.assertRaisesRegex(ValueError, "terminal sealed"):
            read_site_coverage(directory, claim, planned_horizon=2, unit_id="software/open",
                               manifest_id="9" * 64, rows=prefix.rows, partial=True,
                               expected_digest="0" * 64)
        with patch.object(World, "step", side_effect=RuntimeError("test interruption")):
            with self.assertRaisesRegex(RuntimeError, "test interruption"):
                session.step_with_perception()
        self.assertEqual(prefix.rows, (first,))
        self.assertTrue(prefix.partial)
        with self.assertRaisesRegex(PermissionError, "uncertain prepared motor"):
            self.cold_read(directory, claim, 2, prefix)

    def test_out_of_order_wrong_debit_and_noncanonical_cells_end_prefix(self):
        _, _, session = self.begin(7205, 2)
        event, obs = session.step_with_perception()
        debit = {**event["receipt"]["decision_paid"], "energy": 900.0}
        bad_receipt = {**event["receipt"], "decision_paid": debit}
        cells = obs["retained"].cells
        self.assertIsNotNone(cells)
        bad_cells = replace(obs["retained"], cells=cells + cells[:1])
        for bad_event, bad_obs in (
            ({**event, "sequence": 2}, obs),
            ({**event, "receipt": bad_receipt}, obs),
            (event, {**obs, "retained": bad_cells}),
        ):
            prefix = NativePerceptionPrefix()
            with self.assertRaises(ValueError):
                prefix.append(bad_event, bad_obs)
            self.assertEqual(prefix.rows, ())
            self.assertTrue(prefix.partial)
            with self.assertRaisesRegex(ValueError, "already stopped"):
                prefix.append(event, obs)
