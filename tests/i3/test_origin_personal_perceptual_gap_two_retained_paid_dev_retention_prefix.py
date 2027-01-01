import unittest,itertools
from tools.i3_origin_personal_perceptual_gap_two_retained_paid_dev.retention_prefix import *
def receipt(status,bit):
    z=dict.fromkeys(KEYS,0);a={**z,'cycles':1,'memory_items':5} if status=='STAMP_STORED' else z.copy();return {'status':status,'visible_bit':bit,'work_before':z,'work_after':a}
def witness(s,t,bit,status=None):
    status=status or ('STAMP_STORED' if bit is not None else 'NO_VISIBLE_OBSERVATION');slots=list(s.slots);cur=s.cursor;last=s.count.latest
    if status=='STAMP_STORED':slots[cur]=(t,bit);cur=(cur+1)%8;last=t
    return receipt(status,bit),{'pulse':t,'latest':last,'cursor':cur,'slots':[None if x is None else list(x) for x in slots]}
class T(unittest.TestCase):
 def test_exact_prefix_with_wrap_and_unpaid(self):
    s=Prefix()
    for t in range(24):
        v=None if t in (3,8,23) else t%2==0
        r,z=witness(s,t,v);s=consume(s,t,r,z)
    self.assertEqual(len([x for x in s.slots if x is not None]),8);self.assertEqual(s.count.latest,22)
    v=query(s,22,23,2);self.assertEqual(v.status,'DETACHED_FIXED_ADD_ONE_ESTIMATE')
 def test_unfunded_false_not_a_dry_stamp(self):
    s=Prefix();r,z=witness(s,0,False,'STAMP_UNFUNDED');s=consume(s,0,r,z);self.assertIsNone(s.count.latest)
    r,z=witness(s,1,False);s=consume(s,1,r,z);self.assertEqual(s.count.latest,1);self.assertIs(s.count.odd.wet,False)
 def test_reject_gap_duplicate_and_forged_snapshot(self):
    s=Prefix();r,z=witness(s,0,True);s=consume(s,0,r,z)
    for t in (0,2,True):
       with self.assertRaises(ValueError):consume(s,t,r,z)
    r,z=witness(s,1,None);z['slots'][1]=[1,False]
    with self.assertRaises(ValueError):consume(s,1,r,z)
 def test_reject_wrong_work_unknown_and_label(self):
    s=Prefix();r,z=witness(s,0,True);r['work_after']['memory_items']=4
    with self.assertRaises(ValueError):consume(s,0,r,z)
    r,z=witness(s,0,None);r['status']='UNRECOGNIZED'
    with self.assertRaises(ValueError):consume(s,0,r,z)
    r,z=witness(s,0,None);r['future_label']=True
    with self.assertRaises(ValueError):consume(s,0,r,z)
 def test_reject_query_wrong_source_or_gap(self):
    s=Prefix();r,z=witness(s,0,True);s=consume(s,0,r,z)
    r,z=witness(s,1,None);s=consume(s,1,r,z)
    for a,b,c in [(0,2,2),(1,1,2),(0,1,3),(False,1,2)]:
        with self.assertRaises(ValueError):query(s,a,b,c)
    self.assertIsNone(query(s,0,1,2).wet_probability)
if __name__=='__main__':unittest.main()
