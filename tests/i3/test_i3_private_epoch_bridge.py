"""Actual reference perception/options methods with synthetic personal inputs."""
import copy,unittest
from unittest.mock import patch
from i3.modules.body import CognitiveBudget,CognitiveWork,BodyLaws,capacities,cognitive_cost
from i3.modules.genome import midpoint
from i3.modules.mind import Mind
from tools.i3_optional_acquisition_dev.private_epoch import AgeReading,REFRESH_MEMORY,AGE_APPRAISAL,AGE_READ
from tools.i3_optional_acquisition_dev.private_epoch_bridge import ReferencePerceptionBridge,native_shaped_base_work
from tools.i3_optional_acquisition_dev.optional_gate import work_add
from tools.i3_optional_acquisition_dev.verify_private_epoch import verify

def m():return Mind(midpoint(),2)
def cap(*,here=False,west=False,integrity=90.,v=90.):return {'body':(80.,65.,45.,integrity,v),'here':(here,()),'neighbors':((False,()),(False,()),(False,()),(west,())),'inventory':()}
def b(c):return CognitiveBudget(c['body'],BodyLaws())
def snapshot(mind):return (copy.deepcopy(mind.map),copy.deepcopy(mind.hist),mind.visible,copy.deepcopy(mind.tokens),copy.deepcopy(mind.external),mind.rng.getstate(),mind._budget_rng.getstate(),copy.deepcopy(mind._presence),copy.deepcopy(mind._unknown))
class Bridge(unittest.TestCase):
    def test_base_bill_exact_native_entry_before_perception(self):
        mind=m();c=cap(here=True);budget=b(c);expected=native_shaped_base_work(mind,c)
        with patch.object(mind,'perceive',side_effect=RuntimeError('stop before perception')):
            with self.assertRaisesRegex(RuntimeError,'stop before perception'):mind.decide(c,budget)
        self.assertEqual(budget.work,expected)
    def test_actual_noisy_personal_bit_and_actual_route_then_optional_age(self):
        # Seed2's first resource miss draw < .18; own origin wet first, then
        # adjacent origin source true in synthetic capture but retained dry.
        a=m();control=m();bridge=ReferencePerceptionBridge(a);paid=[]
        for pos,c in [((0,0),cap(here=True)),((1,0),cap(west=True,integrity=10.)),((2,0),cap()),((2,0),cap())]:
            # Explicit synthetic personal pose, not a motor or life trajectory.
            a.pos=control.pos=pos;budget=b(c);base=native_shaped_base_work(a,c);out=bridge.prepare(c,budget);self.assertEqual(out['status'],'BASE_PERCEPTION_OPTIONS_PAID');self.assertEqual(budget.work,work_add(base,REFRESH_MEMORY));_,h,miss=capacities(c['body'],control.n_base,control.h_max);inv=control.perceive(c,miss);control.options(inv,c['body'],h);self.assertEqual(snapshot(a),snapshot(control));paid.append((budget,out))
            if pos==(1,0):self.assertIs(a.map[(0,0)][0],False);self.assertIs(c['neighbors'][3][0],True);self.assertAlmostEqual(a.hist[(0,0)][1],.74)
        budget,out=paid[-1];self.assertTrue(out['target_offered']);self.assertAlmostEqual(out['target_prior'],.74);self.assertEqual(out['route_steps'],2);self.assertEqual(out['route_status'],'POTENTIALLY_REACHABLE_AND_MINIMUM_AFFORDABLE');before=budget.work;result=bridge.offer(budget,'visible');self.assertEqual(result['value'],AgeReading(2,False));self.assertEqual(budget.work,work_add(work_add(before,AGE_APPRAISAL),AGE_READ));self.assertEqual(snapshot(a),snapshot(control));cold=verify(bridge.close_audit()['memory']);self.assertEqual(cold['observed_paid_epoch_ages'],[2]);self.assertEqual(cold['paid_refreshes'],4)
    def test_unfunded_actual_methods_are_not_entered(self):
        mind=m();bridge=ReferencePerceptionBridge(mind);c=cap(v=.01);budget=b(c)
        with patch.object(mind,'perceive',side_effect=AssertionError('unfunded perception')),patch.object(mind,'options',side_effect=AssertionError('unfunded options')):
            self.assertEqual(bridge.prepare(c,budget)['status'],'NO_PROCESSING_BUDGET')
        self.assertEqual(budget.work,CognitiveWork());self.assertEqual(mind.map,{});self.assertEqual(mind.hist,{});self.assertEqual(verify(bridge.close_audit()['memory'])['paid_refreshes'],0)
    def test_missing_target_no_new_bfs_or_optional_read(self):
        mind=m();bridge=ReferencePerceptionBridge(mind);c=cap();first=b(c);bridge.prepare(c,first);mind.pos=(2,0);w=b(c);out=bridge.prepare(c,w);self.assertFalse(out['target_offered']);self.assertIsNone(out['target_prior']);before=w.work
        result=bridge.offer(w,'visible');self.assertEqual(result['status'],'AGE_OUT_OF_SCOPE');self.assertIsNone(result['value']);self.assertEqual(before,w.work)
    def test_faulted_options_stop_bridge_and_no_age_offer(self):
        mind=m();bridge=ReferencePerceptionBridge(mind);c=cap(here=True);w=b(c)
        with patch.object(mind,'options',side_effect=RuntimeError('synthetic stop')):
            self.assertRaises(RuntimeError,bridge.prepare,c,w)
        self.assertRaises(ValueError,bridge.offer,w,'visible');self.assertRaises(ValueError,bridge.prepare,c,b(c));self.assertEqual(bridge.close_audit()['status'],'STOP_BRIDGE_FAULT')
    def test_exact_paired_bridge_visible_masked_equal_pay_and_native_state(self):
        rows=[]
        for mode in ('visible','masked'):
            mind=m();bridge=ReferencePerceptionBridge(mind)
            for pos,c in [((0,0),cap(here=True)),((1,0),cap(west=True,integrity=10.)),((2,0),cap())]:mind.pos=pos;budget=b(c);out=bridge.prepare(c,budget)
            self.assertTrue(out['target_offered']);result=bridge.offer(budget,mode);self.assertEqual(result['value'],AgeReading(1,False) if mode=='visible' else None);a=bridge.close_audit();self.assertEqual(verify(a['memory'])['observed_paid_epoch_ages'],[1]);rows.append((snapshot(mind),budget.work,a['memory']['events'][-1]['raw_paid_age']))
        self.assertEqual(rows[0],rows[1])
    def test_extra_storage_can_change_admissible_processing_boundary(self):
        mind=m();c=cap(here=True);base=native_shaped_base_work(mind,c);cost=cognitive_cost(BodyLaws(),base)[0];c['body']=(cost+.0002,*c['body'][1:]);pristine=b(c);base_budget=b(c)
        self.assertTrue(base_budget.try_spend(base));self.assertFalse(pristine.try_spend(work_add(base,REFRESH_MEMORY)))
        bridge=ReferencePerceptionBridge(mind)
        with patch.object(mind,'perceive',side_effect=AssertionError('private combined charge failed')),patch('tools.i3_optional_acquisition_dev.private_epoch_bridge.capacities',side_effect=AssertionError('unfunded capacities')):self.assertEqual(bridge.prepare(c,pristine)['status'],'NO_PROCESSING_BUDGET')
        self.assertEqual(pristine.work,CognitiveWork());self.assertEqual(mind.map,{})
if __name__=='__main__':unittest.main()
