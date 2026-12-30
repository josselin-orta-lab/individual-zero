import copy,unittest
from tools.i3_optional_acquisition_dev.optional_gate import OptionalReadGate,Offer,Prior
from tools.i3_optional_acquisition_dev.verify_gate import verify
from i3.modules.body import CognitiveBudget,BodyLaws,CognitiveWork

def record(v=100.,p=.5,mode='visible',available=True,reachable=True,source=None):
 b=CognitiveBudget((100.,60.,45.,90.,v),BodyLaws());g=OptionalReadGate(b,Offer(available,reachable),Prior(p,1.),mode);g.run((lambda:.7) if source is None else lambda:source(b));return g.audit()
class Verify(unittest.TestCase):
 def test_valid_paths(self):
  for r in (record(available=False),record(v=.02),record(v=.06),record(p=1.),record(),record(mode='masked'),record(source=lambda b:float('nan')),record(source=lambda b:b.spend(CognitiveWork(cycles=1)) or .6)):
   x=verify(r);self.assertEqual(x['status'],r['status']);self.assertEqual(x['native_execution'],'NOT_RUN')
 def test_read_without_paid_acquisition_rejected(self):
  r=record();del r['events'][6];self.assertRaises(ValueError,verify,r)
 def test_forged_appraisal_and_classification_rejected(self):
  r=record(p=1.);r['events'][3]['acquisition_affordable']=False;self.assertRaises(ValueError,verify,r);r=record(v=.06);r['status']='AFFORDABLE_DECLINED_WITHOUT_READ';r['events'][-1]['status']=r['status'];self.assertRaises(ValueError,verify,r)
 def test_forged_work_body_and_result_leak_rejected(self):
  for kind in ('work','body','leak'):
   r=record(mode='masked')
   if kind=='work':r['events'][5]['ledger']['cumulative_work']['cycles']=1
   elif kind=='body':r['events'][5]['ledger']['remaining_body'][0]=100.
   else:r['consumer_value']=.7
   self.assertRaises(ValueError,verify,r)
 def test_failed_or_partial_not_promoted(self):
  r=record(source=lambda b:float('nan'));r['status']='PAID_RESULT_VISIBLE';self.assertRaises(ValueError,verify,r)
if __name__=='__main__':unittest.main()
