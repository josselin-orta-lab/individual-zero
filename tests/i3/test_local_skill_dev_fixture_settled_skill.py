import unittest
from fractions import Fraction as F
from tools.i3_local_skill_dev_fixture.settled_skill import *
class Test(unittest.TestCase):
    def test_strict_paid_occurrence(self):
        s=State()
        with self.assertRaises(ValueError):issue(s,0,'0:1',1,F(3,4),False)
        s=issue(s,0,'0:1',1,F(3,4),True)
        for t,k,p in [(1,'b',True),(1,'0:1',False),(2,'0:1',True)]:
            with self.assertRaises(ValueError):settle(s,t,k,True,p)
        self.assertEqual(settle(s,1,'0:1',True,True).recent,(F(-3,16),))
    def test_distinct_target(self):
        s=issue(State(),0,'0:2',2,F(1,2),True)
        with self.assertRaises(ValueError):issue(s,1,'1:2',2,F(1,2),True)
    def test_expiry_no_label(self):
        s=issue(State(),1,'1:3',3,F(1,2),True)
        with self.assertRaises(ValueError):tick(s,4)
        s=tick(s,4,('1:3',));self.assertEqual((s.pending,s.recent),((),()))
        with self.assertRaises(ValueError):settle(s,5,'1:3',False,True)
    def test_negative_skill_refusal(self):
        s=State()
        for i in range(4):s=settle(issue(s,2*i, f'{2*i}:{2*i+1}',2*i+1,F(3,4),True),2*i+1,f'{2*i}:{2*i+1}',False,True)
        self.assertEqual(witness(s),'NO_RECENT_LOCAL_SKILL_VS_CONSTANT_REFUSE')
    def test_constant_tie_refusal(self):
        s=State()
        for i in range(4):s=settle(issue(s,2*i,f'{2*i}:{2*i+1}',2*i+1,F(1,2),True),2*i+1,f'{2*i}:{2*i+1}',bool(i%2),True)
        self.assertEqual(witness(s),'NO_RECENT_LOCAL_SKILL_VS_CONSTANT_REFUSE')
    def test_support_not_activation(self):
        s=State()
        self.assertEqual(witness(s),'INSUFFICIENT_PERSONALLY_SETTLED_DISTINCT_TARGETS_REFUSE')
        for i in range(5):s=settle(issue(s,2*i,f'{2*i}:{2*i+1}',2*i+1,F(3,4),True),2*i+1,f'{2*i}:{2*i+1}',True,True)
        self.assertEqual(len(s.recent),4)
        self.assertEqual(witness(s),'RECENT_LOCAL_SCORE_BETTER_NOT_PERMISSION_TO_ACTIVATE')
    def test_token_cannot_be_reused(self):
        s=settle(issue(State(),0,'0:1',1,F(1,2),True),1,'0:1',False,True)
        with self.assertRaises(ValueError):issue(s,2,'0:1',3,F(1,2),True)
    def test_older_missing_must_be_explicit(self):
        s=issue(issue(State(),0,'0:2',2,F(1,2),True),1,'1:3',3,F(1,2),True)
        with self.assertRaises(ValueError):settle(s,3,'1:3',False,True)
        self.assertEqual(settle(s,3,'1:3',False,True,('0:2',)).recent,(F(0),))
    def test_no_replay(self):
        s=settle(issue(State(),0,'0:1',1,F(1,2),True),1,'0:1',False,True)
        with self.assertRaises(ValueError):settle(s,1,'0:1',False,True)
if __name__=='__main__':unittest.main()
