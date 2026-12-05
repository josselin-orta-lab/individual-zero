import unittest
from unittest.mock import patch

from i3.lab.perception_step_buffer import PerceptionStepBuffer
from i3.modules.body import BodyLaws, CognitiveBudget, CognitiveWork, cognitive_cost
from i3.modules.genome import midpoint
from i3.modules.mind import Mind
from i3.modules.world import WaterSource, World, WorldSpec


class BufferTests(unittest.TestCase):
    def run_ticks(self, observer=None, fail_at=None):
        mind=Mind(midpoint(),1)
        laws=BodyLaws()
        slots=sum(len(values) for values in mind.values)+12
        e=cognitive_cost(laws,CognitiveWork(cycles=3,memory_items=slots))[0]+.00001
        world=World(WorldSpec("dev-buffer-fixture",3,3,(1,1),(e,60.,60.,90.,80.),
                              water={(1,1):WaterSource(10.,1,1)},
                              changes=((1,"water_stock",(1,1),0),),laws=laws))
        result=[]
        for i in range(2):
            a,p,work,info=mind.decide(world.capture(),CognitiveBudget(world.body,laws))
            if observer is not None:
                if i==fail_at:
                    with patch("i3.lab.perception_step_buffer.read_after_decision",
                               side_effect=RuntimeError("test-only reader failure")):
                        observer.observe_decision(mind,info,tick_before=world.t)
                else:
                    observer.observe_decision(mind,info,tick_before=world.t)
            out=world.step(a,p,work)
            if observer is not None:
                observer.observe_commit(tick=out["t"],decision_accounting=out["cognitive_accounting"])
            result.append((a,p,work,info,out,world.capture(),mind.map.copy(),
                           mind.rng.getstate(),mind._budget_rng.getstate()))
        return result

    def test_paid_then_denied_one_row_per_commit(self):
        b=PerceptionStepBuffer(max_ticks=2)
        self.assertEqual(self.run_ticks(),self.run_ticks(b))
        rows,failed,reason,pending=b.snapshot()
        self.assertEqual([x[0] for x in rows],[1,2])
        self.assertEqual(rows[0][1].pending.epoch,1)
        self.assertIsNone(rows[1][1])
        self.assertEqual((failed,reason,pending),(None,None,None))

    def test_reader_failure_does_not_change_physics_or_discard_prefix(self):
        b=PerceptionStepBuffer(max_ticks=2)
        self.assertEqual(self.run_ticks(),self.run_ticks(b,fail_at=1))
        rows,failed,reason,pending=b.snapshot()
        self.assertEqual(len(rows),1)
        self.assertEqual((failed,reason,pending),(2,"DECISION_OBSERVATION_FAILED",None))
        b.observe_commit(tick=2,decision_accounting={})
        self.assertEqual(b.snapshot(), (rows,failed,reason,pending))

    def test_unmatched_and_duplicate_commits_cannot_publish(self):
        b=PerceptionStepBuffer(max_ticks=2)
        b.observe_commit(tick=1,decision_accounting={})
        self.assertEqual(b.snapshot(),((),1,"COMMIT_OBSERVATION_FAILED",None))
        b=PerceptionStepBuffer(max_ticks=2)
        self.run_ticks(b)
        rows=b.snapshot()[0]
        b.observe_commit(tick=2,decision_accounting={})
        self.assertEqual(b.snapshot(),(rows,3,"COMMIT_OBSERVATION_FAILED",None))

    def test_interruption_retains_only_settled_prefix(self):
        b=PerceptionStepBuffer(max_ticks=2)
        m=Mind(midpoint(),1)
        b.observe_decision(m,{"funding":"NO_PROCESSING_BUDGET"},tick_before=0)
        self.assertEqual(b.snapshot()[3],1)
        b.mark_interrupted()
        self.assertEqual(b.snapshot(),((),1,"NATIVE_ATTEMPT_INTERRUPTED",None))

    def test_denial_with_nonzero_accounting_is_not_a_valid_row(self):
        b=PerceptionStepBuffer(max_ticks=2)
        b.observe_decision(Mind(midpoint(),1),{"funding":"NO_PROCESSING_BUDGET"},tick_before=0)
        b.observe_commit(tick=1,decision_accounting={
            "energy":{"requested":0.1,"paid":0.1,"unpaid":0},
            "vigilance":{"requested":0,"paid":0,"unpaid":0}})
        self.assertEqual(b.snapshot(),((),1,"COMMIT_OBSERVATION_FAILED",None))

    def test_limit_has_no_effect_on_native_second_step(self):
        b=PerceptionStepBuffer(max_ticks=1)
        self.assertEqual(self.run_ticks(),self.run_ticks(b))
        rows,failed,reason,pending=b.snapshot()
        self.assertEqual([x[0] for x in rows],[1])
        self.assertEqual((failed,reason,pending),(2,"DECISION_OBSERVATION_FAILED",None))

    def test_failure_after_settlement_never_reinterprets_paid_tick(self):
        b=PerceptionStepBuffer(max_ticks=2)
        self.run_ticks(b)
        rows=b.snapshot()[0]
        self.assertEqual(len(rows),2)
        b.mark_interrupted()
        self.assertEqual(b.snapshot(),(rows,3,"NATIVE_ATTEMPT_INTERRUPTED",None))
        self.assertIsNotNone(rows[0][1])
