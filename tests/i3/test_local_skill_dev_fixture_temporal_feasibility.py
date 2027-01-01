import unittest
from tools.i3_local_skill_dev_fixture.temporal_feasibility import *
class Test(unittest.TestCase):
    def reference(self,lo,hi,omit):
        used=set();count=0
        for t in range(lo,hi+1):
            if t==omit or t-2==omit or t-2<lo or t in used or t-2 in used:continue
            used.update((t,t-2));count+=1
        return count
    def test_exact_parity_vs_greedy(self):
        for lo in range(8):
            for hi in range(lo-1,24):
                for omit in (None,*range(lo,hi+1)):
                    self.assertEqual(edge_bound(lo,hi,omit),self.reference(lo,hi,omit))
    def test_source_exclusion_and_strict_boundary(self):
        self.assertEqual(query_bound(0,24,25),{'latest_source_bound':12,'generous_issue_bound':12})
        self.assertLessEqual(query_bound(0,10,20)['latest_source_bound'],query_bound(0,10,20)['generous_issue_bound'])
        with self.assertRaises(ValueError):query_bound(0,10,10)
    def test_impossible_24_tick_segment(self):
        x=opportunities(48,(Segment(0,24),Segment(24,48)),12)
        self.assertTrue(all(z['within_segment_upper_eligible_slots']==0 for z in x['segments']))
    def test_late_segment_possible_not_guaranteed(self):
        x=opportunities(72,(Segment(0,36),Segment(36,72)),12)
        self.assertEqual([z['first_within_segment_slot'] for z in x['segments']],[25,61])
        self.assertTrue(all(z['within_segment_upper_eligible_slots']==10 for z in x['segments']))
    def test_invalid(self):
        for seg in ((Segment(0,23),Segment(24,48)),(Segment(0,25),Segment(24,48)),(Segment(0,47),)):
            with self.assertRaises(ValueError):opportunities(48,seg,12)
if __name__=='__main__':unittest.main()
