"""Isolated structural and body-funding tests; no native life entrypoint."""
import unittest
from dataclasses import asdict
from unittest.mock import Mock
from i3.modules.body import BodyLaws,CognitiveBudget,CognitiveWork
from i3.modules.cognitive_optional import OptionalStatus
from i3.modules.personal_temporal_memory import PersonalTemporalMemory,STAMP_WORK,SCAN_WORK,APPRAISAL_WORK,add,PAIR_COMPARISONS

LAWS=BodyLaws()
def budget(e=100.,v=100.):return CognitiveBudget((e,100.,100.,100.,v),LAWS)
def filled(bits):
    m=PersonalTemporalMemory()
    for i,bit in enumerate(bits):
        if i:m.after_body_settlement()
        b=budget();assert m.store_visible(b,bit)=='STAMP_STORED' and b.work==STAMP_WORK
    return m
class TemporalMemory(unittest.TestCase):
    def test_paid_stamp_and_unfunded_preserves_state(self):
        m=PersonalTemporalMemory();b=budget(0.,0.);old=asdict(m);self.assertEqual(m.store_visible(b,False),'STAMP_UNFUNDED');self.assertEqual(asdict(m),old);self.assertEqual(b.work,CognitiveWork());b=budget();self.assertEqual(m.store_visible(b,False),'STAMP_STORED');self.assertEqual(b.work,STAMP_WORK);self.assertEqual(m._slots[0],(0,False))
    def test_clock_advances_without_funding_and_without_external_input(self):
        m=PersonalTemporalMemory();m.store_visible(budget(),True)
        for _ in range(3):m.after_body_settlement()
        self.assertEqual(m._pulse,3);self.assertEqual(m._latest,0);self.assertEqual(m._slots[0],(0,True));self.assertEqual(m.store_visible(budget(0,0),False),'STAMP_UNFUNDED');self.assertEqual(m._latest,0)
        m.after_body_settlement();m.store_visible(budget(),False);self.assertEqual(m._slots[1],(4,False))
    def test_missing_is_not_false_and_duplicate_rejected(self):
        m=PersonalTemporalMemory();b=budget()
        with self.assertRaises(ValueError):m.store_visible(b,None)
        self.assertEqual(b.work,CognitiveWork());m.store_visible(b,True);old=asdict(m)
        with self.assertRaises(ValueError):m.store_visible(b,False)
        self.assertEqual(asdict(m),old)
    def test_multi_lag_scan_fixed_cost_masked_and_exact_support(self):
        # Eight paid wet/dry observations. Latest wet at pulse7; query two
        # pulses later with one planned move -> target interval3.
        m=filled([True,False,True,False,True,False,True,True]);m.after_body_settlement();m.after_body_settlement();b=budget();old=asdict(m);read=Mock(return_value=1)
        out=m.measure_masked(b,.5,2.,read);self.assertEqual(out.status,OptionalStatus.MEASURED);self.assertEqual(b.work,add(APPRAISAL_WORK,SCAN_WORK));read.assert_called_once_with();self.assertEqual(asdict(m),old);r=out.raw_receipt
        self.assertEqual((r.elapsed_gap,r.planned_moves,r.arrival_gap,r.support,r.wet,r.pairs_inspected),(2,1,3,3,1,PAIR_COMPARISONS));self.assertAlmostEqual(r.probability,1/3);self.assertEqual(out.used_p,.5)
    def test_no_support_is_not_dry(self):
        m=filled([True]);m.after_body_settlement();b=budget();out=m.measure_masked(b,.5,2.,lambda:2);self.assertEqual(out.status,OptionalStatus.MEASURED);self.assertEqual(out.raw_receipt.support,0);self.assertIsNone(out.raw_receipt.probability);self.assertEqual(out.used_p,.5)
    def test_no_read_if_appraisal_unfunded_unaffordable_or_declined(self):
        m=filled([True]);m.after_body_settlement();old=asdict(m)
        for b,urgency,status,work in [(budget(0,0),2.,OptionalStatus.EVALUATION_UNFUNDED,CognitiveWork()),(budget(.03,.07),2.,OptionalStatus.MEASUREMENT_UNAFFORDABLE,APPRAISAL_WORK),(budget(),0.,OptionalStatus.DECLINED_WHILE_AFFORDABLE,APPRAISAL_WORK)]:
            read=Mock(side_effect=AssertionError('unpaid plan read'));r=m.measure_masked(b,.5,urgency,read);self.assertEqual(r.status,status);self.assertIsNone(r.raw_receipt);read.assert_not_called();self.assertEqual(b.work,work);self.assertEqual(asdict(m),old)
    def test_circular_history_no_fabricated_memory_or_future_stamp(self):
        m=filled([True]*9);self.assertEqual({x[0] for x in m._slots},set(range(1,9)));self.assertEqual(len(m._slots),8);m.after_body_settlement();o=m.measure_masked(budget(),.5,2.,lambda:2);self.assertEqual(o.raw_receipt.support,5);self.assertEqual(o.raw_receipt.wet,5)
    def test_invalid_funded_route_fails_closed_after_paid_block(self):
        m=filled([True]);m.after_body_settlement();b=budget();old=asdict(m);read=Mock(return_value=0)
        with self.assertRaises(ValueError):m.measure_masked(b,.5,2.,read)
        read.assert_called_once();self.assertEqual(b.work,add(APPRAISAL_WORK,SCAN_WORK));self.assertEqual(asdict(m),old)
    def test_plan_reader_cannot_spend_more_than_declared(self):
        m=filled([True]);m.after_body_settlement();b=budget()
        def invalid():b.spend(CognitiveWork(cycles=1));return 2
        with self.assertRaises(ValueError):m.measure_masked(b,.5,2.,invalid)
    def test_plan_reader_cannot_modify_somatic_state(self):
        m=filled([True]);m.after_body_settlement();b=budget()
        def invalid():m.after_body_settlement();return 2
        with self.assertRaises(ValueError):m.measure_masked(b,.5,2.,invalid)
    def test_exact_cost_is_charged_at_support_zero_and_full(self):
        a=filled([False]);a.after_body_settlement();b=budget();out=a.measure_masked(b,.5,2.,lambda:2);self.assertEqual(out.raw_receipt.support,0);bill=b.work
        a=filled([False]*8);a.after_body_settlement();b=budget();out=a.measure_masked(b,.5,2.,lambda:2);self.assertEqual(out.raw_receipt.support,5);self.assertEqual(out.raw_receipt.wet,0);self.assertEqual(out.raw_receipt.probability,0);self.assertEqual(bill,b.work)
if __name__=='__main__':unittest.main()
