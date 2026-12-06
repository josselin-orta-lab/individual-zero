import json
import unittest

from i3.modules.body import CognitiveWork
from i3.modules.world import World
from i3.lab.perception_return_dev_design import (BLOCKS, GEOMETRIES, HORIZON, manifest, manifest_bytes,
                               spec, verify)


class ReturnDesignTest(unittest.TestCase):
    def test_budget_and_hashes(self):
        plan = manifest()
        self.assertEqual(len(plan["conditions"]), 8)
        self.assertEqual(len(plan["units"]), 16)
        self.assertEqual(plan["max_motor_ticks"], 384)
        self.assertEqual(len({u["allocation_origin"] for u in plan["units"]}), 16)
        self.assertEqual(len({u["life_seed_hex"] for u in plan["units"]}), 16)
        self.assertEqual(len({u["world_sha256"] for u in plan["conditions"]}), 8)
        self.assertEqual(verify(manifest_bytes()),
                         "bae309a8e6856ab266a6f3683a13192b80da828be06dd66cdc3214f489093094")

    def test_noncanonical_or_altered_bytes_fail(self):
        original = manifest_bytes()
        for bad in (original + b"\n", original.replace(b'"horizon":24', b'"horizon":25'),
                    json.dumps(manifest()).encode()):
            with self.assertRaises(ValueError):
                verify(bad)

    def test_world_calendar_all_cells_without_mind(self):
        seen = 0
        for block in BLOCKS:
            worlds = [[World(spec(geom, block, phase)) for phase in (0, 1)]
                      for geom in GEOMETRIES]
            for t in range(HORIZON + 1):
                schedules = []
                for (_, w, h), pair in zip(GEOMETRIES, worlds, strict=True):
                    self.assertEqual(pair[0].laws, pair[1].laws)
                    self.assertEqual(pair[0].body, pair[1].body)
                    self.assertEqual(set(pair[0].capture()), {"body", "inventory", "here", "neighbors"})
                    phase_stocks = []
                    for phase, world in enumerate(pair):
                        self.assertEqual(world.t, t)
                        self.assertFalse(world.dead)
                        got = [world._cell((i % w, i // w))[0] for i in range(w * h)]
                        expected = [bool(((t // block + i) % 2) ^ phase) for i in range(15)]
                        self.assertEqual(got, expected)
                        seen += len(got)
                        phase_stocks.append(got)
                        if t < HORIZON:
                            world.step(None, None, CognitiveWork())
                    self.assertEqual(phase_stocks[0], [not b for b in phase_stocks[1]])
                    schedules.append(phase_stocks)
                self.assertEqual(schedules[0], schedules[1])
        self.assertEqual(seen, 3000)
