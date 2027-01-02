"""Static reproduction of descriptive historical support context counts."""
import json
from pathlib import Path
import unittest
from tools import i3_frozen_context_coverage as C

ROOT=Path(__file__).resolve().parents[2]
DOC=ROOT/"docs/research/studies"
SOURCE=DOC/"i3-dev-frozen-four-settlement-support-20270102/SUPPORT_READBACK.json"
REPORT=DOC/"i3-dev-frozen-context-coverage-20270102/CONTEXT_COVERAGE.json"

class ContextCoverageTests(unittest.TestCase):
    def test_exact_frozen_projection_reproduces(self):
        r=C.review(SOURCE.read_bytes())
        self.assertEqual(r,json.loads(REPORT.read_bytes()))
        self.assertEqual(r["context_count"],40)
        self.assertEqual((r["contexts_no_personal_support"],r["contexts_no_external_support"],
                          r["contexts_external_but_no_personal_support"]),(10,2,8))
        self.assertTrue(all(c["assigned_pairs"]==4 for c in r["contexts"]))
        self.assertEqual((r["all"]["personal_support4"],r["all"]["personal_support4_pairs"]),(111,50))
        self.assertEqual((r["all"]["external_support4"],r["all"]["external_support4_pairs"]),(230,82))

    def test_root_and_alternative_margins_preserve_distinct_denominators(self):
        r=C.review(SOURCE.read_bytes())
        for axis in ("root_margins","alternative_margins"):
            for k in C.FIELDS:
                self.assertEqual(sum(m[k] for m in r[axis]),r["all"][k])
        a,b=r["alternative_margins"]
        self.assertGreater(b["personal_support4"],a["personal_support4"])
        self.assertLess(b["personal_support4_pairs"],a["personal_support4_pairs"])
        self.assertFalse(r["new_filter"])
        self.assertFalse(r["future_coverage_established"])
        self.assertFalse(r["causal_effect_established"])

    def test_invalid_source_pin(self):
        with self.assertRaises(ValueError):
            C.review(SOURCE.read_bytes()+b" ")
