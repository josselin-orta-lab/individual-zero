import copy,unittest
from tools.i3_personal_perceptual_feedback_error_calibration_audit import *
def prior(issue,target,source):
    f=[issue,target,3,4,True,1,16];z={'disposition':'SETTLED_PERSONAL_PAID_CAPTURE','disposition_tick':target,'debt':f[:4],'paid_bit':True,'squared_error':'1/16','source_paid_capture':source}
    return f,z
class T(unittest.TestCase):
    def test_prior_only_regularized(self):
        a,b=prior(3,4,2);c,d=prior(7,8,6)
        z={'source_paid_capture':10,'issue_tick':11};v=estimate(z,[a,c]+[None]*6,{3:b,7:d})
        self.assertEqual(v['support'],2);self.assertEqual(v['predicted_personal_loss'],'5/32')
    def test_source_disjoint(self):
        a,b=prior(3,4,2);c,d=prior(7,8,4)
        z={'source_paid_capture':8,'issue_tick':11};v=estimate(z,[a,c]+[None]*6,{3:b,7:d})
        self.assertEqual(v['support'],1);self.assertEqual(v['selected_prior_issues'],[3])
        z['source_paid_capture']=10;v=estimate(z,[a,c]+[None]*6,{3:b,7:d});self.assertEqual(v['support'],1);self.assertEqual(v['selected_prior_issues'],[7])
    def test_future_and_mismatch(self):
        a,b=prior(3,5,2)
        with self.assertRaises(ValueError):estimate({'source_paid_capture':3,'issue_tick':4},[a]+[None]*7,{3:b})
        b['squared_error']='1/4'
        with self.assertRaises(ValueError):estimate({'source_paid_capture':8,'issue_tick':9},[a]+[None]*7,{3:b})
    def test_summary_separates_missing(self):
        x=[{'support':2,'actual_loss':'1/16','predicted_personal_loss':'1/16','pair':'a'},{'support':2,'actual_loss':None,'predicted_personal_loss':'1/16','pair':'b'},{'support':1,'actual_loss':'1/4','predicted_personal_loss':'1/4','pair':'c'}];s=summary(x);self.assertEqual((s['forecast_rows'],s['settled_rows'],s['supported_settled_rows']),(3,2,1))
if __name__=='__main__':unittest.main()
