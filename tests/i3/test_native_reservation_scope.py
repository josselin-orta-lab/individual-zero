"""Synthetic SQLite receipts only: no World, Mind or life."""

from hashlib import sha256
import json
import os
from pathlib import Path
import sqlite3
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from i3.runtime import birth_reservation as native
from tools.i3_native_reservation_scope import canonical, collect_scope, compare_scope, main


def claim(index, seed):
    return native.make_reservation(birth_index=index, life_seed=seed,
                                   source_sha256="1"*64, world_sha256="2"*64,
                                   genome_sha256="3"*64)


class NativeReservationScopeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.a, self.b = self.root / "a", self.root / "b"
        self.a.mkdir()
        self.b.mkdir()

    def test_receipt_identity_and_store_provenance_preserved(self):
        ra = native.reserve(self.a, claim(4, 12))
        rb = native.reserve(self.b, claim(4, 13))
        rc = native.reserve(self.b, claim(8, 12))
        before = [(p / native.DB_NAME).read_bytes() for p in (self.a, self.b)]
        with patch.object(native, "reserve", side_effect=AssertionError("write")):
            r = collect_scope([("B", self.b), ("A", self.a)])
            self.assertEqual(r, collect_scope([("A", self.a), ("B", self.b)]))
        self.assertEqual([x["store_id"] for x in r["stores"]], ["A", "B"])
        self.assertEqual([x["receipts"] for x in r["stores"]], [[ra], [rb, rc]])
        self.assertEqual(r["birth_indices"], [4, 8])
        self.assertEqual(r["life_seeds"], [12, 13])
        self.assertEqual(r["inventory_coverage"], "NOT_ESTABLISHED")
        self.assertFalse(r["atomic_cross_store_snapshot"])
        self.assertEqual(r["scope_sha256"], sha256(canonical({k: v for k, v in r.items()
                                                            if k != "scope_sha256"})).hexdigest())
        self.assertEqual(before, [(p / native.DB_NAME).read_bytes() for p in (self.a, self.b)])
        self.assertNotIn(str(self.root), canonical(r).decode())

    def test_same_receipt_in_two_files_does_not_disappear(self):
        for path in (self.a, self.b):
            native.reserve(path, claim(4, 12))
        r = collect_scope([("A", self.a), ("B", self.b)])
        self.assertEqual(r["stores"][0]["receipts"], r["stores"][1]["receipts"])
        self.assertEqual(sum(s["receipt_count"] for s in r["stores"]), 2)
        self.assertEqual(r["birth_indices"], [4])

    def test_missing_and_corrupt_are_not_empty_scope(self):
        native.reserve(self.a, claim(4, 12))
        with self.assertRaisesRegex(PermissionError, "store B"):
            collect_scope([("A", self.a), ("B", self.b)])
        self.assertFalse((self.b / native.DB_NAME).exists())
        native.reserve(self.b, claim(5, 13))
        with sqlite3.connect(self.b / native.DB_NAME) as db:
            db.execute("UPDATE reservations SET payload='{' WHERE birth_index=5")
        with self.assertRaisesRegex(PermissionError, "store B"):
            collect_scope([("A", self.a), ("B", self.b)])

    def test_reject_duplicate_ids_and_local_file_alias(self):
        native.reserve(self.a, claim(4, 12))
        for scope in ([], [("A", self.a), ("A", self.b)], [("", self.a)]):
            with self.assertRaises(ValueError):
                collect_scope(scope)
        with self.assertRaisesRegex(PermissionError, "same local database"):
            collect_scope([("A", self.a), ("B", self.a)])
        os.link(self.a / native.DB_NAME, self.b / native.DB_NAME)
        with self.assertRaisesRegex(PermissionError, "same local database"):
            collect_scope([("A", self.a), ("B", self.b)])

    def test_cli_writes_report_only(self):
        native.reserve(self.a, claim(4, 12))
        out = StringIO()
        with redirect_stdout(out):
            main(["--store", f"A={self.a}"])
        self.assertEqual(json.loads(out.getvalue()), collect_scope([("A", self.a)]))

    def test_exact_v2_comparison_retains_collision_source(self):
        from i3.lab.perception_return_dev_allocation import allocation_bytes
        payload = allocation_bytes()
        first, second = json.loads(payload)["units"][:2]
        native.reserve(self.a, claim(first["claim"]["birth_index"], 12))
        native.reserve(self.b, claim(4, second["claim"]["life_seed"]))
        result = compare_scope([("A", self.a), ("B", self.b)], payload)
        self.assertEqual(result["allocation_disjunction"], "NOT_ESTABLISHED")
        self.assertEqual([(r["unit"], r["field"], r["store_id"])
                          for r in result["conflict_receipts"]],
                         [(first["unit"], "birth_index", "A"),
                          (second["unit"], "life_seed", "B")])
        with self.assertRaisesRegex(ValueError, "exact v2"):
            compare_scope([("A", self.a), ("B", self.b)], payload + b"\n")
