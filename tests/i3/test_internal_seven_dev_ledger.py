"""Posthoc reducer falsifiers. Entirely synthetic, no original or native engine."""
import copy,unittest
from tools import i3_internal_seven_dev_ledger as S

def fixture():
 rows=[]
 for arm in ('wet-then-dry','never-wet'):
  for i in range(16):
   wet=arm=='wet-then-dry';rows.append({'unit':f'{arm}/{i}','condition':f'root/{arm}','history_score':{'prefix_nonvisible_target_scores':2 if wet else 0,'prefix_nonvisible_target_admissions':1 if wet and i<14 else 0,'return_motor_tick':26 if wet and i==0 else (10 if not wet and i<9 else None),'first_nonvisible_funded_score_tick':5 if wet and i<3 else (6 if wet else 3)}})
 return {'status':'DEV_HISTORY_SCORE_COVERAGE_PASS','assigned':32,'sealed':32,'receipts':rows}
class Contracts(unittest.TestCase):
 def test_counts_are_distinct(self):
  a=S.history_detail(fixture());self.assertFalse(a['exposure_matched']);self.assertEqual(a['causal_effect'],'NOT_ESTABLISHED');wet=a['arms']['wet-then-dry'];dry=a['arms']['never-wet'];self.assertEqual((wet['target_score_lives'],wet['target_admission_lives'],wet['physical_return_lives'],wet['prefix_target_score_events'],wet['prefix_target_admission_events']),(16,14,1,32,14));self.assertEqual((dry['target_score_lives'],dry['target_admission_lives'],dry['physical_return_lives']),(0,0,9));self.assertEqual(wet['physical_return_ticks'],[26])
 def test_reject_duplicate_and_missing(self):
  for new in (fixture()['receipts'][:-1],fixture()['receipts'][:-1]+[fixture()['receipts'][0]]):
   x=fixture();x['receipts']=new;self.assertRaises(PermissionError,S.history_detail,x)
 def test_reject_bad_event_timing_boolean(self):
  for key,val in (('prefix_nonvisible_target_admissions',100),('prefix_nonvisible_target_scores',-1),('return_motor_tick',33),('first_nonvisible_funded_score_tick',True)):
   x=fixture();x['receipts'][0]['history_score'][key]=val;self.assertRaises(PermissionError,S.history_detail,x)
 def test_reject_wrong_arm_or_disposition(self):
  x=fixture();x['receipts'][0]['condition']='foreign';self.assertRaises(PermissionError,S.history_detail,x);x=fixture();x['status']='DEV_INSUFFICIENT_COVERAGE';self.assertRaises(PermissionError,S.history_detail,x)
if __name__=='__main__':unittest.main()
