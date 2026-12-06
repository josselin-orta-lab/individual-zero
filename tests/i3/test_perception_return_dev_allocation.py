"""Read-only proof of candidate allocation, never instantiate a life."""

from hashlib import sha256
import unittest
from unittest.mock import patch

from i3.lab.perception_return_dev_allocation import (
    DESIGN_SHA256, allocation, allocation_bytes, compare_known_allocations,
)
from i3.lab.perception_return_dev_design import manifest, manifest_bytes
from i3.runtime.birth_reservation import make_reservation


class DevReturnAllocationTests(unittest.TestCase):
    def test_native_signed_candidates_preserve_v1_design_and_inputs(self):
        with patch("i3.runtime.native_engineering_session.World", side_effect=AssertionError), \
             patch("i3.runtime.native_engineering_session.Mind", side_effect=AssertionError), \
             patch("i3.runtime.native_engineering_session.reserve", side_effect=AssertionError):
            a = allocation()
        self.assertEqual(sha256(manifest_bytes()).hexdigest(), DESIGN_SHA256)
        v1 = manifest()
        self.assertEqual(a["horizon"], 24)
        self.assertEqual(a["coverage_rule"], v1["coverage_rule"])
        self.assertEqual(a["status"], "UNRESERVED_CANDIDATES_ONLY")
        rows = a["units"]
        self.assertEqual(len(rows), 16)
        self.assertEqual([(r["condition"], r["repeat"]) for r in rows],
                         [(r["condition"], r["repeat"]) for r in v1["units"]])
        old = {int(r["life_seed_hex"], 16) for r in v1["units"]}
        worlds = {r["id"]: r["world_sha256"] for r in v1["conditions"]}
        for row in rows:
            c = row["claim"]
            keys = ("birth_index", "life_seed", "genome_sha256", "world_sha256", "source_sha256")
            rebuilt = make_reservation(**{k: c[k] for k in keys})
            self.assertEqual(row["identity_sha256"], rebuilt.identity_sha256)
            self.assertNotIn(c["life_seed"], old)
            self.assertEqual(c["source_sha256"], a["source_sha256"])
            self.assertEqual(c["world_sha256"], worlds[row["condition"]])
            self.assertEqual(c["genome_sha256"], v1["genome_sha256"])
            self.assertTrue(all(0 <= c[k] < 2**63 for k in keys[:2]))
        for field in ("birth_index", "life_seed"):
            self.assertEqual(len({r["claim"][field] for r in rows}), 16)

    def test_detects_inventory_conflicts_without_reselection_or_coverage_claim(self):
        rows = allocation()["units"]
        payload = allocation_bytes()
        first, second = rows[0], rows[1]
        comparison = compare_known_allocations(
            payload,
            occupied_indices=frozenset({first["claim"]["birth_index"]}),
            occupied_life_seeds=frozenset({second["claim"]["life_seed"], 2**127}),
        )
        self.assertEqual(comparison["conflicts"],
                         ((first["unit"], "birth_index"), (second["unit"], "life_seed")))
        self.assertEqual(comparison["inventory_coverage"], "NOT_ESTABLISHED")
        self.assertEqual(comparison["allocation_sha256"], sha256(payload).hexdigest())
        self.assertEqual(allocation_bytes(), payload)
        empty = compare_known_allocations(payload, occupied_indices=frozenset(),
                                          occupied_life_seeds=frozenset())
        self.assertFalse(empty["conflicts"])
        self.assertEqual(empty["inventory_coverage"], "NOT_ESTABLISHED")

    def test_rejects_noncanonical_source_bytes_and_candidate_collisions(self):
        payload = allocation_bytes()
        with self.assertRaisesRegex(ValueError, "exact v2"):
            compare_known_allocations(payload + b"\n", occupied_indices=frozenset(),
                                      occupied_life_seeds=frozenset())
        with patch("i3.lab.perception_return_dev_allocation._candidate", return_value=7):
            with self.assertRaisesRegex(ValueError, "duplicate native birth_index"):
                allocation()
