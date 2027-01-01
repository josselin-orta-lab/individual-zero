import itertools,unittest
from fractions import Fraction as F
from tools.i3_origin_personal_perceptual_gap_two_retained_paid_dev.retention_counter import Counter,append_paid,batch_oldest,MAX_TICK,MAX_EDGES,Stamp
from tools.i3_origin_personal_perceptual_gap_two_retained_paid_dev.retention_estimator import estimate
class T(unittest.TestCase):
 def test_exact_finite_sequences(self):
  for seq in itertools.product((None,False,True),repeat=8):
   rows=[(t,w) for t,w in enumerate(seq) if w is not None]
   if not rows:continue
   s=Counter()
   for t,w in rows:s=append_paid(s,t,w,True)
   a,b=batch_oldest(rows,True);v=estimate(s,rows[-1][0]);self.assertEqual((v.disjoint_edges,v.agreeing_edges),(a,b))
   q=F(b+1,a+2)
   self.assertEqual(v.wet_probability,None if a<2 else q if rows[-1][1] else 1-q)
 def test_latest_source_never_becomes_training_edge(self):
  s=Counter();rows=[(0,False),(1,True),(2,False),(3,True),(4,True),(6,False)]
  for t,w in rows:s=append_paid(s,t,w,True)
  v=estimate(s,6);self.assertEqual((v.disjoint_edges,v.agreeing_edges,v.wet_probability),(2,2,F(1,4)))
 def test_prior_paid_support_only(self):
  s=Counter()
  for t in (1,3,5):s=append_paid(s,t,True,True)
  v=estimate(s,5);self.assertEqual(v.status,'INSUFFICIENT_PRIOR_PAID_DISJOINT_EDGES');self.assertIsNone(v.wet_probability)
 def test_invalidation(self):
  with self.assertRaises(ValueError):estimate(Counter(),0)
  s=append_paid(Counter(),0,True,True)
  for t in (False,1,-1,MAX_TICK+1):
   with self.assertRaises(ValueError):estimate(s,t)
  with self.assertRaises(ValueError):append_paid(s,2,False,False)
 def test_saturated_summary_query_does_not_wrap(self):
  s=Counter(Stamp(2,True,True),None,2,MAX_EDGES,MAX_EDGES,True)
  self.assertEqual(estimate(s,2).wet_probability,F(MAX_EDGES,MAX_EDGES+1))
  with self.assertRaises(ValueError):append_paid(s,4,True,True)
if __name__=='__main__':unittest.main()
