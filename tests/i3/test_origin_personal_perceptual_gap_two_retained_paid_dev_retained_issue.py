import unittest
from fractions import Fraction as F
from tools.i3_origin_personal_perceptual_gap_two_retained_paid_dev.retention_prefix import Prefix,consume,KEYS
from tools.i3_origin_personal_perceptual_gap_two_retained_paid_dev.retained_readout import issue_predictions

def fixture():
    s=Prefix();snap=None
    for t in range(11):
        paid=t<10;bit=t%2==0 if paid else None;z=dict.fromkeys(KEYS,0);a={**z,'cycles':1,'memory_items':5} if paid else z.copy();st={'status':'STAMP_STORED' if paid else 'NO_VISIBLE_OBSERVATION','visible_bit':bit,'work_before':z,'work_after':a}
        slots=list(s.slots);cur=s.cursor;last=s.count.latest
        if paid:slots[cur]=(t,bit);cur=(cur+1)%8;last=t
        snap={'pulse':t,'latest':last,'cursor':cur,'slots':[None if x is None else list(x) for x in slots]};s=consume(s,t,st,snap)
    q={'issue_tick':11,'source_paid_capture':10,'gap':2};receipt={'support':8,'wet':4,'elapsed_gap':1,'arrival_gap':3,'beta11_p':.5}
    return s,q,snap,receipt
class T(unittest.TestCase):
 def test_common_and_retained_estimate_fixed(self):
    s,q,slots,r=fixture();v,p,n,a,status=issue_predictions(s,q,slots,r)
    self.assertEqual((n,a),(4,4));self.assertEqual(F(v['conditional']),F(1,4));self.assertEqual(p,F(1,6));self.assertEqual(status,'DETACHED_FIXED_ADD_ONE_ESTIMATE')
 def test_foreign_label_or_world_rejected_at_estimator_boundary(self):
    s,q,slots,r=fixture()
    for key in ('personal_bit','external_bit','world','profile','squared_error'):
        with self.assertRaises(ValueError):issue_predictions(s,q|{key:True},slots,r)
 def test_non_target_refusal_and_bad_receipt(self):
    s,q,slots,r=fixture();v,p,n,a,status=issue_predictions(s,q|{'gap':3},slots,r|{'arrival_gap':4});self.assertIsNone(p);self.assertIsNone(v['conditional']);self.assertEqual(status,'TARGET_NOT_GAP2')
    with self.assertRaises(ValueError):issue_predictions(s,q,slots,r|{'wet':7})
if __name__=='__main__':unittest.main()
