import unittest
from tools.i3_perceptual_gap_two_stationary_stronger_actual_work_audit import *
def w(v):return dict(zip(KEYS,v,strict=True))
def r(status,a,b,**k):return {'status':status,'work_before':w(a),'work_after':w(b),**k}
def obj(p,g,d,refresh='PAID'):
    return {'info':{'dev_personal_perceptual_feedback':{'feedback':{'mode':'PERCEPTUAL_MASKED_NO_SCORE_APPLICATION','content_applied':False,'process':p,'register':g},'refresh':refresh,'total_work':w(d)}},'funding_phases':{'decision':{'work':w(d)}}}
class T(unittest.TestCase):
    def test_idle_eligibility(self):
        z=reduce_tick(obj(r('NO_DUE_DEBT_APPRAISAL_PAID',ZERO,LOOKUP),None,(3,0,1,0)))
        self.assertEqual(z['total'],LOOKUP);self.assertEqual(charge(z['total'])['energy_exact'],'1/5000')
    def test_due_and_write(self):
        p=r('DEBT_PROCESSED_MASKED',ZERO,(7,0,37,0),count=2,settled=[[]],missing=1,expired=0)
        g=r('PERCEPTUAL_DEBT_STORED_MASKED',(19,0,50,0),(23,0,67,0))
        z=reduce_tick(obj(p,g,(30,0,67,0)));self.assertEqual(z['total'],(11,0,54,0));self.assertEqual(z['distinct_capture'],1)
        self.assertEqual(summarize([z,z])['total']['work']['cycles'],22)
    def test_unfunded(self):
        z=reduce_tick(obj(None,None,ZERO,'UNFUNDED'));self.assertEqual(z['total'],ZERO)
        self.assertEqual(reduce_tick(obj(r('PROCESS_UNFUNDED_APPRAISAL_PAID',ZERO,LOOKUP),r('WRITE_UNFUNDED_APPRAISAL_PAID',LOOKUP,(2,0,11,0)),(3,0,11,0)))['total'],(2,0,11,0))
    def test_bad_bill(self):
        with self.assertRaises(ValueError):reduce_tick(obj(r('NO_DUE_DEBT_APPRAISAL_PAID',ZERO,(1,0,1,0)),None,(3,0,1,0)))
        with self.assertRaises(ValueError):reduce_tick(obj(r('DEBT_PROCESSED_MASKED',ZERO,(4,0,19,0),count=1,settled=[],missing=0,expired=0),None,(4,0,19,0)))
if __name__=='__main__':unittest.main()
