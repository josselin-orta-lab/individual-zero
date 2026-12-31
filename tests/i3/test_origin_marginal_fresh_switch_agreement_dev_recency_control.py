import itertools,unittest
from tools.i3_origin_marginal_fresh_switch_agreement_dev.predictor import forecast,oldest_control
from tools.i3_origin_marginal_fresh_switch_agreement_dev.agreement_readout import row,reduce
def snap(times,bits,issue):
    return {'pulse':issue-1,'cursor':len(times)%8,'latest':times[-1]-1,'slots':[[t-1,b] for t,b in zip(times,bits)]+[None]*(8-len(times))}
class T(unittest.TestCase):
    def test_equal_support_for_sparse_chains(self):
        for size in range(2,9):
            for times in itertools.combinations(range(1,10),size):
                issue=times[-1]+1;s=snap(times,[i%2==0 for i in times],issue)
                for gap in (2,3,4,5,6):
                    a,b=forecast(s,issue,times[-1]+gap),oldest_control(s,issue,times[-1]+gap)
                    self.assertEqual(a['support'],b['support'])
                    for w in (a,b):self.assertEqual(len(set(sum(w['edge_ids'],[]))),2*w['support'])
    def test_opposing_sign_same_support(self):
        s=snap(list(range(1,9)),[True,True,False,True,True,False,False,False],9)
        a,b=forecast(s,9,11),oldest_control(s,9,11)
        self.assertEqual(a['edge_ids'],[[4,7],[5,8]]);self.assertEqual(b['edge_ids'],[[1,4],[2,5]])
        self.assertEqual((a['p'],b['p']),('3/4','1/4'));self.assertEqual(a['support'],b['support'])
    def test_secondary_same_label(self):
        s=snap(list(range(13,21)),[True,True,False,True,True,False,False,False],21)
        q={'status':'MEASURED','used_p':.4,'baseline_p':.4,'raw_receipt':{'arrival_gap':3,'planned_moves':2}}
        r=row(s,21,23,q,True,'pair','primary','low-to-high',.4,.5)
        v=reduce([r])['overall_primary_descriptive_not_gate']
        self.assertEqual(v['labels'],1);self.assertEqual(v['equal_pair_mse']['agreement']['exact'],'1/16')
        self.assertEqual(v['equal_pair_mse']['oldest_disjoint']['exact'],'9/16')
        r['oldest_prediction']['support']=1
        with self.assertRaises(ValueError):reduce([r])
if __name__=='__main__':unittest.main()
