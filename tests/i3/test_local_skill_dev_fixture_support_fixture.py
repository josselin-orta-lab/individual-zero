import unittest
from itertools import product
from fractions import Fraction as F
from tools.i3_local_skill_dev_fixture.support_fixture import parity_counts,support_prob
class Test(unittest.TestCase):
    def test_extremes(self):
        for ticks in range(25):
            actual=ticks//2-(1 if ticks%4==2 else 0)
            for required in range(0,14):
                self.assertEqual(support_prob(ticks,F(1),required),int(actual>=required))
                self.assertEqual(support_prob(ticks,F(0),required),int(required==0))
    def test_parity_exhaustive(self):
        for n in range(7):
            expected={}
            for flags in product((False,True),repeat=n):
                used=set();count=0
                for i in range(1,n):
                    if flags[i] and flags[i-1] and i-1 not in used:used.update((i-1,i));count+=1
                expected[count]=expected.get(count,F(0))+F(1,2**n)
            self.assertEqual({k:v for k,v in parity_counts(n,F(1,2)).items() if v},expected)
    def test_monotonic_required(self):
        self.assertGreaterEqual(support_prob(47,F(1,2),8),support_prob(47,F(1,2),12))
    def test_invalid(self):
        with self.assertRaises(ValueError):support_prob(True,F(1,2),8)
        with self.assertRaises(ValueError):support_prob(24,.5,8)
if __name__=='__main__':unittest.main()
