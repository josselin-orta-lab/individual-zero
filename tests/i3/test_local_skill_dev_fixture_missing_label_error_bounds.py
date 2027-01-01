import copy,itertools,unittest
from fractions import Fraction as F
from tools.i3_local_skill_dev_fixture import missing_label_error_bounds as M
def row(pair,occ,p='1/2',q='3/4',state=M.OBSERVED,label=True,family='external_bit'):
    return {'pair':pair,'occurrence':occ,'reference_p':p,'candidate_p':q,'label_state':state,'label':label,'label_family':family}
def bounds(rows,pairs):return M.bounds(rows,pairs,'external_bit')
class Completion(unittest.TestCase):
    def test_exact_observed(self):
        r=bounds([row('a','1')],['a'])
        self.assertEqual(r['hypothetical_full_equal_pair_mse_difference_interval'],['-3/16','-3/16'])
    def test_missing_is_interval_not_dry(self):
        r=bounds([row('a','1',state=M.MISSING,label=None)],['a'])
        self.assertEqual(r['hypothetical_full_equal_pair_mse_difference_interval'],['-3/16','5/16'])
        self.assertIsNone(r['observed_only_equal_pair_candidate_minus_reference_mse'])
    def test_undefined_excluded_not_zero(self):
        r=bounds([row('a','1',state=M.UNDEFINED,label=None)],['a','b'])
        self.assertEqual(r['hypothetical_full_equal_pair_mse_difference_interval'],[None,None])
        self.assertEqual(r['selected_pairs_without_defined_or_hypothetical_target'],1)
        self.assertEqual(r['pairs_without_selected_occurrences'],1)
    def test_unavailable_not_completed_distinct_from_undefined(self):
        r=bounds([row('a','1',state=M.UNAVAILABLE,label=None),row('b','1',state=M.UNDEFINED,label=None),row('c','1')],['a','b','c'])
        self.assertEqual(r['label_counts'][M.UNAVAILABLE],1)
        self.assertEqual(r['label_counts'][M.UNDEFINED],1)
        self.assertEqual(r['pairs_with_unavailable_noncompleted_targets'],1)
        self.assertEqual(r['pairs_with_undefined_targets'],1)
        self.assertEqual(r['selected_pairs_without_defined_or_hypothetical_target'],2)
        self.assertEqual(r['completion_pairs'],1)
        self.assertEqual(r['hypothetical_full_equal_pair_mse_difference_interval'],['-3/16','-3/16'])
    def test_equal_pair_not_equal_row(self):
        r=bounds([row('a','1'),row('a','2'),row('b','1',label=False)],['a','b','c'])
        self.assertEqual(r['observed_only_equal_pair_candidate_minus_reference_mse'],'1/16')
        self.assertEqual(r['completion_pairs'],2)
    def test_all_hypothetical_assignments_attain_extrema(self):
        rows=[row('a','1'),row('a','2',q='1/8',state=M.MISSING,label=None),row('b','1',state=M.MISSING,label=None)]
        result=bounds(rows,['a','b'])
        vals=[]
        for a,b in itertools.product((False,True),repeat=2):
            c=copy.deepcopy(rows)
            for x,y in zip(c[1:],(a,b)):x.update(label_state=M.OBSERVED,label=y)
            vals.append(F(bounds(c,['a','b'])['observed_only_equal_pair_candidate_minus_reference_mse']))
        self.assertEqual(result['hypothetical_full_equal_pair_mse_difference_interval'],[str(min(vals)),str(max(vals))])
    def test_no_selected(self):
        r=bounds([],['a']);self.assertEqual(r['selected_occurrences'],0);self.assertEqual(r['hypothetical_full_equal_pair_mse_difference_interval'],[None,None])
    def test_invalid_missing_bits(self):
        for state,y in ((M.MISSING,False),(M.UNDEFINED,True),(M.UNAVAILABLE,False),(M.OBSERVED,None),(M.OBSERVED,1)):
            with self.assertRaises(ValueError):bounds([row('a','1',state=state,label=y)],['a'])
    def test_wrong_roster_or_duplicate(self):
        for rows,pairs in (([row('x','1')],['a']),([row('a','1'),row('a','1')],['a']),([],['a','a'])):
            with self.assertRaises(ValueError):bounds(rows,pairs)
    def test_invalid_probability(self):
        for q in (True,'2/4','-1/8','9/8','nan','1/0','1'*129):
            with self.assertRaises((ValueError,TypeError)):bounds([row('a','1',q=q)],['a'])
    def test_no_mixed_label_family(self):
        with self.assertRaises(ValueError):bounds([row('a','1',family='personally_paid_bit')],['a'])
        with self.assertRaises(ValueError):M.bounds([],[],'unknown')
        self.assertEqual(M.bounds([row('a','1',family='personally_paid_bit')],['a'],'personally_paid_bit')['label_family'],'personally_paid_bit')
    def test_scope_no_activation(self):
        r=bounds([],[])
        self.assertEqual(r['scientific_verdict'],'NOT_ISSUED');self.assertEqual(r['activation'],'NOT_AUTHORIZED')
if __name__=='__main__':unittest.main()
