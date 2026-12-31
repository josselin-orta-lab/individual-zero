import copy,unittest
from tools.i3_origin_marginal_fresh_switch_agreement_dev.agreement_readout import row,reduce
def make(source=13,profile='low-to-high',pair='x',label=True,target=None,block='primary',zero=False):
    target=source+3 if target is None else target;issue=source+1
    stamps=[(source-2,False),(source,True)] if zero else [(source-9,True),(source-6,False),(source-3,False),(source,True)]
    slots=[[t-1,b] for t,b in stamps]+[None]*(8-len(stamps));s={'pulse':issue-1,'cursor':len(stamps),'latest':source-1,'slots':slots}
    q={'status':'MEASURED','used_p':.4,'baseline_p':.4,'raw_receipt':{'arrival_gap':target-source,'planned_moves':target-issue}}
    return row(s,issue,target,q,label,pair,block,profile,.4,.5)
class T(unittest.TestCase):
    def test_exact_post_primary(self):
        rr=[make(source=12,pair='a'),make(source=13,pair='b'),make(source=30,pair='c'),make(source=31,pair='d'),make(source=8,profile='low-to-high',pair='e',zero=True)]
        r=reduce(rr);self.assertEqual(r['overall_primary_descriptive_not_gate']['labels'],2);self.assertEqual(r['all_within_segment_gap3_secondary']['labels'],3)
        self.assertFalse(r['switch_cells_coverage_complete']);self.assertEqual(len(r['cells']),4)
    def test_no_hidden_in_prediction(self):
        a,b=make(profile='low-to-high',label=True),make(profile='high-to-low',label=False)
        self.assertEqual(a['prediction'],b['prediction']);self.assertEqual(a['full_agreement'],b['full_agreement'])
    def test_zero_support_included(self):
        r=reduce([make(zero=True)]);v=r['overall_primary_descriptive_not_gate']
        self.assertEqual(v['labels'],1);self.assertEqual(v['support_counts'],{0:1});self.assertEqual(v['equal_pair_mse']['agreement']['exact'],'1/4')
    def test_wrong_boundary_and_context_fail_closed(self):
        a=make();b=copy.deepcopy(a);b['same_segment']=False
        with self.assertRaises(ValueError):reduce([b])
        b=copy.deepcopy(a);b['post_switch_both']=False
        with self.assertRaises(ValueError):reduce([b])
        b=copy.deepcopy(a);b['phase']=3
        with self.assertRaises(ValueError):reduce([b])
        with self.assertRaises(ValueError):reduce([a,a])
    def test_empty_undefined_and_coverage_not_pooled(self):
        r=reduce([]);self.assertIsNone(r['overall_primary_descriptive_not_gate']['equal_pair_mse']['agreement']);self.assertFalse(r['switch_cells_coverage_complete'])
        rr=[make(source=13+j, pair=f'p{i}') for i in range(4) for j in range(4)]
        r=reduce(rr);self.assertTrue(r['overall_primary_descriptive_not_gate']['minimum_descriptive_coverage']);self.assertFalse(r['switch_cells_coverage_complete'])
    def test_all_four_switch_cells(self):
        rr=[make(source=13+j,pair=f'{block}/{profile}/p{i}',block=block,profile=profile) for block in ('primary','technical-repeat') for profile in ('low-to-high','high-to-low') for i in range(4) for j in range(4)]
        r=reduce(rr);self.assertTrue(r['switch_cells_coverage_complete']);self.assertEqual(r['overall_primary_descriptive_not_gate']['labels'],64)
if __name__=='__main__':unittest.main()
