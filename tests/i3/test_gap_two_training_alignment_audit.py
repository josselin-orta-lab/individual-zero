import unittest
from tools.i3_gap_two_training_alignment_audit import summary,phase
def row(pair='a',label=True,scope='BOTH_EDGES_TARGET_PHASE'):
 return {'pair':pair,'external_bit':label,'personal_bit':label,'train_scope':scope,'target_schedule_agree':True,'source_sensor_disagree':False,'training_agree':2,'training_sensor_edge_disagree':0,'conditional':'3/4','native':'1/2'}
class T(unittest.TestCase):
 def test_equal_pair_not_rows(self):
  q=summary([row(),row(),row('b',False)],'external_bit')
  self.assertEqual(q['equal_pair_mse']['conditional']['exact'],'5/16')
  self.assertEqual(q['rows'],3);self.assertEqual(q['pairs'],2)
 def test_unsettled_not_label(self):
  z=row();z['personal_bit']=None
  self.assertEqual(summary([z],'personal_bit')['rows'],0)
  self.assertIsNone(summary([z],'personal_bit')['equal_pair_mse']['conditional'])
 def test_external_phase_classification(self):
  q=summary([row(),row('b',False,'AT_LEAST_ONE_EDGE_OUTSIDE_TARGET_PHASE')],'external_bit')
  self.assertEqual(q['training_same_phase_rows'],1);self.assertEqual((phase(12),phase(13),phase(30),phase(31)),(1,2,2,3))
if __name__=='__main__':unittest.main()
