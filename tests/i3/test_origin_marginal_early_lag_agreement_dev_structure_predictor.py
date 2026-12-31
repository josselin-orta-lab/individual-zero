import copy,itertools,json,os,pathlib,unittest
from tools.i3_origin_marginal_early_lag_agreement_dev import schedule_structures as D
from tools.i3_origin_marginal_early_lag_agreement_dev.predictor import forecast
from tools.i3_origin_marginal_lag_three_dev.schedule_structures import design as old25
from tools.i3_origin_marginal_lag_agreement_dev.schedule_structures import design as old26

def ring(rows,issue):
    slots=[None]*8
    for i,(t,b) in enumerate(rows):slots[i]=[t-1,b]
    return {'pulse':issue-1,'cursor':len(rows)%8,'latest':rows[-1][0]-1,'slots':slots}
class Structure(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a,cls.b=old25(),old26();cls.p=D.build(cls.a,cls.b)
    def test_exact_pools(self):
        for n,r in itertools.product((12,18),(0,1)):
            for a,b in D.templates(n,r):
                self.assertEqual(len(a),n);self.assertEqual(sum(a),n//2);self.assertEqual(sum(b),n//2)
                self.assertEqual(a[:3],b[:3]);self.assertEqual(a[-3:],b[-3:])
                self.assertEqual(D.agreement(a,1),D.agreement(b,1));self.assertEqual(D.agreement(a,2),D.agreement(b,2))
                self.assertEqual((D.agreement(a,3),D.agreement(b,3)),D.contrast(n,r))
    def test_deterministic_exact(self):
        self.assertEqual(D.verify(self.p,self.a,self.b)['profiles'],64)
        self.assertEqual(D.h(D.canon(self.p)),'0b6fc002d264217968169068a9411aad34c578573c3032fb9b3d9de3c6ea34d3')
    def test_exclusion_and_uniformity(self):
        prior=D.prior_roster(self.a,self.b);all_=[]
        for c in self.p['cells']:
            v=list(c['origin_profiles'].values());all_+=list(map(tuple,v))
            for s,e in ((0,12),(12,30),(30,48)):
                self.assertEqual({sum(x[s:e]) for x in v},{(e-s)//2})
                self.assertEqual(len({(D.agreement(x[s:e],1),D.agreement(x[s:e],2)) for x in v}),1)
                self.assertEqual(sum(c['alternative_capture_bits'][s:e]),e-s if c['alternative']=='persistent-alternative' else (e-s)//2)
            for x in v:self.assertEqual(sum(x),24)
        self.assertEqual(len(set(all_)),64);self.assertFalse(set(all_)&prior)
    def test_tamper(self):
        p=copy.deepcopy(self.p);p['cells'][0]['origin_profiles']['steady-low'][0]^=1
        with self.assertRaises(ValueError):D.verify(p,self.a,self.b)
    def test_boundary(self):
        self.assertEqual([D.phase(i) for i in [1,12,13,30,31,48]],[1,1,2,2,3,3])
        for i in [0,49,True]:
            with self.assertRaises(ValueError):D.phase(i)
class Predictor(unittest.TestCase):
    def test_none(self):
        x=forecast(ring([(1,True),(3,False)],4),4,8)
        self.assertEqual((x['support'],x['p']),(0,'1/2'))
    def test_one(self):
        x=forecast(ring([(1,True),(4,True)],5),5,7)
        self.assertEqual((x['edge_ids'],x['p']),([[1,4]],'2/3'))
    def test_newest_two(self):
        x=forecast(ring([(i, i%2==0) for i in range(1,9)],9),9,11)
        self.assertEqual((x['edge_ids'],x['support'],x['agreements'],x['p']),([[4,7],[5,8]],2,0,'1/4'))
        self.assertEqual(x['full_support'],5)
    def test_disjoint_reuse(self):
        x=forecast(ring([(1,True),(4,False),(7,False),(10,True)],11),11,13)
        self.assertEqual((x['edge_ids'],x['p']),([[1,4],[7,10]],'1/4'))
    def test_wrap_and_sparse(self):
        rows=[(i,i%2==0) for i in [2,3,6,9,10,12,13,16]]
        s=ring(rows,17);s['slots']=s['slots'][3:]+s['slots'][:3];s['cursor']=5
        a=forecast(s,17,19);b=forecast(ring(rows,17),17,19)
        self.assertEqual(a,b);self.assertEqual(len(set(sum(a['edge_ids'],[]))),2*a['support'])
    def test_reject_bad_prior(self):
        for mutation in ('pulse','cursor','latest','unexpected'):
            s=ring([(1,True),(4,True)],5);s[mutation]=99
            with self.assertRaises(ValueError):forecast(s,5,7)
if __name__=='__main__':unittest.main()
