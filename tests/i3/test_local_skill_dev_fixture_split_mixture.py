import unittest
from fractions import Fraction as F
from itertools import product
from tools.i3_local_skill_dev_fixture.split_mixture import split_ratio,refusal,synthetic_probability
from tools.i3_local_skill_dev_fixture.compatibility import marginal
class Test(unittest.TestCase):
    def test_refusal_without_support(self):self.assertIsNone(split_ratio((True,)*5))
    def test_single_split_exact(self):
        x=(True,)*3+(False,)*3
        self.assertEqual(split_ratio(x),marginal(3,3)*marginal(3,0)/marginal(6,3))
    def test_all_same_not_pool_permission(self):self.assertEqual(refusal((True,)*12),'NO_STRONG_CONTRADICTION_NOT_PERMISSION_TO_POOL')
    def test_reversal(self):self.assertEqual(refusal((True,)*6+(False,)*6),'LOCAL_SPLIT_COMPATIBILITY_CONTRADICTION_REFUSE_POOLING')
    def test_complement_order_symmetry(self):
        for bits in product((False,True),repeat=8):
            self.assertEqual(split_ratio(bits),split_ratio(tuple(not v for v in bits)))
            self.assertEqual(split_ratio(bits),split_ratio(bits[::-1]))
    def test_probability_math(self):
        self.assertEqual(synthetic_probability(12,6,F(1),F(1)),0)
        self.assertEqual(synthetic_probability(12,6,F(0),F(1)),1)
        self.assertGreater(synthetic_probability(12,6,F(1,4),F(3,4)),synthetic_probability(12,6,F(1,2),F(1,2)))
    def test_invalid(self):
        for b in [(1,),[True],(True,)*13]:
            with self.assertRaises(ValueError):split_ratio(b)
if __name__=='__main__':unittest.main()
