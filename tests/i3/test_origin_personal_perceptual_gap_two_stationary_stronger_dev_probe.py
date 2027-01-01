import unittest
from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev.lag2_probe import estimate,summary
def fixture(slots,source=10,issue=12,gap=2):
    arr=[list(s) for s in slots];arr += [None]*(8-len(arr));latest=max(s[0] for s in slots)
    z={'issue_tick':issue,'source_paid_capture':source,'gap':gap}
    r={'support':len(slots),'wet':sum(s[1] for s in slots),'elapsed_gap':issue-1-latest,'arrival_gap':gap+1,'beta11_p':(sum(s[1] for s in slots)+1)/(len(slots)+2)}
    s={'cursor':len(slots)%8,'latest':latest,'pulse':issue-1,'slots':arr};return z,s,r
class Test(unittest.TestCase):
    def test_persistence(self):
        z,s,r=fixture([(0,True),(2,True),(4,False),(6,False),(9,True)])
        v=estimate(z,s,r);self.assertEqual(v['conditional'],'3/4');self.assertEqual(v['selected_edges'],[[4,6,True],[0,2,True]])
    def test_inversion_and_wet_to_dry(self):
        z,s,r=fixture([(0,True),(2,False),(4,False),(6,True),(9,False)])
        self.assertEqual(estimate(z,s,r)['conditional'],'3/4')
    def test_exclude_source_and_shared_vertices(self):
        z,s,r=fixture([(1,True),(3,True),(5,True),(7,False),(9,True)])
        v=estimate(z,s,r);self.assertEqual(v['selected_edges'],[[5,7,False],[1,3,True]])
        z,s,r=fixture([(3,True),(5,False),(7,True),(9,True)])
        v=estimate(z,s,r);self.assertEqual(v['support'],1);self.assertIsNone(v['conditional'])
    def test_refusal_other_gap(self):
        z,s,r=fixture([(0,True),(2,True),(4,False),(6,False),(9,True)],gap=3)
        self.assertEqual(estimate(z,s,r)['refusal'],'TARGET_NOT_GAP2')
    def test_unpaid_future_and_receipt_rejected(self):
        z,s,r=fixture([(0,True),(2,True),(4,False),(6,False),(9,True)])
        s['slots'][5]=[12,True]
        with self.assertRaises(ValueError):estimate(z,s,r)
        z,s,r=fixture([(0,True),(2,True),(4,False),(6,False),(9,True)]);r['wet']=0
        with self.assertRaises(ValueError):estimate(z,s,r)
    def test_labels_separate(self):
        z={'conditional':'3/4','native':'1/2','external_bit':True,'personal_bit':False,'pair':'a'}
        self.assertEqual(summary([z],'external_bit')['equal_pair_mse']['conditional']['exact'],'1/16')
        self.assertEqual(summary([z],'personal_bit')['equal_pair_mse']['conditional']['exact'],'9/16')
if __name__=='__main__':unittest.main()
