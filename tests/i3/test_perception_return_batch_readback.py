"""One fixed allocation, two execution blocks, and no experimental births."""

from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest

from i3.lab.engineering_batch_reservation import batch_bytes, reserve_batch, consume_batch_attempt
from i3.lab.perception_return_batch_readback import read_return_batch
from i3.lab.perception_return_dev_allocation import allocation_bytes
from i3.runtime.birth_reservation import make_reservation, reserve


class ReturnBatchReadbackTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.batch = self.root / "batch"
        self.batch.mkdir()
        data = json.loads(allocation_bytes())
        real_source = data["source_sha256"]
        real_identities = {row["identity_sha256"] for row in data["units"]}
        # Keep the frozen roster and numeric checks, never commit the actual
        # source-bound candidate identity in a synthetic temporary registry.
        data["source_sha256"] = sha256(b"i3-return-batch-readback-test-fixture/v1").hexdigest()
        self.assertNotEqual(data["source_sha256"], real_source)
        self.rows = data["units"]
        keys = ("birth_index", "life_seed", "source_sha256", "world_sha256", "genome_sha256")
        self.claims = tuple(make_reservation(**{
            **{k: row["claim"][k] for k in keys}, "source_sha256": data["source_sha256"],
        }) for row in self.rows)
        self.assertTrue(real_identities.isdisjoint(c.identity_sha256 for c in self.claims))
        for row, claim in zip(self.rows, self.claims, strict=True):
            row.update(claim=claim.payload(), identity_sha256=claim.identity_sha256)
        from i3.runtime.provenance import canonical
        self.raw = (canonical(data) + "\n").encode("ascii")
        self.sha = sha256(self.raw).hexdigest()
        self.batch_sha = self.reserve(self.claims)

    def reserve(self, claims, allocation_sha=None):
        metadata = dict(allocation_sha256=allocation_sha or self.sha, inventory_sha256="0"*64)
        digest = sha256(batch_bytes(claims, **metadata)).hexdigest()
        reserve_batch(self.batch, claims, expected_batch_sha256=digest, **metadata)
        return digest

    def read(self, directories=None, **changes):
        args = dict(allocation=self.raw, expected_allocation_sha256=self.sha,
                    expected_batch_sha256=self.batch_sha, unit_directories=directories or {},
                    expected_terminal_heads={})
        return read_return_batch(self.batch, **(args | changes))

    def test_exact_denominators_even_when_all_evidence_is_missing(self):
        result = self.read()
        self.assertEqual(tuple(map(len, result.execution_blocks)), (8, 8))
        for repeat, block in zip(("primary", "technical-repeat"), result.execution_blocks):
            self.assertEqual({r.repeat for r in block}, {repeat})
            self.assertEqual(len({r.condition for r in block}), 8)
            self.assertTrue(all(not r.attempted and r.native is None
                                and r.disposition == "UNIT_EVIDENCE_MISSING" for r in block))

    def test_missing_consumed_and_invalid_receipt_are_not_empty_observations(self):
        for i in (0, 1, 2):
            consume_batch_attempt(self.batch, expected_batch_sha256=self.batch_sha,
                                  claim=self.claims[i])
        missing, foreign, reserved, empty = [self.root / str(i) for i in range(4)]
        for path in (foreign, reserved, empty):
            path.mkdir()
        reserve(foreign, self.claims[0])
        reserve(reserved, self.claims[2])
        result = self.read({row["unit"]: path for row, path in
                            zip(self.rows, (missing, foreign, reserved, empty))})
        units = {r.unit: r for block in result.execution_blocks for r in block}
        for i, status in enumerate(("UNIT_EVIDENCE_MISSING", "UNIT_EVIDENCE_INVALID",
                                    "NATIVE_RESERVED_NO_LEDGER", "NO_ATTEMPT_OBSERVED")):
            row = units[self.rows[i]["unit"]]
            self.assertEqual((row.disposition, row.attempted), (status, i < 3))
        self.assertEqual(len(units), 16)

    def test_wrong_digest_partial_batch_and_foreign_paths_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "exact frozen allocation"):
            self.read(allocation=self.raw + b"\n")
        with self.assertRaisesRegex(ValueError, "outside"):
            self.read({"unknown": self.root})
        with self.assertRaisesRegex(ValueError, "isolated"):
            self.read({r["unit"]: self.root for r in self.rows[:2]})
        batch = self.root / "other"
        batch.mkdir()
        self.batch = batch
        with self.assertRaisesRegex(PermissionError, "full ordered allocation"):
            self.read(expected_batch_sha256=self.reserve(self.claims[:2]))

    def test_dangling_path_and_mismatched_detached_head_do_not_count_as_evidence(self):
        unit, other = (r["unit"] for r in self.rows[:2])
        link, empty = self.root / "link", self.root / "empty"
        link.symlink_to(self.root / "absent")
        empty.mkdir()
        report = self.read({unit: link, other: empty},
                           expected_terminal_heads={other: "0"*64})
        observed = {r.unit: r.disposition for block in report.execution_blocks for r in block}
        self.assertEqual(observed[unit], "UNIT_EVIDENCE_INVALID")
        self.assertEqual(observed[other], "UNIT_EVIDENCE_INVALID")

    def test_allocation_receipt_is_not_regenerated_from_reader_source(self):
        # The reader is allowed to be newer than the frozen producer source.
        from unittest.mock import patch
        with patch("i3.lab.perception_return_dev_allocation.allocation_bytes",
                   side_effect=AssertionError("do not regenerate frozen identities")):
            self.assertEqual(sum(map(len, self.read().execution_blocks)), 16)
