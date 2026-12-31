import copy
import unittest
from tools.i3_stock_predictability_dev.clock_audit import audit_clock
def fixture():
    trace=[];truth=[];epoch=0
    for t,(visible,retained,world,stored) in enumerate(((True,True,True,None),(None,None,False,None),(True,False,True,[1,True,False]),(True,True,True,[1,False,True]),(True,False,False,[1,True,False]),(True,True,True,[1,False,True]),(False,None,False,None)),1):
        if visible is None:d={'refresh':'UNFUNDED'}
        else:
            epoch+=1
            d={'refresh':'PAID','memory':{'paid_epoch':epoch,'origin_known':True,'origin_visible':visible,'current_retained_bit':retained,'storage_status':'STORED' if stored is not None else 'NO_PRIOR_PAID_STAMP' if visible else 'NOT_DIRECTLY_VISIBLE','stored_transition':stored}}
        if t==7:d['optional']={'status':'MEASURED','raw_paid_estimate':{'paid_epoch_gap':1,'previous_bit':True,'slots_inspected':8,'support':2,'wet':0}}
        trace.append({'t':t,'info':{'dev_personal_transition':d}});truth.append({'primitive':{'t':t,'origin_wet':world}})
    return {'steps_lived':7,'trace':trace,'private_origin_truth_witness':{'rows':truth}}
class ClockAuditTest(unittest.TestCase):
    def test_paid_epoch_not_world_tick_and_miss_not_truth(self):
        r=audit_clock(fixture());c=r['counts']
        self.assertEqual(c['unfunded_epoch_ticks'],1)
        self.assertEqual(c['visible_false_dry'],1);self.assertEqual(c['visible_truth_mismatches'],1)
        self.assertEqual(c['stored_perceptual_mismatch'],2)
        self.assertEqual(c['stored_clock_mismatches'],1)
        self.assertEqual(c['query_clock_mismatches'],0)
        self.assertEqual(c['retained_slot_clock_mismatches'],1)
        self.assertEqual(c['supported_measurements'],1)
        self.assertEqual(r['measured'][0]['retained_world_gaps'],[2,1])
    def test_reject_wrong_support_and_epoch(self):
        x=fixture();x['trace'][-1]['info']['dev_personal_transition']['optional']['raw_paid_estimate']['support']=3
        with self.assertRaisesRegex(ValueError,'matched slot'):audit_clock(x)
        x=fixture();x['trace'][2]['info']['dev_personal_transition']['memory']['paid_epoch']=3
        with self.assertRaisesRegex(ValueError,'paid epoch chain'):audit_clock(x)
    def test_separate_paid_stamp_and_world_truth(self):
        x=fixture();x['private_origin_truth_witness']['rows'][2]['primitive']['origin_wet']=False
        r=audit_clock(x)
        self.assertEqual(r['counts']['visible_truth_mismatches'],0)
        self.assertEqual(r['counts']['supported_measurements'],1)
if __name__=='__main__':unittest.main()
