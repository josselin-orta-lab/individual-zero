"""Test local transactional exclusion with synthetic claims, no native session."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from hashlib import sha256
from pathlib import Path
import sqlite3
import tempfile
from threading import Barrier
import unittest

from i3.lab.engineering_batch_reservation import (
    batch_bytes, inspect_batch, reserve_batch, _DB,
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
