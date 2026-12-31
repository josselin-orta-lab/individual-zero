"""Synthetic schedule and target-boundary checks, no native or candidate launch."""
import unittest
from tools.i3_origin_marginal_early_regime_switch_dev.schedule import *
class RegimeSchedule(unittest.TestCase):
 def test_both_directions_and_steady_controls(self):
  for seed in (1,2,3):
   for pattern,counts in ORIGIN_WET_COUNTS.items():
    for rep in range(REPLICATES):
     s=stock(seed,'origin',rep,pattern);a=stock(seed,'alternative',rep,pattern)
     self.assertEqual(len(s),49);self.assertEqual(tuple(sum(s[j:j+12]) for j in (1,13,25,37)),counts)
     self.assertEqual(tuple(sum(a[j:j+12]) for j in (1,13,25,37)),(6,6,6,6))
     self.assertEqual(s[0],int(rep==0));self.assertEqual(a[0],int(rep==1))
 def test_capture_boundary_and_planned_crossing(self):
  self.assertEqual(target_phase(11,13),('pre-switch-window',False))
  self.assertEqual(target_phase(12,14),('early-post-window',True))
  self.assertEqual(target_phase(14,16),('early-post-window',False))
  self.assertEqual(target_phase(23,25),('early-post-window',False))
  self.assertEqual(target_phase(24,26),('mid-post-window',False))
  self.assertEqual(target_phase(35,37),('mid-post-window',False))
  self.assertEqual(target_phase(36,38),('late-post-window',False))
  self.assertEqual(external_target_rate('low-to-high-early',13),.25);self.assertEqual(external_target_rate('low-to-high-early',14),.75)
  self.assertEqual(external_target_rate('high-to-low-early',13),.75);self.assertEqual(external_target_rate('high-to-low-early',14),.25)
 def test_invalid_context_fails_closed(self):
  for t,a in ((0,2),(4,4),(24,49),(True,2)):
   with self.assertRaises(ValueError):target_phase(t,a)
  with self.assertRaises(ValueError):external_target_rate('steady-low',1)
  with self.assertRaises(ValueError):stock(1,'origin',2,'steady-low')
  with self.assertRaises(ValueError):stock(1,'origin',0,'unknown')
 def test_fresh_namespace_derivation_synthetic_labels_only(self):
  c=[coordinate('synthetic-only',r) for r in ('world-seed','life-seed','genome-seed','arm-index')]
  self.assertEqual(len(set(c)),4);self.assertTrue(all(x.bit_length()==256 for x in c))
if __name__=='__main__':unittest.main()
