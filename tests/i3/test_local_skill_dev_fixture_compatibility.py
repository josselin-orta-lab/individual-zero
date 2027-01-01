import unittest
from fractions import Fraction as F
from tools.i3_local_skill_dev_fixture.compatibility import witness,marginal,synthetic_probability,from_count
class Test(unittest.TestCase):
    def test_exact_marginal(self):
        self.assertEqual(marginal(6,0),F(1,7));self.assertEqual(marginal(6,3),F(1,140))
    def test_insufficient(self):
        self.assertIsNone(witness((True,)*5,(False,)*6).separate_over_shared)
    def test_no_permission_to_pool(self):
        self.assertEqual(witness((True,)*6,(True,)*6).status,'NO_STRONG_CONTRADICTION_NOT_PERMISSION_TO_POOL')
    def test_opposed(self):
        self.assertEqual(witness((True,)*6,(False,)*6).status,'LOCAL_COMPATIBILITY_CONTRADICTION_REFUSE_POOLING')
    def test_symmetry(self):
        for a in range(7):
            for b in range(7):
                x=witness(from_count(a),from_count(b))
                self.assertEqual(x,witness(from_count(b),from_count(a)))
                self.assertEqual(x,witness(from_count(6-a),from_count(6-b)))
    def test_invalid(self):
        for a,b in [([True],()),((1,),()),((True,)*7,()),((),(None,))]:
            with self.assertRaises(ValueError):witness(a,b)
    def test_mathematical_fixture(self):
        self.assertEqual(synthetic_probability(F(0),F(0)),0)
        self.assertEqual(synthetic_probability(F(0),F(1)),1)
        self.assertGreater(synthetic_probability(F(1,4),F(3,4)),synthetic_probability(F(1,2),F(1,2)))
if __name__=='__main__':unittest.main()
