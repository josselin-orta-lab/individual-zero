"""Local accounting tests, no World, born agent, or choice claim."""
import unittest

from i3.modules.body import BodyLaws, CognitiveBudget, CognitiveWork, debit_cognition
from i3.modules.cognitive_optional import OptionalStatus, offer_fixed_measurement
from i3.modules.cognitive_quote import can_afford_additional_work


class OptionalMeasurementTests(unittest.TestCase):
    work = CognitiveWork(simulated_steps=2, memory_items=4, replays=1)
    eval_work = CognitiveWork(cycles=1)

    @staticmethod
    def budget(e=10., v=10., laws=None):
        return CognitiveBudget((e, 60., 60., 95., v), laws or BodyLaws())

    def forbidden(self, *_):
        self.fail("unfunded or unauthorized function invoked")

    def test_unfunded_evaluation_reads_nothing(self):
        for e, v in ((.01, 50.), (50., .01)):
            b = self.budget(e, v)
            out = offer_fixed_measurement(b, self.work, request=self.forbidden, measure=self.forbidden)
            self.assertIs(out.status, OptionalStatus.EVALUATION_UNFUNDED)
            self.assertEqual(b.work, CognitiveWork())

    def test_unaffordable_is_not_a_refusal(self):
        for e, v in ((.021, 50.), (50., .051)):
            b = self.budget(e, v)
            out = offer_fixed_measurement(b, self.work, request=self.forbidden, measure=self.forbidden)
            self.assertIs(out.status, OptionalStatus.MEASUREMENT_UNAFFORDABLE)
            self.assertEqual(b.work, self.eval_work)

    def test_refusal_precedes_any_measurement_despite_budget(self):
        b = self.budget()
        def decline(remaining, price):
            self.assertEqual(b.work, self.eval_work)
            self.assertEqual(remaining, b.remaining)
            self.assertTrue(can_afford_additional_work(b, self.work))
            self.assertGreater(price[0], 0)
            return False
        out = offer_fixed_measurement(b, self.work, request=decline, measure=self.forbidden)
        self.assertIs(out.status, OptionalStatus.DECLINED_WHILE_AFFORDABLE)
        self.assertIsNone(out.value)
        self.assertEqual(b.work, self.eval_work)

    def test_acceptance_reserves_work_before_reading_exactly_once(self):
        b, trace = self.budget(), []
        total = CognitiveWork(cycles=1, simulated_steps=2, memory_items=4, replays=1)
        def accept(*_):
            trace.append(("request", b.work))
            return True
        def read():
            trace.append(("read", b.work))
            return 0
        out = offer_fixed_measurement(b, self.work, request=accept, measure=read)
        self.assertIs(out.status, OptionalStatus.MEASURED)
        self.assertEqual(out.value, 0)
        self.assertEqual(trace, [("request", self.eval_work), ("read", total)])
        remaining, _ = debit_cognition(b.body, b.laws, total)
        self.assertEqual(b.remaining, remaining)

    def test_failed_computation_is_not_refunded_or_repeated(self):
        b, trace = self.budget(), []
        def broken():
            trace.append(b.work)
            raise RuntimeError("no result")
        with self.assertRaisesRegex(RuntimeError, "no result"):
            offer_fixed_measurement(b, self.work, request=lambda *_: True, measure=broken)
        self.assertEqual(trace, [CognitiveWork(cycles=1, simulated_steps=2, memory_items=4, replays=1)])
        self.assertEqual(b.work, trace[0])

    def test_free_price_rejected_before_callbacks(self):
        for b, w in ((self.budget(), CognitiveWork()),
                     (self.budget(laws=BodyLaws(energy_per_cycle=0.)), self.work)):
            with self.assertRaisesRegex(ValueError, "positive"):
                offer_fixed_measurement(b, w, request=self.forbidden, measure=self.forbidden)
            self.assertEqual(b.work, CognitiveWork())

    def test_appraisal_cannot_invalidate_its_own_quote_and_read(self):
        b = self.budget()
        def alter(*_):
            b.spend(CognitiveWork(cycles=1))
            return True
        with self.assertRaisesRegex(ValueError, "may not change"):
            offer_fixed_measurement(b, self.work, request=alter, measure=self.forbidden)
        self.assertEqual(b.work, CognitiveWork(cycles=2))

    def test_truthy_non_boolean_cannot_authorize_work(self):
        b = self.budget()
        with self.assertRaises(TypeError):
            offer_fixed_measurement(b, self.work, request=lambda *_: 1, measure=self.forbidden)
        self.assertEqual(b.work, self.eval_work)
