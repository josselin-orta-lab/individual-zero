import unittest,copy
from tools.i3_origin_marginal_lag_agreement_dev.predictor import forecast

def snap(stamps,pulse=9):
 n=len(stamps);return {'pulse':pulse,'cursor':n%8,'latest':stamps[-1][0],'slots':[list(v) for v in stamps]+[None]*(8-n)}
class T(unittest.TestCase):
 def test_no_edge(self):
  x=forecast(snap([(1,True),(3,False)]),10,12);self.assertEqual((x['support'],x['q'],x['p']),(0,'1/2','1/2'))
 def test_agree(self):
  x=forecast(snap([(3,True),(8,True)]),10,14);self.assertEqual((x['gap'],x['support'],x['q'],x['p']),(5,1,'2/3','2/3'))
 def test_opposite(self):
  x=forecast(snap([(3,True),(8,False)]),10,14);self.assertEqual((x['gap'],x['support'],x['q'],x['p']),(5,1,'1/3','2/3'))
 def test_multiple_opposite(self):
  x=forecast(snap([(2,True),(5,False),(8,True)]),10,12);self.assertEqual((x['gap'],x['support'],x['q'],x['p']),(3,2,'1/4','1/4'))
 def test_wrap(self):
  ordered=[(i,bool(i%2)) for i in range(1,9)];normal=snap(ordered);wrapped=copy.deepcopy(normal);wrapped['slots']=normal['slots'][-3:]+normal['slots'][:-3];wrapped['cursor']=3;self.assertEqual(forecast(normal,10,12),forecast(wrapped,10,12))
 def test_reject_current(self):
  with self.assertRaises(ValueError):forecast(snap([(2,True),(9,False)]),10,12)
 def test_reject_wrong_cursor(self):
  z=snap([(2,True),(8,False)]);z['cursor']=0
  with self.assertRaises(ValueError):forecast(z,10,12)
 def test_reject_duplicate_and_hidden_inputs(self):
  with self.assertRaises(ValueError):forecast(snap([(8,True),(8,False)]),10,12)
  z=snap([(2,True),(8,False)]);z['regime']='lag3-high'
  with self.assertRaises(ValueError):forecast(z,10,12)
 def test_reject_horizon(self):
  z=snap([(2,True),(8,False)])
  for target in (10,9,49):
   with self.assertRaises(ValueError):forecast(z,10,target)
if __name__=='__main__':unittest.main()
