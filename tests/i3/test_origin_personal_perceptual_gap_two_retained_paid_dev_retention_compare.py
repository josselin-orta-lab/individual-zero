import unittest
from fractions import Fraction as F
from tools.i3_origin_personal_perceptual_gap_two_retained_paid_dev.retention_compare import compare

def row(pair,t,external=True,personal=True,retained=F(3,4),recent=F(1,2),block='primary',profile='stable-high'):
    return dict(pair=pair,block=block,profile=profile,issue_tick=t,external_bit=external,personal_bit=personal,retained=retained,recent=recent,native=F(1,2))
class T(unittest.TestCase):
 def cell(self,rows):return compare(rows)['cells'][2]
 def test_common_and_retained_only_denominators(self):
    c=self.cell([row('a',1),row('a',2,personal=None,recent=None),row('b',1,external=None,personal=False,retained=None,recent=None)])
    a=c['external_bit'];p=c['personal_bit'];self.assertEqual((a['issued'],a['label_available'],a['retained_only_with_label'],a['common_support']['rows']),(3,2,1,1));self.assertEqual((p['label_unavailable'],p['retained_abstained_with_label'],p['recent_abstained_with_label']),(1,1,1))
 def test_equal_pair_not_equal_rows(self):
    r=[row('a',1,retained=F(1),recent=F(1,2)),row('a',2,retained=F(1),recent=F(1,2)),row('b',1,retained=F(0),recent=F(1,2))]
    self.assertEqual(self.cell(r)['external_bit']['common_support']['equal_pair_mse']['retained'],'1/2')
 def test_unavailable_is_not_dry(self):
    c=self.cell([row('a',1,external=None,personal=None)]);self.assertEqual(c['external_bit']['retained_support']['equal_pair_mse']['retained'],None)
 def test_missing_support_cannot_be_zero_score(self):
    c=self.cell([row('a',1,retained=None,recent=None)]);self.assertEqual(c['external_bit']['label_available'],1);self.assertEqual(c['external_bit']['common_support']['rows'],0)
 def test_reject_duplicate_move_scope_and_invalid_value(self):
    a=row('a',1)
    for r in ([a,a],[a,row('a',2,profile='stable-low')],[row('a',1,retained=None)],[row('a',1,external=1)],[row('a',1,retained=0.75)],[a|{'future_world':True}]):
      with self.assertRaises(ValueError):compare(r)
 def test_every_stratum_even_empty(self):
    v=compare([]);self.assertEqual(len(v['cells']),10);self.assertTrue(all(c['personal_bit']['common_support']['rows']==0 for c in v['cells']));self.assertEqual(v['activation'],'NOT_AUTHORIZED')
if __name__=='__main__':unittest.main()
