import unittest
from dataclasses import replace

from i3.lab.perception_frame_envelope import CommittedTick, evidence_digest
from i3.lab.perception_frame_evidence import prepare, settle
from i3.lab.perception_site_return import ReturnStatus, classify_site_return


def frame(tick, epoch, x, water, *, neighbour=None):
    cells = {(x, 0): water}
    if neighbour is not None:
        cells[(x - 1, 0)] = neighbour
    pending = prepare(epoch=epoch, tick_before=tick - 1, origin=(x, 0),
                      processed=True, encoded=cells)
    cost = {"requested": 0.5, "paid": 0.5, "unpaid": 0}
    return CommittedTick(tick, f"{tick:064x}",
                         settle(pending, committed_tick=tick,
                                decision_accounting={"energy": cost, "vigilance": cost}))


def sealed_inputs(rows, *, partial=False, expected_count=None):
    # This fixture constructs both sides; no claim of native receipt provenance.
    count = len(rows) if expected_count is None else expected_count
    inputs = dict(unit_id="DEV-test/1", manifest_id="1" * 64, native_head="2" * 64,
                  expected_steps=tuple(f"{t:064x}" for t in range(1, count + 1)),
                  rows=rows, partial=partial)
    return dict(inputs, expected_digest=evidence_digest(**inputs))


class SiteReturnTests(unittest.TestCase):
    def prefix(self, water=True):
        return (frame(1, 1, 0, water), frame(2, 2, 1, False), frame(3, 3, 2, False))

    def test_both_transitions_without_later_overwrite(self):
        for before in (False, True):
            with self.subTest(before=before):
                rows = self.prefix(before) + (
                    frame(4, 4, 0, not before), frame(5, 5, 0, before))
                result = classify_site_return(**sealed_inputs(rows))
                self.assertEqual(result.status, ReturnStatus.OBSERVED)
                self.assertEqual(result.unit_id, "DEV-test/1")
                self.assertEqual(result.return_tick, 4)
                self.assertEqual(result.opportunity.index_tick, 3)
                self.assertIs(result.opportunity.last_water, before)
                self.assertIs(result.water, not before)

    def test_neighbor_and_no_frame_are_not_paid_return(self):
        rows = self.prefix() + (frame(4, 4, 1, True, neighbour=False),
                                CommittedTick(5, f"{5:064x}", None))
        result = classify_site_return(**sealed_inputs(rows))
        self.assertEqual(result.status, ReturnStatus.NO_PAID_RETURN)
        self.assertIsNone(result.return_tick)
        self.assertIsNone(result.water)

    def test_no_opportunity_remains_in_denominator(self):
        result = classify_site_return(**sealed_inputs(self.prefix()[:2]))
        self.assertEqual(result.status, ReturnStatus.NO_OPPORTUNITY)
        self.assertIsNone(result.water)

    def test_partial_does_not_report_even_a_visible_return(self):
        rows = self.prefix() + (frame(4, 4, 0, False),)
        result = classify_site_return(**sealed_inputs(rows, partial=True, expected_count=5))
        self.assertEqual(result.status, ReturnStatus.INCOMPLETE_EVIDENCE)
        self.assertIsNone(result.water)

    def test_digest_rejects_relabelled_bit_and_other_unit(self):
        rows = self.prefix() + (frame(4, 4, 0, False),)
        inputs = sealed_inputs(rows)
        for override in ({"rows": rows[:-1] + (frame(4, 4, 0, True),)},
                         {"unit_id": "DEV-test/2"},
                         {"rows": rows[:-1] + (replace(rows[-1], native_step_sha256="3" * 64),)}):
            with self.subTest(override=override), self.assertRaises(ValueError):
                classify_site_return(**(inputs | override))
