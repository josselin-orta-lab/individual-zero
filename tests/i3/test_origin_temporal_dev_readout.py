"""Synthetic fixed planned-time temporal readout only; no native execution."""
import copy,unittest
from tools.i3_origin_temporal_dev.readout import summarize,reduce,canon,h

def row():return {'t':10,'planned_moves':2,'travel_moves':2,'arrival_tick':12,'elapsed_gap':3,'arrival_gap':5,'support':2,'wet':1,'baseline_p':.25,'empirical_q':.5,'support_shrunk_q':.375,'current_truth_bit':False,'scheduled_future_bit':True,'actual_future_bit':True,'actual_future_status':'ACTUAL_FUTURE_CAPTURE_BIT_OBSERVED','scheduled_future_squared_errors':{'baseline_p':.5625,'empirical_q':.25,'support_shrunk_q':.390625}}
class TemporalReadout(unittest.TestCase):
    def test_paid_planned_target_and_actual_subset(self):
        a=row();b=copy.deepcopy(a);b['actual_future_bit']=None;b['actual_future_status']='SCHEDULE_ONLY_BEYOND_NATIVE_TERMINAL';x=summarize([a,b]);self.assertEqual(x['schedule_labels'],2);self.assertEqual(x['actual_future_labels'],1);self.assertEqual(x['planned_physical_distance_counts'],{'2':2});self.assertEqual(x['arrival_gap_counts'],{'5':2});self.assertEqual(x['future_mse_all_schedule_labels']['empirical_q'],.25);self.assertNotIn('current_mse',x)
    def test_fabricated_support_error_or_missing_actual_as_false_rejected(self):
        for k,v in [('support',1),('arrival_gap',4),('elapsed_gap',9),('empirical_q',.1),('actual_future_bit',False)]:
            a=row();a[k]=v
            with self.subTest(k=k),self.assertRaises(ValueError):summarize([a])
    def test_missing_pairs_preserve_undefined_coverage(self):
        c={'schema':'i3-origin-temporal-masked-cohort-cold/v1','scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED','assigned':64,'sealed':0,'complete_pairs':0,'pairs':[],'status':'DEV_INCOMPLETE_STOP_NO_RETRY','schedule_label_coverage_complete':False};raw=canon(c);x=reduce(raw,h(raw));self.assertEqual(len(x['pairs']),32);self.assertEqual(len(x['strata']),16);self.assertIsNone(x['overall_descriptive']['future_mse_all_schedule_labels']);self.assertFalse(x['technical_parity_complete'])
if __name__=='__main__':unittest.main()
