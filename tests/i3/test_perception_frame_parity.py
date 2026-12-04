"""One-step software fixtures, not a birth, life run or policy."""
import unittest
from dataclasses import asdict
from i3.lab.perception_frame_evidence import prepare, settle
from i3.modules.body import BodyLaws, CognitiveBudget, CognitiveWork, cognitive_cost
from i3.modules.genome import midpoint
from i3.modules.mind import Mind
from i3.modules.world import WaterSource, World, WorldSpec

AFTER_PERCEPTION = {"FUNDED","NO_FUNDED_SCORE","NO_FUNDED_MOTOR"}
SEED = 1  # unit fixture only, no reserved allocation, manifest, or run_life

def run(case, witness):
    mind = Mind(midpoint(), SEED)
    assert type(mind) is Mind
    laws = BodyLaws()
    energy = 70.
    if case == "denied_with_stale_visibility":
        energy = .01
        mind.visible, mind.map = ((0,0),), {(0,0):(True,())} # sentinel, not a learned history
    if case == "perception_only":
        slots = sum(len(v) for v in mind.values) + 12
        energy = cognitive_cost(laws, CognitiveWork(cycles=3,memory_items=slots))[0] + .00001
    w = World(WorldSpec("dev-perception-parity",3,3,(1,1),(energy,60.,60.,90.,80.),laws=laws))
    allowance = CognitiveBudget(w.body,w.laws)
    snapshot = w.capture()
    before = (mind.pos,w.t)
    action,param,work,info = mind.decide(snapshot,allowance)
    funding = info["funding"]
    assert allowance.work==work
    assert funding in AFTER_PERCEPTION or funding=="NO_PROCESSING_BUDGET"
    frame = None
    if witness:
        observed = funding in AFTER_PERCEPTION
        frame = prepare(epoch=1,tick_before=before[1],origin=before[0],processed=observed,
                        encoded={p:mind.map[p][0] for p in mind.visible} if observed else None)
    if case=="denied_with_stale_visibility":
        assert funding=="NO_PROCESSING_BUDGET" and mind.map[(0,0)][0] is True and frame is None
    elif case=="perception_only":
        assert funding=="NO_FUNDED_SCORE" and action is None
    else:
        assert funding=="FUNDED" and action is not None
    outcome=w.step(action,param,work)
    sealed = None if frame is None else settle(frame,committed_tick=outcome["t"],
                       decision_accounting=outcome["cognitive_accounting"])
    comparable = (action,param,info,work,w.pos,outcome,w.capture(),mind.map,mind.hist,
                  mind.visible,mind.rng.getstate(),mind._budget_rng.getstate())
    return comparable,dict(case=case,funding=funding,action=action,param=param,tick=w.t,
                     work=asdict(work),receipt=outcome["cognitive_accounting"],
                     witness=(None if sealed is None else asdict(sealed)))


class PerceptionFrameParityTests(unittest.TestCase):
    def assert_parity(self, case):
        control, _ = run(case, False)
        actual, summary = run(case, True)
        self.assertEqual(control, actual)
        return summary

    def test_denial_does_not_export_stale_wet_visibility(self):
        s = self.assert_parity("denied_with_stale_visibility")
        self.assertIsNone(s["witness"])
        self.assertEqual(s["receipt"]["energy"]["paid"], 0)

    def test_processed_perception_can_commit_with_null_motor(self):
        s = self.assert_parity("perception_only")
        self.assertIsNone(s["action"])
        self.assertEqual(s["witness"]["committed_tick"], 1)
        self.assertGreater(s["receipt"]["energy"]["paid"], 0)

    def test_first_person_frame_keeps_pre_move_origin(self):
        s = self.assert_parity("normal")
        self.assertEqual(s["action"], "se_deplacer")
        self.assertEqual(s["witness"]["pending"]["origin"], (0, 0))

    def test_wet_capture_is_not_a_wet_belief_when_perception_misses(self):
        w = World(WorldSpec("dev-wet-neighbor", 3, 3, (1, 1),
                            (70., 60., 60., 90., 80.),
                            water={(2, 1): WaterSource(gain=10.)}))
        capture = w.capture()
        self.assertTrue(capture["neighbors"][1][0])
        for miss, expected in ((0., True), (1., False)):
            # Operator-level endpoints to falsify raw capture use; not policy tuning.
            mind = Mind(midpoint(), SEED)
            mind.perceive(capture, miss)
            frame = prepare(epoch=1, tick_before=0, origin=mind.pos, processed=True,
                            encoded={p: mind.map[p][0] for p in mind.visible})
            self.assertIs(dict(frame.cells)[(1, 0)], expected)
            self.assertEqual(w.t, 0)
