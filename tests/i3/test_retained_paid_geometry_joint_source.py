"""Reproduce the exact historical geometry partition, without running any Life."""
import hashlib
import json
from pathlib import Path
import unittest

from tools import i3_retained_paid_frozen_geometry_reconciliation as G

ROOT = Path(__file__).resolve().parents[2] / "docs/research/studies"
INPUT = ROOT / "i3-dev-retained-paid-geometry-source-readback-20270102/GEOMETRY_INPUT.json"
OUTPUT = ROOT / "i3-dev-retained-paid-frozen-geometry-reconciliation-20270101/GEOMETRY_PARTITION.json"


class JointPaidGeometryTest(unittest.TestCase):
    def test_exact_input_and_byte_identical_output(self):
        raw = INPUT.read_bytes()
        self.assertEqual(len(raw), 359959)
        self.assertEqual(hashlib.sha256(raw).hexdigest(), G.PIN)
        result = G.read(INPUT)
        encoded = (json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n").encode()
        self.assertEqual(encoded, OUTPUT.read_bytes())
        self.assertEqual(hashlib.sha256(encoded).hexdigest(),
                         "385189b7b0d7e58c76f0a0ce0169fe3e0087c25323d154ddb698469d61305d5a")

    def test_joint_partition_derived_from_rows(self):
        data = json.loads(INPUT.read_bytes())
        scopes = [(data["rows"], data["all"]),
                  ([r for r in data["rows"] if r["is_primary"]], data["primary"])]
        for cell in data["cells"]:
            rows = [r for r in data["rows"] if (r["block"], r["profile"]) ==
                    (cell["block"], cell["profile"])]
            scopes.extend([(rows, cell["all"]),
                           ([r for r in rows if r["is_primary"]], cell["primary"])])
        for rows, ref in scopes:
            with self.subTest(forecasts=len(rows)):
                result = G.summarize(rows, ref)
                self.assertEqual(result["nominal_only_paid"], ref["nominal_only_paid"])
                self.assertEqual(result["arrival_tick_only_paid"], ref["arrival_only_paid"])
                # Change both exclusive joint counts equally; the two margins remain fixed.
                for field in ("nominal_only_paid", "arrival_only_paid"):
                    invalid = dict(ref)
                    invalid[field] += 1
                    with self.assertRaisesRegex(ValueError, "only paid count"):
                        G.summarize(rows, invalid)
                invalid = dict(ref)
                invalid["nominal_only_paid"] += 1
                invalid["arrival_only_paid"] += 1
                with self.assertRaisesRegex(ValueError, "nominal-only paid count"):
                    G.summarize(rows, invalid)


if __name__ == "__main__":
    unittest.main()
