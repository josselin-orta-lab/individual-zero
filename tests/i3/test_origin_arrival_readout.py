import copy,unittest
from tools.i3_origin_arrival_dev.readout import *
def fixture():
    rows=[]
    for b in BLOCKS:
        for r in ROOTS:
            for a in ALTERNATIVES:
                for p in PATTERNS:
                    for i in range(REPLICATES):
                        row={'t':1,'travel_moves':2,'arrival_tick':3,'current_truth_bit':True,'scheduled_future_bit':False,'actual_future_bit':None,
                             'actual_future_status':'SCHEDULE_ONLY_BEYOND_NATIVE_TERMINAL','baseline_p':.75,'empirical_q':.5,'support_shrunk_q':.625}
                        row['scheduled_future_squared_errors']={k:row[k]**2 for k in EST}
                        record={'schema':'i3-internal-dev-existing-estimate-arrival-diagnostic/v1','scientific_verdict':'NOT_ISSUED','rows':[row],'counts':{'supported_schedule_labeled':1,'schedule_labeled_current_truth_available':1}}
                        rows.append({'pair':f'{b}/{r}/{a}/{p}/r{i}','block':b,'root':r,'alternative':a,'stock_pattern':p,'status':'DEV_MATCHED_ARRIVAL_OBSERVER_PARITY_WITNESSED','steps':2,'arrival_diagnostic':record})
    return {'schema':'i3-origin-arrival-parity-cohort-cold/v1','scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED','assigned':64,'sealed':64,'complete_pairs':32,
            'schedule_label_coverage_complete':True,'status':'DEV_ARRIVAL_PARITY_AND_SCHEDULE_LABEL_COVERAGE_PASS','pairs':rows}
def run(x):
    b=canon(x);return reduce(b,h(b))
class Readout(unittest.TestCase):
    def test_exact_common_rows_and_schedule_only(self):
        r=run(fixture());self.assertEqual(r['overall_descriptive']['schedule_labels'],32);self.assertEqual(r['overall_descriptive']['current_vs_future_bit_changed'],32)
        self.assertEqual(r['overall_descriptive']['current_mse_same_rows']['baseline_p'],.0625)
        self.assertEqual(r['overall_descriptive']['future_mse_same_rows']['baseline_p'],.5625)
        self.assertEqual(r['overall_descriptive']['actual_future_status_counts']['SCHEDULE_ONLY_BEYOND_NATIVE_TERMINAL'],32)
        self.assertEqual(r['overall_descriptive']['planned_physical_distance_counts'],{'2':32})
        self.assertEqual(r['scientific_verdict'],'NOT_ISSUED')
    def test_incomplete_pairs_and_empty_strata_explicit(self):
        x=fixture();x['pairs']=x['pairs'][:1];x.update(sealed=2,complete_pairs=1,schedule_label_coverage_complete=False,status='DEV_INCOMPLETE_STOP_NO_RETRY')
        r=run(x);self.assertFalse(r['technical_parity_complete']);self.assertEqual(len(r['pairs']),32)
        self.assertEqual(len([s for s in r['strata'] if s['description']['future_mse_all_schedule_labels'] is None]),15)
    def test_wrong_future_and_timing_rejected(self):
        for kind in ('future','arrival','error'):
            x=fixture();r=x['pairs'][0]['arrival_diagnostic']['rows'][0]
            if kind=='future':r['actual_future_bit']=False
            if kind=='arrival':r['arrival_tick']=4
            if kind=='error':r['scheduled_future_squared_errors']['baseline_p']=.0
            with self.subTest(kind=kind),self.assertRaises(ValueError):run(x)
if __name__=='__main__':unittest.main()
