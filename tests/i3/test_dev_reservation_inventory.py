"""Real temporary SQLite stores, synthetic claims only; no birth or World."""

from contextlib import closing, redirect_stdout
from hashlib import sha256
from io import StringIO
import json
import os
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from i3.lab import engineering_batch_reservation as batch
from i3.runtime import birth_reservation as native
from tools.i3_dev_reservation_inventory import (
    canonical, collect_inventory, compare_inventory, inspect_batches, main,
)


def claim(index, seed):
    return native.make_reservation(birth_index=index, life_seed=seed,
                                   source_sha256="1"*64, world_sha256="2"*64,
                                   genome_sha256="3"*64)


class DevReservationInventoryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.a, self.b = self.root / "a", self.root / "b"
        self.a.mkdir()
        self.b.mkdir()

    def reserve(self, path, *claims):
        meta = {"allocation_sha256": "4"*64, "inventory_sha256": "5"*64}
        digest = sha256(batch.batch_bytes(claims, **meta)).hexdigest()
        return batch.reserve_batch(path, claims, expected_batch_sha256=digest, **meta)

    def test_union_retains_reserved_unattempted_and_burned_before_birth(self):
        c1, c2, c3 = claim(1, 21), claim(2, 22), claim(3, 23)
        b1 = self.reserve(self.b, c1, c2)
        b2 = self.reserve(self.b, c3)
        batch.consume_batch_attempt(self.b, expected_batch_sha256=b1, claim=c1)
        native.reserve(self.a, c2)
        paths = (self.a / native.DB_NAME, self.b / batch._DB)
        before = [p.read_bytes() for p in paths]
        args = {"native_stores": [("A", self.a)], "batch_stores": [("B", self.b)]}
        with patch.object(batch, "reserve_batch", side_effect=AssertionError), \
             patch.object(batch, "consume_batch_attempt", side_effect=AssertionError), \
             patch.object(native, "reserve", side_effect=AssertionError):
            r = collect_inventory(**args)
            self.assertEqual(r, collect_inventory(**args))
        self.assertEqual(r["birth_indices"], [1, 2, 3])
        self.assertEqual(r["life_seeds"], [21, 22, 23])
        self.assertEqual(len(r["occupations"]), 4)
        occurrences = {(o["kind"], o["birth_index"]): (o["batch_sha256"], o["attempt_recorded"])
                       for o in r["occupations"]}
        self.assertEqual(occurrences, {("NATIVE", 2): (None, None),
                         ("DEV_BATCH", 1): (b1, True), ("DEV_BATCH", 2): (b1, False),
                         ("DEV_BATCH", 3): (b2, False)})
        self.assertEqual(before, [p.read_bytes() for p in paths])
        self.assertFalse((self.b / native.DB_NAME).exists())
        self.assertEqual(r["inventory_coverage"], "NOT_ESTABLISHED")
        self.assertFalse(r["atomic_cross_store_snapshot"])
        self.assertEqual(r["inventory_sha256"], sha256(canonical({
            k: v for k, v in r.items() if k != "inventory_sha256"})).hexdigest())

    def test_legacy_batch_without_attempt_table_is_not_empty(self):
        self.reserve(self.b, claim(4, 24))
        r = collect_inventory(batch_stores=[("B", self.b)])
        self.assertIsNone(r["native_scope"])
        self.assertFalse(r["batch_stores"][0]["snapshot"]["attempt_table_present"])
        self.assertEqual(r["life_seeds"], [24])
        self.assertFalse(r["occupations"][0]["attempt_recorded"])

    def test_missing_and_alias_fail_without_creating_database(self):
        with self.assertRaises(PermissionError):
            collect_inventory(batch_stores=[("B", self.b)])
        self.assertFalse((self.b / batch._DB).exists())
        self.reserve(self.a, claim(1, 21))
        os.link(self.a / batch._DB, self.b / batch._DB)
        with self.assertRaisesRegex(PermissionError, "listed twice"):
            collect_inventory(batch_stores=[("A", self.a), ("B", self.b)])
        with self.assertRaises(ValueError):
            collect_inventory(native_stores=[("A", self.a)], batch_stores=[("A", self.b)])

    def test_corrupt_member_invalidates_whole_scope(self):
        self.reserve(self.b, claim(1, 21))
        self.reserve(self.b, claim(2, 22))
        with closing(sqlite3.connect(self.b / batch._DB)) as conn, conn:
            conn.execute("UPDATE members SET life_seed=99 WHERE birth_index=2")
        with self.assertRaises(PermissionError):
            collect_inventory(batch_stores=[("B", self.b)])

    def test_orphan_attempt_rejected_even_without_matching_batch(self):
        c = claim(1, 21)
        key = self.reserve(self.b, c)
        batch.consume_batch_attempt(self.b, expected_batch_sha256=key, claim=c)
        with closing(sqlite3.connect(self.b / batch._DB)) as conn, conn:
            conn.execute("INSERT INTO attempts VALUES (?,?,?)", (999, "0"*64, "2"*64))
        with self.assertRaisesRegex(PermissionError, "orphan"):
            inspect_batches(self.b)

    def test_exact_v2_conflicts_include_all_batch_members(self):
        from i3.lab.perception_return_dev_allocation import allocation_bytes
        payload = allocation_bytes()
        first, second = json.loads(payload)["units"][:2]
        c = claim(first["claim"]["birth_index"], 21)
        key = self.reserve(self.b, c, claim(2, second["claim"]["life_seed"]))
        batch.consume_batch_attempt(self.b, expected_batch_sha256=key, claim=c)
        r = compare_inventory(payload, batch_stores=[("B", self.b)])
        self.assertEqual([(x["unit"], x["field"], x["occupation"]["attempt_recorded"])
                          for x in r["conflict_occupations"]],
                         [(first["unit"], "birth_index", True),
                          (second["unit"], "life_seed", False)])
        self.assertEqual(r["allocation_disjunction"], "NOT_ESTABLISHED")
        with self.assertRaisesRegex(ValueError, "exact v2"):
            compare_inventory(payload + b"\n", batch_stores=[("B", self.b)])

    def test_cli_batch_only_report_no_admission(self):
        self.reserve(self.b, claim(1, 21))
        out = StringIO()
        with redirect_stdout(out):
            main(["--batch", f"B={self.b}"])
        self.assertEqual(json.loads(out.getvalue()), collect_inventory(batch_stores=[("B", self.b)]))
        self.assertNotIn(str(self.root), out.getvalue())
