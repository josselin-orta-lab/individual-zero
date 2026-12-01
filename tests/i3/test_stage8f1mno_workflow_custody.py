"""Retired F1M/N/O workflow source custody. No experiments execute."""
from __future__ import annotations

import hashlib
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]

# Original Git blobs at c9cdcb4137e13e0a38d16e2fbdc6c710cb2362e5.
SNAPSHOTS = {
    'i3-stage8f1m-dev-causal-pilot.yml': 'a7e9fff6da8b501064b4e51cf876925bafcb4cfd',
    'i3-stage8f1m-heldout-science-manual-once.yml': '5830756a33be8a74640a1db8455064aae8dc02ad',
    'i3-stage8f1m-ph1-readonly-archive-audit.yml': 'd519455513f062a2b40e2dfd319eaaea2c20951c',
    'i3-stage8f1m-prereg-no-exposure.yml': '2f44278c65e4dd9b0be9e76e2aac36286d8aa71a',
    'i3-stage8f1m-transport-dev-contract.yml': '043a6b402a925b31d1f8890e6e346e2ace90f51c',
    'i3-stage8f1m-transport-software-only.yml': '2bea1621627f1faf61046000e28035b116f5cba0',
    'i3-stage8f1n-dev-native-two-repetitions.yml': '6e83c73b555b324812c2dfd3574e63b6f053d4c9',
    'i3-stage8f1n-heldout-science-manual-once.yml': '17b630a20debb1a38a47e2f2e2fada48dca35522',
    'i3-stage8f1n-one-shot-software-gate.yml': '15843b2bf28e0d7413841b1b145c1765cede0a68',
    'i3-stage8f1n-ph1-archive-only.yml': 'e9c40c68fd2514e0bc9f300971159bb4e7820816',
    'i3-stage8f1n-prereg-static-no-exposure.yml': '4b2fa9c120261adbdab68f54c73297859e848ef1',
    'i3-stage8f1o-dev-native-cold.yml': 'eda8bbde7eee81d208b487bce6e46f749be6b949',
    'i3-stage8f1o-heldout-science-manual-once.yml': 'f654ee0c42c703d7287eea6cd1ff2901cff9829b',
    'i3-stage8f1o-prereg-static-no-exposure.yml': '5a96c078cce970cd0abcb5e6a74577f6264fe91f',
}


TRANSPORT_TESTS = {
    'test_stage8f1m_one_shot_transport.py': '247a0f08e98e68e32bfbc7ec05e0c931cb729349',
    'test_stage8f1n_one_shot_transport.py': '0cb0dab406e1b1a52c718eb96e0abbd477b5ad8d',
    'test_stage8f1o_one_shot.py': 'f48cbc1ec980b1aabe4a3f7cfae54d975b779656',
}


class Stage8F1MNOWorkflowCustodyTest(unittest.TestCase):
    def assert_retired(self, live_name, archive_name, snapshots):
        for name, blob_sha in snapshots.items():
            with self.subTest(historical_path=f"{live_name}/{name}"):
                live = ROOT / live_name / name
                archived = ROOT / "archive/i3" / archive_name / name
                self.assertFalse(live.exists() or live.is_symlink())
                self.assertTrue(archived.is_file() and not archived.is_symlink())
                raw = archived.read_bytes()
                blob = b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw
                self.assertEqual(hashlib.sha1(blob).hexdigest(), blob_sha)

    def test_exact_workflows_are_archived_without_a_live_copy(self):
        self.assert_retired(".github/workflows", "workflows", SNAPSHOTS)

    def test_exact_path_bound_transport_tests_are_archived(self):
        self.assert_retired("tests", "tests", TRANSPORT_TESTS)
