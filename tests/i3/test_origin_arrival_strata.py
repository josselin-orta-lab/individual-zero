"""Synthetic coverage readout; no native execution or reservation."""
import copy,unittest
from tools.i3_origin_arrival_dev.verify import strata_readout,BLOCKS,ROOTS,ALTERNATIVES,PATTERNS,EST
COUNTS=('settled_ticks','no_optional_offer','optional_not_measured','measured_insufficient_support','supported_missing_offset','supported_out_of_horizon','supported_schedule_labeled','schedule_labeled_actual_future_observed','schedule_labeled_actual_future_unavailable','schedule_labeled_beyond_native_terminal','schedule_labeled_current_truth_available','schedule_labeled_current_truth_unavailable')
def fixture():
    rr=[]
    for b in BLOCKS:
        for root in ROOTS:
            for alt in ALTERNATIVES:
                for pat in PATTERNS:
                    for rep in range(2):
                        row={'current_truth_bit':True,'baseline_p':.75,'empirical_q':.5,'support_shrunk_q':.625}
                        row['scheduled_future_squared_errors']={k:row[k]**2 for k in EST}
                        counts=dict.fromkeys(COUNTS,0);counts.update(settled_ticks=1,supported_schedule_labeled=1,schedule_labeled_current_truth_available=1,schedule_labeled_beyond_native_terminal=1)
                        rr.append({'block':b,'root':root,'alternative':alt,'stock_pattern':pat,'arrival_diagnostic':{'counts':counts,'rows':[row]}})
    return rr
class Strata(unittest.TestCase):
    def test_complete_label_coverage_separate_from_parity(self):
        rr=fixture();s,g=strata_readout(rr,True);self.assertEqual(len(s),16);self.assertTrue(g)
        self.assertTrue(all(x['complete_pairs']==2 and x['arrival_counts']['supported_schedule_labeled']==2 for x in s))
        self.assertEqual(s[0]['same_rows_current_mse']['baseline_p'],.0625)
        self.assertEqual(s[0]['same_rows_future_mse']['baseline_p'],.5625)
        _,g=strata_readout(rr,False);self.assertFalse(g)
    def test_absence_undefined_not_dry(self):
        rr=fixture()
        for v in rr[:2]:
            c=v['arrival_diagnostic']['counts'];c.update(supported_schedule_labeled=0,schedule_labeled_current_truth_available=0,schedule_labeled_beyond_native_terminal=0,supported_out_of_horizon=1)
            v['arrival_diagnostic']['rows']=[]
        s,g=strata_readout(rr,True);self.assertFalse(g)
        self.assertIsNone(s[0]['scheduled_future_mse']);self.assertIsNone(s[0]['same_rows_current_mse'])
    def test_counts_tamper_fails(self):
        rr=fixture();rr[0]['arrival_diagnostic']['counts']['supported_schedule_labeled']=2
        with self.assertRaises(ValueError):strata_readout(rr,True)
if __name__=='__main__':unittest.main()
