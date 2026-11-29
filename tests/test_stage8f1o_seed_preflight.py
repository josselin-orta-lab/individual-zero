"""F1O seed audit falsifiers. These tests never import or launch an engine."""
import json
import subprocess
import sys
import unittest
from unittest.mock import patch

from tools import stage8f1o_seed_preflight as audit


class TestF1OSeedPreflight(unittest.TestCase):
    def test_entrypoint_is_read_only_and_reports_partial_coverage(self):
        result = subprocess.run(
            [sys.executable, "-m", "tools.stage8f1o_seed_preflight"],
            cwd=audit.prereg.ROOT, check=True, capture_output=True, text=True,
        )
        report = json.loads(result.stdout)
        self.assertEqual(report["unique_seeds_checked"], 282)
        self.assertEqual(report["allocations"]["F1O_RESERVED"], 48)
        self.assertEqual(report["allocations"]["F1N_DEV_B"], 8)
        self.assertEqual(report["native_world_steps"], 0)
        self.assertFalse(report["full_history_verified"])
        self.assertFalse(report["scientific_dispatch_authorized"])

    def test_computed_historical_seed_colliding_with_reservation_fails(self):
        generators = audit.reviewed_generators()
        generators["F1K_DEV_R"] += (audit.prereg.SEEDS[-1],)
        with patch.object(audit, "reviewed_generators", return_value=generators):
            with self.assertRaisesRegex(ValueError, "F1K_DEV_R and F1O_RESERVED"):
                audit.audit()

    def test_changed_source_pin_fails(self):
        suffix, _, cohorts = audit.GENERATORS[0]
        with patch.object(audit, "GENERATORS", ((suffix, "0" * 40, cohorts),)):
            with self.assertRaisesRegex(ValueError, "Git blob changed"):
                audit.reviewed_generators()

    def test_generated_and_frozen_origins_must_match_in_order(self):
        generators = audit.reviewed_generators()
        generators["F1I"] = tuple(reversed(generators["F1I"]))
        with patch.object(audit, "reviewed_generators", return_value=generators):
            with self.assertRaisesRegex(ValueError, "F1I generated seeds"):
                audit.audit()

    def test_invalid_identity_and_internal_duplicate_are_not_deduplicated(self):
        with self.assertRaisesRegex(ValueError, "invalid or duplicate"):
            audit.origin_seeds([{"id": "O01", "seed": True}], 1)
        with self.assertRaisesRegex(ValueError, "invalid or duplicate"):
            audit.origin_seeds([{"id": "O01", "seed": 9}] * 2, 2)
        with self.assertRaisesRegex(ValueError, "seed 9 reused"):
            audit.allocation_counts({"DEV": (9, 9)})


if __name__ == "__main__":
    unittest.main()
