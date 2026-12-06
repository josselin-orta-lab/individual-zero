"""Test local transactional exclusion with synthetic claims, no native session."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from hashlib import sha256
from pathlib import Path
import os
import sqlite3
import subprocess
import sys
import tempfile
from threading import Barrier
import unittest

from i3.lab.engineering_batch_reservation import (
    batch_bytes, consume_batch_attempt, inspect_batch, inspect_batch_attempts, reserve_batch, _DB,
)
from i3.runtime.birth_reservation import DB_NAME, make_reservation


def claims(*pairs):
    return tuple(make_reservation(birth_index=i, life_seed=s, source_sha256="1"*64,
                                  world_sha256="2"*64, genome_sha256="3"*64)
                 for i, s in pairs)


class DevBatchReservationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.meta = {"allocation_sha256": "4"*64, "inventory_sha256": "5"*64}

    def digest(self, batch):
        return sha256(batch_bytes(batch, **self.meta)).hexdigest()

    def reserve(self, batch):
        return reserve_batch(self.root, batch, **self.meta,
                             expected_batch_sha256=self.digest(batch))

    def test_complete_reopen_no_retry_no_birth_store(self):
        batch = claims(*((i, 197 + i) for i in range(16)))
        key = self.reserve(batch)
        result = inspect_batch(self.root, key)
        self.assertEqual(len(result["claims"]), 16)
        self.assertEqual(result["inventory_sha256"], self.meta["inventory_sha256"])
        self.assertFalse((self.root / DB_NAME).exists())
        with self.assertRaisesRegex(PermissionError, "already consumed"):
            self.reserve(batch)
        self.assertEqual(inspect_batch(self.root, key), result)

    def test_last_member_seed_or_index_collision_rolls_back_whole_batch(self):
        self.reserve(claims((1, 101), (2, 102)))
        for conflicting in ((3, 102), (2, 103)):
            failed = claims((17, 117), conflicting)
            with self.assertRaisesRegex(PermissionError, "already consumed"):
                self.reserve(failed)
            with self.assertRaisesRegex(PermissionError, "no such committed"):
                inspect_batch(self.root, self.digest(failed))
        key = self.reserve(claims((17, 117)))
        self.assertEqual(inspect_batch(self.root, key)["claims"][0]["birth_index"], 17)

    def test_concurrent_competing_batches_have_one_winner(self):
        barrier = Barrier(2)
        candidates = [claims((10, 200), (18, 123)), claims((11, 201), (19, 123))]
        def attempt(batch):
            barrier.wait(timeout=5)
            try:
                return self.reserve(batch)
            except PermissionError as exc:
                self.assertIn("already consumed", str(exc))
                return None

        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(pool.map(attempt, candidates))
        self.assertEqual(sum(r is not None for r in outcomes), 1)
        winner = next(r for r in outcomes if r is not None)
        self.assertEqual(len(inspect_batch(self.root, winner)["claims"]), 2)
        loser = next(batch for batch in candidates if self.digest(batch) != winner)
        with self.assertRaisesRegex(PermissionError, "no such committed"):
            inspect_batch(self.root, self.digest(loser))
        self.reserve(loser[:1])

    def test_invalid_frozen_digest_and_tampered_readback_fail_closed(self):
        batch = claims((81, 11), (82, 12))
        with self.assertRaisesRegex(ValueError, "frozen digest"):
            reserve_batch(self.root, batch, **self.meta, expected_batch_sha256="0"*64)
        self.assertFalse((self.root / _DB).exists())
        key = self.reserve(batch)
        with closing(sqlite3.connect(self.root / _DB)) as conn, conn:
            conn.execute("DELETE FROM members WHERE birth_index=82")
        with self.assertRaisesRegex(PermissionError, "invalid or corrupt"):
            inspect_batch(self.root, key)
        with self.assertRaisesRegex(PermissionError, "already consumed"):
            self.reserve(batch)

    def test_attempt_cannot_create_store_or_use_another_batch_member(self):
        key = self.digest(claims((1, 101)))
        with self.assertRaisesRegex(PermissionError, "no DEV batch registry"):
            consume_batch_attempt(self.root, expected_batch_sha256=key, claim=claims((1, 101))[0])
        self.assertFalse((self.root / _DB).exists())
        self.reserve(claims((1, 101)))
        self.reserve(claims((2, 102)))
        for c in (claims((2, 102))[0], claims((1, 999))[0]):
            with self.assertRaisesRegex(PermissionError, "not a member"):
                consume_batch_attempt(self.root, expected_batch_sha256=key, claim=c)
        self.assertEqual(inspect_batch_attempts(self.root, key), ())

    def test_competing_attempts_burn_one_slot_and_leave_other_slots_intact(self):
        batch = claims((1, 101), (2, 102))
        key = self.reserve(batch)
        barrier = Barrier(2)

        def compete(_):
            barrier.wait(timeout=5)
            try:
                consume_batch_attempt(self.root, expected_batch_sha256=key, claim=batch[0])
            except PermissionError as exc:
                self.assertIn("already consumed", str(exc))
                return False
            return True

        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(sorted(pool.map(compete, range(2))), [False, True])
        self.assertEqual(inspect_batch_attempts(self.root, key), (1,))
        consume_batch_attempt(self.root, expected_batch_sha256=key, claim=batch[1])
        self.assertEqual(inspect_batch_attempts(self.root, key), (1, 2))
        self.assertEqual(len(inspect_batch(self.root, key)["claims"]), 2)
        self.reserve(claims((3, 103)))

    def test_committed_attempt_survives_abrupt_exit_before_native_call(self):
        claim, = claims((1, 101))
        key = self.reserve((claim,))
        script = """
