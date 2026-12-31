"""Synthetic fixed planned-time marginal readout only; no native execution."""
import copy,unittest
from tools.i3_origin_marginal_early_regime_switch_dev.readout import summarize,reduce,canon,h,paid_work

def row():return {'t':10,'planned_moves':2,'travel_moves':2,'arrival_tick':12,'elapsed_gap':3,'arrival_gap':5,'support':2,'wet':1,'baseline_p':.25,'marginal_raw_p':.5,'marginal_beta11_p':.5,'current_truth_bit':False,'scheduled_future_bit':True,'actual_future_bit':True,'actual_future_status':'ACTUAL_FUTURE_CAPTURE_BIT_OBSERVED','scheduled_future_squared_errors':{'baseline_p':.5625,'marginal_raw_p':.25,'marginal_beta11_p':.25}}
class MarginalReadout(unittest.TestCase):
    def test_paid_planned_target_and_actual_subset(self):
        a=row();b=copy.deepcopy(a);b['actual_future_bit']=None;b['actual_future_status']='SCHEDULE_ONLY_BEYOND_NATIVE_TERMINAL';x=summarize([a,b]);self.assertEqual(x['schedule_labels'],2);self.assertEqual(x['actual_future_labels'],1);self.assertEqual(x['planned_physical_distance_counts'],{'2':2});self.assertEqual(x['arrival_gap_counts'],{'5':2});self.assertEqual(x['future_mse_all_schedule_labels']['marginal_raw_p'],.25);self.assertNotIn('current_mse',x)
    def test_fabricated_support_error_or_missing_actual_as_false_rejected(self):
        for k,v in [('support',1),('arrival_gap',4),('elapsed_gap',9),('marginal_raw_p',.1),('actual_future_bit',False)]:
            a=row();a[k]=v
            with self.subTest(k=k),self.assertRaises(ValueError):summarize([a])
    def test_paid_work_excludes_unmeasured_appraisals(self):
        s={'stored':3,'measured':4,'supported':2};c={'supported_schedule_labeled':1,'supported_out_of_horizon':1,'measured_insufficient_support':2}
        self.assertEqual(paid_work(s,c),{'stored_stamps':3,'measured_queries':4,'stamp_cycles':3,'stamp_memory_items':15,'measured_query_cycles_including_appraisal':48,'measured_query_memory_items':52})
        with self.assertRaises(ValueError):paid_work(s,c|{'measured_insufficient_support':1})
    def test_partial_pair_work_and_estimates_aggregate_without_promoting_coverage(self):
        c={'schema':'i3-origin-marginal-early-regime-switch-cohort-cold/v1','scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED','assigned':128,'sealed':2,'complete_pairs':1,'status':'DEV_INCOMPLETE_STOP_NO_RETRY','schedule_label_coverage_complete':False}
        p={'pair':'primary/compact3x2/persistent-alternative/steady-low/r0','block':'primary','root':'compact3x2','alternative':'persistent-alternative','stock_pattern':'steady-low','steps':12,'status':'DEV_MATCHED_MARGINAL_OBSERVER_PARITY_WITNESSED','receipt_semantics':{'stored':3,'measured':2,'supported':1},'marginal_diagnostic':{'schema':'i3-internal-dev-paid-marginal-arrival-diagnostic/v1','scientific_verdict':'NOT_ISSUED','rows':[row()],'counts':{'supported_schedule_labeled':1,'supported_out_of_horizon':0,'measured_insufficient_support':1,'schedule_labeled_actual_future_observed':1}}}
        c['pairs']=[p];raw=canon(c);out=reduce(raw,h(raw));self.assertFalse(out['technical_parity_complete']);self.assertEqual(out['paid_stamp_and_measured_query_work']['measured_query_cycles_including_appraisal'],24);self.assertEqual(out['overall_descriptive']['future_mse_all_schedule_labels']['marginal_beta11_p'],.25)
    def test_regime_block_benchmark_is_external_same_label_and_missing_is_undefined(self):
        c={'schema':'i3-origin-marginal-early-regime-switch-cohort-cold/v1','scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED','assigned':128,'sealed':4,'complete_pairs':2,'status':'DEV_INCOMPLETE_STOP_NO_RETRY','schedule_label_coverage_complete':False}
        pairs=[]
        for block,pattern,bit in [('primary','steady-low',False),('technical-repeat','steady-high',True)]:
            r=row();r['scheduled_future_bit']=r['actual_future_bit']=bit
            r['scheduled_future_squared_errors']={k:(r[k]-int(bit))**2 for k in ('baseline_p','marginal_raw_p','marginal_beta11_p')}
            pairs.append({'pair':f'{block}/compact3x2/persistent-alternative/{pattern}/r0','block':block,'root':'compact3x2','alternative':'persistent-alternative','stock_pattern':pattern,'steps':12,'status':'DEV_MATCHED_MARGINAL_OBSERVER_PARITY_WITNESSED','receipt_semantics':{'stored':3,'measured':1,'supported':1},'marginal_diagnostic':{'schema':'i3-internal-dev-paid-marginal-arrival-diagnostic/v1','scientific_verdict':'NOT_ISSUED','rows':[r],'counts':{'supported_schedule_labeled':1,'supported_out_of_horizon':0,'measured_insufficient_support':0,'schedule_labeled_actual_future_observed':1}}})
        c['pairs']=pairs;raw=canon(c);out=reduce(raw,h(raw))
        self.assertEqual(len(out['regime_blocks']),8)
        self.assertEqual(sum(r['assigned_pairs'] for r in out['regime_blocks']),64)
        self.assertEqual(len(out['regime_block_phases']),32)
        observed=[r for r in out['regime_block_phases'] if r['description']['schedule_labels']]
        self.assertEqual([(r['assigned_target_rate_external_only'],r['assigned_target_rate_reference_mse'],r['description']['constant_no_information_mse']) for r in observed],[(.25,.0625,.25),(.75,.0625,.25)])
        for missing in (r for r in out['regime_block_phases'] if not r['description']['schedule_labels']):
            self.assertIsNone(missing['assigned_target_rate_reference_mse']);self.assertIsNone(missing['description']['constant_no_information_mse'])
        self.assertFalse(out['technical_parity_complete'])
    def test_switch_pre_post_crossing_and_same_side_target_labels(self):
        c={'schema':'i3-origin-marginal-early-regime-switch-cohort-cold/v1','scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED','assigned':128,'sealed':2,'complete_pairs':1,'status':'DEV_INCOMPLETE_STOP_NO_RETRY','schedule_label_coverage_complete':False}
        rr=[]
        for t,arr,bit in ((11,13,False),(12,14,True),(14,16,True),(24,26,False),(36,38,False)):
            r=row();r.update(t=t,arrival_tick=arr,scheduled_future_bit=bit,actual_future_bit=bit);r['scheduled_future_squared_errors']={k:(r[k]-int(bit))**2 for k in ('baseline_p','marginal_raw_p','marginal_beta11_p')};rr.append(r)
        p={'pair':'primary/compact3x2/persistent-alternative/low-to-high-early/r0','block':'primary','root':'compact3x2','alternative':'persistent-alternative','stock_pattern':'low-to-high-early','steps':48,'status':'DEV_MATCHED_MARGINAL_OBSERVER_PARITY_WITNESSED','receipt_semantics':{'stored':8,'measured':5,'supported':5},'marginal_diagnostic':{'schema':'i3-internal-dev-paid-marginal-arrival-diagnostic/v1','scientific_verdict':'NOT_ISSUED','rows':rr,'counts':{'supported_schedule_labeled':5,'supported_out_of_horizon':0,'measured_insufficient_support':0,'schedule_labeled_actual_future_observed':5}}}
        c['pairs']=[p];raw=canon(c);out=reduce(raw,h(raw));g=[r for r in out['regime_block_phases'] if r['block']=='primary' and r['regime']=='low-to-high-early']
        self.assertEqual([(r['target_phase'],r['assigned_target_rate_external_only'],r['description']['schedule_labels'],r['cross_boundary']['description']['schedule_labels'],r['same_side']['description']['schedule_labels'],r['assigned_target_rate_reference_mse']) for r in g],[('pre-switch-window',.25,1,0,1,.0625),('early-post-window',.75,2,1,1,.0625),('mid-post-window',.75,1,0,1,.5625),('late-post-window',.75,1,0,1,.5625)])
        self.assertEqual(sum(r['description']['schedule_labels'] for r in out['regime_block_phases']),5);self.assertFalse(out['technical_parity_complete'])
    def test_missing_pairs_preserve_undefined_coverage(self):
        c={'schema':'i3-origin-marginal-early-regime-switch-cohort-cold/v1','scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED','assigned':128,'sealed':0,'complete_pairs':0,'pairs':[],'status':'DEV_INCOMPLETE_STOP_NO_RETRY','schedule_label_coverage_complete':False};raw=canon(c);x=reduce(raw,h(raw));self.assertEqual(len(x['pairs']),64);self.assertEqual(len(x['strata']),32);self.assertIsNone(x['overall_descriptive']['future_mse_all_schedule_labels']);self.assertFalse(x['technical_parity_complete'])
if __name__=='__main__':unittest.main()
