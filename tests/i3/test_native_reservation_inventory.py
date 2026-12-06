"""Read-only inventory of synthetic native slots, not births or custody."""

from hashlib import sha256
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from i3.runtime import birth_reservation as native


def claim(index, seed=12):
    return native.make_reservation(
        birth_index=index, life_seed=seed, source_sha256="1"*64,
        world_sha256="2"*64, genome_sha256="3"*64,
    )


class NativeReservationInventoryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.db = self.root / native.DB_NAME

    def test_missing_is_not_empty_and_does_not_create(self):
        with self.assertRaisesRegex(PermissionError, "no reservation database"):
            native.inspect_local_inventory(self.root)
        self.assertFalse(self.db.exists())

    def test_snapshot_matches_single_receipts_and_preserves_duplicate_seed(self):
        for index in (91, 4):
            native.reserve(self.root, claim(index))
        before = sha256(self.db.read_bytes()).digest()
        expected = tuple(native.inspect(self.root, i) for i in (4, 91))
        self.assertEqual(native.inspect_local_inventory(self.root), expected)
        self.assertEqual([x["life_seed"] for x in expected], [12, 12])
        self.assertTrue(all(x["status"] == "RESERVED_NOT_BORN" for x in expected))
        self.assertEqual(sha256(self.db.read_bytes()).digest(), before)

    def test_one_corrupt_middle_row_fails_whole_inventory(self):
        for index in (1, 2, 3):
            native.reserve(self.root, claim(index))
        with sqlite3.connect(self.db) as conn:
            conn.execute("UPDATE reservations SET payload='{' WHERE birth_index=2")
        self.assertEqual(native.inspect(self.root, 3)["birth_index"], 3)
        with self.assertRaisesRegex(PermissionError, "inventory invalid/corrupt"):
            native.inspect_local_inventory(self.root)

    def test_concurrent_commit_does_not_change_open_read_snapshot(self):
        native.reserve(self.root, claim(4))
        native.reserve(self.root, claim(91))
        validate = native._validated_receipt
        appended = []

        def append_mid_read(index, payload, identity):
            if not appended:
                appended.append(native.reserve(self.root, claim(100)))
            return validate(index, payload, identity)

        with patch.object(native, "_validated_receipt", side_effect=append_mid_read):
            self.assertEqual([r["birth_index"] for r in native.inspect_local_inventory(self.root)],
                             [4, 91])
        self.assertEqual([r["birth_index"] for r in native.inspect_local_inventory(self.root)],
                         [4, 91, 100])
