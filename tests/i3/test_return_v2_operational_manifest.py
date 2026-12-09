"""Frozen contract tests: no candidate reservation or native life."""
from contextlib import ExitStack
from hashlib import sha256
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

from tools import i3_return_v2_operational_manifest as gate


class FrozenOperationalManifestTests(unittest.TestCase):
    def test_current_source_is_verified_or_denied_without_native_execution(self):
        targets = ('i3.runtime.native_engineering_session.World',
                   'i3.runtime.native_engineering_session.Mind',
                   'i3.runtime.native_engineering_session.NativeEngineeringSession.begin',
                   'i3.runtime.native_engineering_session.NativeEngineeringSession.reconstruct',
                   'i3.runtime.birth_reservation.reserve',
                   'i3.lab.engineering_batch_reservation.reserve_batch',
                   'i3.lab.engineering_batch_reservation.consume_batch_attempt')
        # Later I3 development may change the engine. Its CI must then prove
        # rejection of this old contract, not forbid development of the engine.
        from i3.runtime.provenance import source_snapshot
        m = gate.read_manifest(gate.MANIFEST.read_bytes())
        transport = m['source']['native_transport']
        exact = (source_snapshot()['sha256'] == m['source']['engine_sha256']
                 and sha256((gate.ROOT / transport['path']).read_bytes()).hexdigest()
                 == transport['sha256'])
        with ExitStack() as stack:
            for name in targets:
                stack.enter_context(patch(name, side_effect=AssertionError('no execution')))
            if not exact:
                with self.assertRaises(ValueError):
                    gate.verify()
                return
            result = gate.verify()
        self.assertEqual(result['assigned_units'], 16)
        self.assertEqual(result['new_worlds'], 0)
        self.assertEqual(result['launch_authority'], 'NONE')
        self.assertEqual(result['input_evidence'], 'NOT_CHECKED')
        self.assertEqual(result['remote_reservation_and_destinations'], 'NOT_CHECKED')

    def test_method_identities_and_protections_cannot_change(self):
        m = gate.read_manifest(gate.MANIFEST.read_bytes())
        for key in ('allocation', 'question', 'remote_reservation', 'custody', 'admission_scope'):
            altered = dict(m)
            altered[key] = {}
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, 'frozen operational'):
                gate.read_manifest(gate.canonical(altered) + b'\n')

    def test_noncanonical_or_appended_manifest_is_rejected(self):
        raw = gate.MANIFEST.read_bytes()
        with self.assertRaises(ValueError):
            gate.read_manifest(raw + b'\n')
        with self.assertRaises(ValueError):
            gate.read_manifest(raw.decode())

    def test_frozen_local_commitment_does_not_authorize_creation(self):
        m = gate.read_manifest(gate.MANIFEST.read_bytes())
        self.assertFalse(m['freeze_effect']['writes_reservation_database'])
        self.assertFalse(m['freeze_effect']['creates_consumption_ref'])
        self.assertEqual(m['remote_reservation']['required_protection']['bypass_actors'], [])
        self.assertEqual(m['allocation']['block_sizes'], [8, 8])
        self.assertFalse(m['question']['precision_gain_tested'])

    def test_numeric_collision_fails_even_with_matching_hash(self):
        raw = b'[7,12]'
        with self.assertRaisesRegex(ValueError, 'conflicts'):
            gate.check_seed_inventory(raw, digest=sha256(raw).hexdigest(), count=2,
                                      candidate_seeds=[12])

    def test_corrupt_duplicate_boolean_or_nonfinite_inventory_fails(self):
        for raw in (b'[7,7]', b'[true]', b'[NaN]', b'[-1]', b'[12,7]'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                gate.check_seed_inventory(raw, digest=sha256(raw).hexdigest(),
                                          count=2 if b',' in raw else 1, candidate_seeds=[])

    def test_unique_sorted_inventory_only_proves_scoped_noncollision(self):
        raw = b'[7,12]'
        self.assertEqual(gate.check_seed_inventory(
            raw, digest=sha256(raw).hexdigest(), count=2, candidate_seeds=[13]), 2)
        with self.assertRaisesRegex(ValueError, 'bytes differ'):
            gate.check_seed_inventory(raw, digest='0'*64, count=2, candidate_seeds=[])

    def test_wrong_bundle_cannot_be_substituted(self):
        m = gate.read_manifest(gate.MANIFEST.read_bytes())
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'not-evidence.zip'
            p.write_bytes(b'not a historical inventory')
            with self.assertRaisesRegex(ValueError, 'input bundle bytes'):
                gate.check_bundle(p, m, b'')