import os
from pathlib import Path
import sys
from i3.lab.engineering_batch_reservation import consume_batch_attempt
from i3.runtime.birth_reservation import make_reservation
claim = make_reservation(birth_index=1, life_seed=101, source_sha256="1"*64,
                         world_sha256="2"*64, genome_sha256="3"*64)
consume_batch_attempt(Path(sys.argv[1]), expected_batch_sha256=sys.argv[2], claim=claim)
os._exit(47)
"""
        result = subprocess.run([sys.executable, "-c", script, str(self.root), key],
                                env={**os.environ, "PYTHONPATH": os.pathsep.join(sys.path)},
                                capture_output=True, timeout=15, check=False)
        self.assertEqual(result.returncode, 47, result.stderr)
        self.assertFalse((self.root / DB_NAME).exists())
        self.assertEqual(inspect_batch_attempts(self.root, key), (1,))
        with self.assertRaisesRegex(PermissionError, "no retry"):
            consume_batch_attempt(self.root, expected_batch_sha256=key, claim=claim)

    def test_inconsistent_attempt_blocks_inspection_and_new_attempts(self):
        c1, c2 = claims((1, 101), (2, 102))
        key = self.reserve((c1, c2))
        other = self.reserve(claims((3, 103)))
        consume_batch_attempt(self.root, expected_batch_sha256=key, claim=c1)
        with closing(sqlite3.connect(self.root / _DB)) as conn, conn:
            conn.execute("UPDATE attempts SET batch_sha256=? WHERE birth_index=1", (other,))
        for corrupted in (key, other):
            with self.assertRaisesRegex(PermissionError, "invalid or corrupt"):
                inspect_batch_attempts(self.root, corrupted)
        with self.assertRaisesRegex(PermissionError, "invalid or corrupt"):
            consume_batch_attempt(self.root, expected_batch_sha256=key, claim=c2)

    def test_loss_of_attempt_table_is_not_treated_as_legacy_registry(self):
        claim, = claims((1, 101))
        key = self.reserve((claim,))
        consume_batch_attempt(self.root, expected_batch_sha256=key, claim=claim)
        with closing(sqlite3.connect(self.root / _DB)) as conn, conn:
            conn.execute("DROP TABLE attempts")
        with self.assertRaisesRegex(PermissionError, "unexpected DEV registry schema"):
            inspect_batch_attempts(self.root, key)
        with self.assertRaisesRegex(PermissionError, "unexpected DEV registry schema"):
            consume_batch_attempt(self.root, expected_batch_sha256=key, claim=claim)
