"""Synthetic supplied-observation and fixed cost checks, no native life."""
import copy,unittest
from dataclasses import asdict
from unittest.mock import Mock
from i3.modules.body import BodyLaws,CognitiveBudget,CognitiveWork,cognitive_cost
from i3.modules.cognitive_optional import OptionalStatus
from i3.modules.personal_marginal_memory import PersonalMarginalMemory,MARGINAL_SCAN_WORK
from i3.modules.personal_temporal_memory import STAMP_WORK,SCAN_WORK,APPRAISAL_WORK,add
from i3.runtime.personal_marginal_memory_witness import verify_step
LAWS=BodyLaws()
def budget(e=100.,v=100.):return CognitiveBudget((e,100.,100.,100.,v),LAWS)
def filled(bits):
    m=PersonalMarginalMemory()
    for i,bit in enumerate(bits):
        if i:m.after_body_settlement()
        b=budget();assert m.store_visible(b,bit)=='STAMP_STORED' and b.work==STAMP_WORK
    return m
def snap(m):return {'pulse':m._pulse,'latest':m._latest,'cursor':m._cursor,'slots':[list(x) if x is not None else None for x in m._slots]}
def fixture(bits):
    m=filled(bits);m.after_body_settlement();before=snap(m);b=budget();w=asdict(b.work);res=m.measure_masked(b,.5,2.,lambda:2);after=snap(m);m.after_body_settlement();settled=snap(m)
    store={'status':'NO_VISIBLE_OBSERVATION','visible_bit':None,'work_before':w,'work_after':w};q={'status':res.status.name,'work_before':w,'work_after':asdict(b.work),'baseline_p':res.baseline_p,'used_p':res.used_p,'raw_receipt':asdict(res.raw_receipt)}
    return [before,after,settled,store,q]
class MarginalMemory(unittest.TestCase):
    def test_exact_cost_masked_and_beta_prior(self):
        m=filled([True,False,True,True]);m.after_body_settlement();before=snap(m);b=budget();read=Mock(return_value=2);v=m.measure_masked(b,.5,2.,read);r=v.raw_receipt
        self.assertEqual(v.status,OptionalStatus.MEASURED);self.assertEqual((r.elapsed_gap,r.planned_moves,r.arrival_gap,r.support,r.wet,r.slots_inspected),(1,2,3,4,3,8));self.assertEqual((r.empirical_p,r.beta11_p,v.used_p),(.75,4/6,.5));self.assertEqual(b.work,add(APPRAISAL_WORK,MARGINAL_SCAN_WORK));read.assert_called_once_with();self.assertEqual(snap(m),before)
    def test_lower_declared_cost_than_fixed_pairs(self):
        a=cognitive_cost(LAWS,MARGINAL_SCAN_WORK);b=cognitive_cost(LAWS,SCAN_WORK);self.assertLess(a[0],b[0]);self.assertLess(a[1],b[1]);self.assertEqual(MARGINAL_SCAN_WORK,CognitiveWork(cycles=11,memory_items=13))
    def test_minimum_support_unknown_not_dry(self):
        m=filled([False]);m.after_body_settlement();x=m.measure_masked(budget(),.5,2.,lambda:2);self.assertEqual(x.raw_receipt.support,1);self.assertIsNone(x.raw_receipt.empirical_p);self.assertIsNone(x.raw_receipt.beta11_p)
    def test_prior_avoids_extreme_probability(self):
        for bit in (True,False):
            m=filled([bit]*8);m.after_body_settlement();r=m.measure_masked(budget(),.5,2.,lambda:1).raw_receipt;self.assertEqual(r.empirical_p,float(bit));self.assertGreater(r.beta11_p,0);self.assertLess(r.beta11_p,1)
    def test_no_read_if_unpaid_or_declined(self):
        m=filled([True,False]);m.after_body_settlement();s=snap(m)
        for b,u,status,w in [(budget(0,0),2.,OptionalStatus.EVALUATION_UNFUNDED,CognitiveWork()),(budget(.03,.07),2.,OptionalStatus.MEASUREMENT_UNAFFORDABLE,APPRAISAL_WORK),(budget(),0.,OptionalStatus.DECLINED_WHILE_AFFORDABLE,APPRAISAL_WORK)]:
            read=Mock(side_effect=AssertionError('unpaid route read'));o=m.measure_masked(b,.5,u,read);self.assertEqual(o.status,status);self.assertIsNone(o.raw_receipt);read.assert_not_called();self.assertEqual(b.work,w);self.assertEqual(snap(m),s)
    def test_ring_eviction_and_unfunded_stamp(self):
        m=filled([True]+[False]*8);m.after_body_settlement();s=snap(m);self.assertEqual(m.store_visible(budget(0,0),True),'STAMP_UNFUNDED');self.assertEqual(snap(m),s);r=m.measure_masked(budget(),.5,2.,lambda:1).raw_receipt;self.assertEqual((r.support,r.wet,r.beta11_p),(8,0,.1))
    def test_charge_before_callback(self):
        m=filled([True,False]);m.after_body_settlement();b=budget()
        def read():self.assertEqual(b.work,add(APPRAISAL_WORK,MARGINAL_SCAN_WORK));return 2
        self.assertEqual(m.measure_masked(b,.5,2.,read).status,OptionalStatus.MEASURED)
    def test_reader_cannot_change_allowance_or_pulse(self):
        for mutate in ('budget','pulse'):
            m=filled([True,False]);m.after_body_settlement();b=budget()
            def read():
                if mutate=='budget':b.spend(CognitiveWork(cycles=1))
                else:m.after_body_settlement()
                return 2
            with self.assertRaises(ValueError):m.measure_masked(b,.5,2.,read)
    def test_invalid_funded_offset_fails_after_paid_block(self):
        m=filled([True,False]);m.after_body_settlement();b=budget()
        with self.assertRaises(ValueError):m.measure_masked(b,.5,2.,lambda:0)
        self.assertEqual(b.work,add(APPRAISAL_WORK,MARGINAL_SCAN_WORK))
    def test_independent_receipt_witness(self):
        r=verify_step(*fixture([True,False,True]));self.assertTrue(r['measured']);self.assertTrue(r['supported']);self.assertEqual(r['scope'],'FIXTURE_ONLY_NO_NATIVE_SETTLEMENT_AUTHENTICATION')
        self.assertFalse(verify_step(*fixture([True]))['supported'])
    def test_witness_rejects_timing_cost_count_and_content_tampering(self):
        for field in ('pulse','cost','beta','used','support','offset'):
            args=copy.deepcopy(fixture([True,True,False]));before,after,settled,storage,q=args
            if field=='pulse':settled['pulse']+=1
            if field=='cost':q['work_after']['cycles']-=1
            if field=='beta':q['raw_receipt']['beta11_p']=1.0
            if field=='used':q['used_p']=.9
            if field=='support':q['raw_receipt']['support']+=1
            if field=='offset':q['raw_receipt']['planned_moves']=1
            with self.subTest(field=field),self.assertRaises(ValueError):verify_step(*args)
if __name__=='__main__':unittest.main()
