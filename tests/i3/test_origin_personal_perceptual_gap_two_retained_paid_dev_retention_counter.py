import unittest,itertools
from tools.i3_origin_personal_perceptual_gap_two_retained_paid_dev.retention_counter import *
class T(unittest.TestCase):
 def test_exact_finite_exhaustive(self):
  # Each of eight ticks is absent, paid dry, or paid wet.
  for seq in itertools.product((None,False,True),repeat=8):
   rows=[(t,w) for t,w in enumerate(seq) if w is not None];s=Counter()
   for t,w in rows:s=append_paid(s,t,w,True)
   self.assertEqual((s.total,s.agree),batch_oldest(rows))
   if rows:self.assertEqual(counts_without_latest_source(s,rows[-1][0]),batch_oldest(rows,True))
 def test_latest_edge_excluded(self):
  s=append_paid(append_paid(Counter(),2,True,True),4,True,True)
  self.assertEqual((s.total,s.agree),(1,1));self.assertEqual(counts_without_latest_source(s,4),(0,0))
  s=append_paid(s,5,False,True);self.assertEqual(counts_without_latest_source(s,5),(1,1))
 def test_bad_paid_and_chronology(self):
  s=append_paid(Counter(),1,False,True)
  for args in [(2,True,False),(1,False,True),(0,False,True),(True,True,True),(2,1,True),(MAX_TICK+1,False,True)]:
   with self.assertRaises(ValueError):append_paid(s,*args)
  with self.assertRaises(ValueError):counts_without_latest_source(s,0)
 def test_saturated(self):
  s=Counter(Stamp(2,True,True),None,2,MAX_EDGES,MAX_EDGES,True)
  with self.assertRaises(ValueError):append_paid(s,3,False,True)
  self.assertEqual(counts_without_latest_source(s,2),(MAX_EDGES-1,MAX_EDGES-1))
if __name__=='__main__':unittest.main()
