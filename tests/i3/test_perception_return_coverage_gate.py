"""Synthetic cold-reader outputs exercise only the fixed DEV reduction rule."""

from dataclasses import replace
import unittest

from i3.lab.engineering_attempt_readback import LocalAttemptReadback
from i3.lab.perception_return_batch_coverage import BatchCoverage, UnitCoverage
from i3.lab.perception_return_batch_readback import AssignedUnit
from i3.lab.perception_return_coverage_gate import assess_return_coverage
from i3.lab.perception_return_dev_design import manifest, REPEATS
from i3.lab.perception_site_candidate import SiteOpportunity
from i3.lab.perception_site_return import ReturnStatus, SiteReturn
from i3.runtime.birth_reservation import make_reservation


def fixture(labels):
    def row(plan, index):
        repeat, condition = plan["repeat"], plan["condition"]
        unit = repeat + "/" + condition
        claim = make_reservation(birth_index=index, life_seed=500+index,
                                 source_sha256="1"*64, world_sha256="2"*64,
                                 genome_sha256="3"*64)
        native = LocalAttemptReadback("SEALED_LOCAL_MATCH", 5, "4"*64, "DEAD")
        assigned = AssignedUnit(unit, condition, repeat, claim, True, native.disposition, native)
        label = labels.get(unit, "no_return")
        if label == "missing":
            return UnitCoverage(assigned, "COVERAGE_MISSING")
        if label == "partial":
            return UnitCoverage(assigned, "COVERAGE_VERIFIED",
                                SiteReturn(unit, ReturnStatus.INCOMPLETE_EVIDENCE))
        if label == "no_return":
            return UnitCoverage(assigned, "COVERAGE_VERIFIED",
                                SiteReturn(unit, ReturnStatus.NO_PAID_RETURN))
        before, after = label
        opp = SiteOpportunity((0, 0), 2, 2, 1, 1, 2, before)
        return UnitCoverage(assigned, "COVERAGE_VERIFIED",
                            SiteReturn(unit, ReturnStatus.OBSERVED, opp, 3, after))

    rows = tuple(row(p, i) for i, p in enumerate(manifest()["units"]))
    return BatchCoverage("5"*64, "6"*64,
                         tuple(tuple(r for r in rows if r.assigned.repeat == repeat)
                               for repeat in REPEATS))


def pair(block, root):
    return {f"{block}/{root}/p0": (True, False), f"{block}/{root}/p1": (False, True)}


class ReturnCoverageGateTests(unittest.TestCase):
    def test_same_root_both_directions_in_both_blocks(self):
        r = assess_return_coverage(fixture(pair(REPEATS[0], "corridor/b3") |
                                           pair(REPEATS[1], "corridor/b3")))
        self.assertEqual((r.disposition, r.covered_roots), ("DEV_COVERAGE_MET", ("corridor/b3",)))
        self.assertEqual(len(r.cells), 8)
        self.assertEqual(len({u for cell in r.cells for u in cell.units}), 16)

    def test_never_pool_directions_or_different_roots(self):
        for labels in (pair(REPEATS[0], "corridor/b3") | pair(REPEATS[1], "corridor/b5"),
                       {"primary/corridor/b3/p0": (True, False),
                        "technical-repeat/corridor/b3/p0": (False, True)}):
            with self.subTest(labels=labels):
                r = assess_return_coverage(fixture(labels))
                self.assertEqual((r.disposition, r.covered_roots), ("DEV_COVERAGE_NOT_MET", ()))

    def test_missing_and_partial_are_incomplete_even_with_one_covered_root(self):
        labels = pair(REPEATS[0], "corridor/b3") | pair(REPEATS[1], "corridor/b3")
        r = assess_return_coverage(fixture(labels | {"primary/rectangle/b5/p0": "missing",
                                                     "technical-repeat/rectangle/b5/p1": "partial"}))
        self.assertEqual(r.disposition, "INCOMPLETE_DEV_COVERAGE")
        self.assertEqual(r.covered_roots, ("corridor/b3",))
        self.assertIn("COVERAGE_MISSING", [v for c in r.cells for v in c.labels])
        self.assertIn("INCOMPLETE_EVIDENCE", [v for c in r.cells for v in c.labels])

    def test_swapped_blocks_and_unverified_result_are_rejected(self):
        batch = fixture({})
        first, second = batch.execution_blocks
        with self.assertRaisesRegex(ValueError, "roster"):
            assess_return_coverage(replace(batch, execution_blocks=(second, first)))
        modified = (replace(first[0], evidence="COVERAGE_INVALID"),) + first[1:]
        with self.assertRaisesRegex(ValueError, "unverified"):
            assess_return_coverage(replace(batch, execution_blocks=(modified, second)))
