import unittest
from dataclasses import FrozenInstanceError

from i3.lab.perception_frame_evidence import prepare, settle


class PerceptionFrameEvidenceTests(unittest.TestCase):
    def stage(self, **kw):
        args = dict(epoch=4, tick_before=8, origin=(2, 3), processed=True,
                    encoded={(2, 4): True, (2, 3): False})
        return prepare(**(args | kw))

    def paid(self):
        return {k: {"requested": v, "paid": v, "unpaid": 0.}
                for k, v in (("energy", .08), ("vigilance", .2))}

    def test_detaches_and_canonicalizes_including_retained_dry(self):
        data = {(2, 4): True, (2, 3): False}
        frame = self.stage(encoded=data)
        data[(2, 3)] = True
        self.assertEqual(frame.cells, (((2, 3), False), ((2, 4), True)))
        self.assertNotIn((3, 3), dict(frame.cells))
        with self.assertRaises(FrozenInstanceError):
            frame.origin = (2, 4)

    def test_skipped_cannot_reuse_previous_visibility(self):
        self.assertIsNone(self.stage(processed=False, encoded=None))
        with self.assertRaisesRegex(ValueError, "prior visibility"):
            self.stage(processed=False)
        with self.assertRaisesRegex(ValueError, "explicit"):
            self.stage(processed=1)

    def test_only_first_person_cells_and_boolean_bits(self):
        for cells in ({(2, 4): True}, {(2, 3): False, (3, 4): True},
                      {(2, 3): 0}, {(2, 3): False, (2, 5): True}):
            with self.subTest(cells=cells), self.assertRaises(ValueError):
                self.stage(encoded=cells)

    def test_exact_native_receipt_rejects_unpaid_or_zero(self):
        for money in ({"requested": .08, "paid": .08, "unpaid": .01},
                      {"requested": .08, "paid": .01, "unpaid": 0.},
                      {"requested": 0., "paid": 0., "unpaid": 0.},
                      {"requested": float("nan"), "paid": float("nan"), "unpaid": 0.},
                      {"requested": True, "paid": True, "unpaid": 0.}):
            with self.subTest(money=money), self.assertRaises(ValueError):
                settle(self.stage(), committed_tick=9, decision_accounting=self.paid() | {"energy": money})

    def test_distinct_frames_epoch_and_commit_no_rejected_step(self):
        for tick in (8, 10, True):
            with self.subTest(tick=tick), self.assertRaises(ValueError):
                settle(self.stage(), committed_tick=tick, decision_accounting=self.paid())
        receipt = self.paid()
        out = settle(self.stage(), committed_tick=9, decision_accounting=receipt)
        receipt["energy"]["paid"] = 1
        self.assertEqual((out.pending.epoch, out.pending.origin, out.committed_tick, out.decision_paid),
                         (4, (2, 3), 9, (.08, .2)))

    def test_native_world_receipt_supplies_only_a_committed_tick(self):
        from i3.modules.body import CognitiveWork
        from i3.modules.world import World, WorldSpec

        world = World(WorldSpec("dev-frame-evidence", 3, 3, (1, 1),
                                (70., 60., 60., 90., 80.)))
        frame = self.stage(epoch=1, tick_before=0, origin=(0, 0), encoded={(0, 0): False})
        work = CognitiveWork(cycles=1)
        with self.assertRaisesRegex(ValueError, "no water here"):
            world.step("boire", None, work)
        self.assertEqual(world.t, 0)
        receipt = world.step("se_deplacer", "E", work)
        out = settle(frame, committed_tick=receipt["t"],
                     decision_accounting=receipt["cognitive_accounting"])
        self.assertEqual(world.pos, (2, 1))
        self.assertEqual(out.pending.origin, (0, 0))
        self.assertEqual(out.committed_tick, 1)
        self.assertEqual(out.decision_paid, (.02, .05))
