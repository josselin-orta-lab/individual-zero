"""Accounting and synthetic World settlement tests; no born agent or choice claim."""
import unittest

from i3.modules.body import BodyLaws, CognitiveBudget, CognitiveWork, debit_cognition
from i3.modules.cognitive_optional import OptionalStatus, offer_fixed_measurement
from i3.modules.cognitive_quote import can_afford_additional_work
from i3.modules.world import World, WorldSpec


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


class OptionalWorldSettlementTests(unittest.TestCase):
    """Call the accounting boundary directly, not a born individual's policy."""

    measurement = CognitiveWork(simulated_steps=2, memory_items=4)

    @staticmethod
    def world():
        return World(WorldSpec(
            "optional-settlement-fixture", 3, 3, (1, 1),
            (70.0, 60.0, 60.0, 90.0, 80.0),
        ))

    def test_equal_funded_work_commits_identically_for_different_values(self):
        receipts = []
        values = []
        for fixed_result in (False, True):
            world = self.world()
            allowance = CognitiveBudget(world.body, world.laws)
            calls = []
            def measure():
                calls.append(allowance.work)
                return fixed_result
            result = offer_fixed_measurement(
                allowance, self.measurement, request=lambda *_: True, measure=measure,
            )
            self.assertIs(result.status, OptionalStatus.MEASURED)
            self.assertEqual(calls, [CognitiveWork(cycles=1, simulated_steps=2, memory_items=4)])
            values.append(result.value)
            # Same null motor only to isolate the software cost boundary.
            receipts.append(world.step(None, None, allowance.work))
        self.assertEqual(values, [False, True])
        self.assertEqual(receipts[0], receipts[1])
        energy = receipts[0]["cognitive_accounting"]["energy"]
        self.assertGreater(energy["paid"], 0.02)
        self.assertEqual(energy["unpaid"], 0.0)

    def test_rejected_motor_does_not_commit_reserved_work(self):
        world = self.world()
        allowance = CognitiveBudget(world.body, world.laws)
        result = offer_fixed_measurement(
            allowance, self.measurement, request=lambda *_: True, measure=lambda: False,
        )
        self.assertIs(result.status, OptionalStatus.MEASURED)
        before = (world.t, world.pos, world.capture())
        with self.assertRaisesRegex(ValueError, "no water here"):
            world.step("boire", None, allowance.work)
        self.assertEqual((world.t, world.pos, world.capture()), before)
        self.assertGreater(allowance.work.simulated_steps, 0)
