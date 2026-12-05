import unittest
from dataclasses import replace

from i3.lab.perception_frame_envelope import CommittedTick
from i3.lab.perception_frame_evidence import prepare, settle
from i3.lab.perception_site_candidate import first_opportunity, SiteOpportunity

def row(t,e=0,x=0,wet=False,neighbour=None):
    if e==0: return CommittedTick(t, f"{t:064x}", None)
    cells={(x,0):wet}
    if neighbour is not None: cells[(x-1,0)]=neighbour
    pending=prepare(epoch=e,tick_before=t-1,origin=(x,0),processed=True,encoded=cells)
    cost={k:{"requested":.5,"paid":.5,"unpaid":0} for k in ("energy","vigilance")}
    return CommittedTick(t,f"{t:064x}",settle(pending,committed_tick=t,decision_accounting=cost))

class FirstPerceivedSiteOpportunityTests(unittest.TestCase):
    def setUp(self):
        self.prefix=(row(1,1,0,True),row(2,2,1,False,False),row(3),row(4,3,2))
    def test_denial_changes_clock_not_epoch(self):
        self.assertEqual(first_opportunity(self.prefix),SiteOpportunity((0,0),4,3,2,1,2,False))
    def test_no_opportunity_before_leaving_visible_range(self):
        self.assertIsNone(first_opportunity(self.prefix[:3]))
    def test_divergent_suffix_cannot_change_selection(self):
        self.assertEqual(first_opportunity(self.prefix+(row(5,4,1),row(6,5,0,True))),
                         first_opportunity(self.prefix+(row(5,4,3,False),row(6,5,3))))
    def test_no_visibility_is_not_false(self):
        p=(row(1,1,0,True),row(2,2,1),row(3),row(4,3,2))
        self.assertTrue(first_opportunity(p).last_water)
    def test_neighbour_only_never_makes_site_eligible(self):
        self.assertIsNone(first_opportunity((row(1,1,0,True,True),row(2,2,1))))
    def test_gap_rejected(self):
        with self.assertRaises(ValueError): first_opportunity(self.prefix[:2]+self.prefix[3:])
    def test_boolean_tick_is_not_a_valid_commit(self):
        first = self.prefix[0]
        malformed = replace(first, frame=replace(first.frame, committed_tick=True))
        with self.assertRaises(ValueError):
            first_opportunity((malformed,))

    def test_bad_epoch_rejected(self):
        with self.assertRaises(ValueError): first_opportunity(self.prefix[:3]+(row(4,4,2),))

if __name__=="__main__": unittest.main()
