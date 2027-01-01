import unittest
from tools.i3_perceptual_gap_two_stationary_stronger_opportunity_funnel_audit import *
def z(**k):return {'pair':'a','defined_forecast':True,'source_paid_capture':14,'issue_tick':15,'target_capture':16,'arrival_target':17,'gap':2,'supported_marginal':True,'eligible_geometry':True,'registration_status':'PERCEPTUAL_DEBT_STORED_MASKED','target_storage_status':'STAMP_STORED','target_process_status':'DEBT_PROCESSED_MASKED','disposition':'SETTLED_PERSONAL_PAID_CAPTURE','squared_error':'1/4'}|k
class T(unittest.TestCase):
    def test_primary(self):
        self.assertTrue(primary(z()));self.assertFalse(primary(z(source_paid_capture=11)));self.assertFalse(primary(z(target_capture=49)))
    def test_paid(self):
        a=z();b=z(issue_tick=14,source_paid_capture=13,gap=3,pair='a');s=summary([a,b]);self.assertEqual(s['settled_forecasts'],2);self.assertEqual(s['settled_distinct_captures'],1)
    def test_funnel(self):
        a=z(registration_status='WRITE_UNFUNDED_APPRAISAL_PAID',disposition='NOT_REGISTERED',squared_error=None)
        b=z(disposition='TERMINAL_PENDING_NO_PERSONAL_SCORE',target_process_status='PROCESS_UNFUNDED_APPRAISAL_PAID',squared_error=None)
        c=z(target_storage_status='NO_VISIBLE_OBSERVATION',disposition='DUE_WITHOUT_PAID_CAPTURE',squared_error=None)
        s=summary([a,b,c]);self.assertEqual(s['paid_target_forecasts'],2);self.assertEqual(s['registered'],2);self.assertEqual(s['settled_forecasts'],0)
    def test_geometry_ineligible(self):
        a=z(eligible_geometry=False,defined_forecast=False,target_capture=None,disposition='NOT_REGISTERED',squared_error=None)
        self.assertEqual(classify(a),'SUPPORTED_GEOMETRY_INELIGIBLE');self.assertEqual(summary([a])['supported'],0)
    def test_reject(self):
        with self.assertRaises(ValueError):classify(z(target_storage_status='NO_VISIBLE_OBSERVATION'))
        with self.assertRaises(ValueError):classify(z(disposition='DUE_WITHOUT_PAID_CAPTURE',squared_error=None))
if __name__=='__main__':unittest.main()
