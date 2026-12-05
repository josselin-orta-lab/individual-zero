import unittest

from i3.lab.native_mind_perception_frame import read_after_decision
from i3.lab.perception_frame_evidence import settle
from i3.modules.body import BodyLaws, CognitiveBudget, CognitiveWork, cognitive_cost
from i3.modules.genome import midpoint
from i3.modules.mind import Mind
from i3.modules.world import WaterSource, World, WorldSpec


class NativeFrameTests(unittest.TestCase):
    def one_step(self, energy, read):
        mind=Mind(midpoint(),1)
        world=World(WorldSpec("dev-one-step",3,3,(1,1),(energy,60.,60.,90.,80.),
                              water={(1,1):WaterSource(10.,1,1)},laws=BodyLaws()))
        b=CognitiveBudget(world.body,world.laws)
        a,p,work,info=mind.decide(world.capture(),b)
        frame=read_after_decision(mind,info,tick_before=world.t,epoch=1) if read else None
        outcome=world.step(a,p,work)
        settled=None if frame is None else settle(frame,committed_tick=outcome["t"],
                                                   decision_accounting=outcome["cognitive_accounting"])
        parity=(a,p,work,info,outcome,world.capture(),mind.map,mind.hist,
                mind.visible,mind.rng.getstate(),mind._budget_rng.getstate())
        return parity,settled

    def test_native_four_funding_paths_have_parity(self):
        for energy,status in ((.04,"NO_PROCESSING_BUDGET"),(.08,"NO_FUNDED_SCORE"),
                              (.09,"NO_FUNDED_MOTOR"),(60.,"FUNDED")):
            with self.subTest(status=status):
                off,_=self.one_step(energy,False)
                on,frame=self.one_step(energy,True)
                self.assertEqual(off,on)
                self.assertEqual(on[3]["funding"],status)
                if status=="NO_PROCESSING_BUDGET":
                    self.assertIsNone(frame)
                else:
                    self.assertTrue(dict(frame.pending.cells)[frame.pending.origin])
                    self.assertTrue(all(v>0 for v in frame.decision_paid))
                if status=="NO_FUNDED_MOTOR":
                    self.assertIsNone(on[0])

    def test_denial_after_paid_perception_does_not_repeat_the_old_frame(self):
        mind=Mind(midpoint(),1)
        laws=BodyLaws()
        slots=sum(len(values) for values in mind.values)+12
        energy=cognitive_cost(laws,CognitiveWork(cycles=3,memory_items=slots))[0]+.00001
        world=World(WorldSpec("dev-two-clock",3,3,(1,1),(energy,60.,60.,90.,80.),
                              water={(1,1):WaterSource(10.,1,1)},
                              changes=((1,"water_stock",(1,1),0),),laws=laws))
        for tick,status in enumerate(("NO_FUNDED_SCORE","NO_PROCESSING_BUDGET")):
            cap=world.capture()
            self.assertIs(cap["here"][0], tick==0)
            a,p,work,info=mind.decide(cap,CognitiveBudget(world.body,world.laws))
            self.assertEqual(info["funding"],status)
            frame=read_after_decision(mind,info,epoch=tick+1,tick_before=tick)
            out=world.step(a,p,work)
            self.assertTrue(mind.map[mind.pos][0])
            if tick==0:
                self.assertIsNotNone(settle(frame,committed_tick=out["t"],
                                           decision_accounting=out["cognitive_accounting"]))
            else:
                self.assertIsNone(frame)

    def test_unsupported_policy_and_unknown_reason_are_not_no_perception(self):
        class ForeignMind(Mind):
            pass
        for mind, info in ((ForeignMind(midpoint(),1),{"funding":"FUNDED"}),
                           (Mind(midpoint(),1), {"funding":"NEW_STATUS"}),
                           (Mind(midpoint(),1), {})):
            with self.assertRaises(ValueError):
                read_after_decision(mind,info,tick_before=0,epoch=1)
