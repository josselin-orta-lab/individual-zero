import collections,itertools,unittest
from tools.i3_origin_marginal_fresh_switch_agreement_dev import schedule_structures as D
class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.p=D.design()
    def test_exact_reproducibility(self):
        self.assertEqual(D.h(D.canon(self.p)),'ad5792e727023e7e239aaed769ffdd141d0a667e4efc55fd52e13c908e9101c7')
        self.assertEqual(self.p,D.build(D.old25(),D.old26(),D.early.design(),D.old28.design()))
    def test_only_switches_and_coverage(self):
        by=collections.Counter();strata=collections.Counter()
        for c in self.p['cells']:
            self.assertEqual(set(c['origin_profiles']),set(D.PROFILES))
            for p in c['origin_profiles']:by[c['block'],p]+=1;strata[c['block'],c['root'],c['alternative'],p]+=1
        self.assertEqual(len(by),4);self.assertEqual(set(by.values()),{16});self.assertEqual(len(strata),16);self.assertEqual(set(strata.values()),{4})
    def test_balanced_replicate_offsets(self):
        g=collections.defaultdict(list)
        for c in self.p['cells']:g[c['block'],c['root'],c['alternative']].append(c)
        self.assertEqual(len(g),8)
        for rows in g.values():
            self.assertEqual(sorted(c['replicate'] for c in rows),[0,1,2,3]);self.assertEqual(sorted(c['contrast_offset'] for c in rows),[0,0,1,1])
    def test_prior_full_pattern_exclusions_and_structure(self):
        old=D.prior_roster(D.old25(),D.old26(),D.early.design(),D.old28.design());all_=[]
        for c in self.p['cells']:
            lo,hi=c['origin_profiles']['low-to-high'],c['origin_profiles']['high-to-low'];all_ += [tuple(lo),tuple(hi)];rep=c['contrast_offset']
            for j,(a,b) in enumerate(((0,12),(12,30),(30,48))):
                x,y=lo[a:b],hi[a:b];self.assertEqual(sum(x),sum(y));self.assertEqual(sum(x),(b-a)//2)
                self.assertEqual((x[:3],x[-3:]),(y[:3],y[-3:]));self.assertEqual((D.agreement(x,1),D.agreement(x,2)),(D.agreement(y,1),D.agreement(y,2)))
                l,h=D.early.contrast(b-a,rep)
                self.assertEqual((D.agreement(x,3),D.agreement(y,3)),(l,h) if j==0 else (h,l))
            for boundary in (12,30):
                for lag in (1,2,3):
                    self.assertEqual([lo[i]==lo[i+lag] for i in range(boundary-lag,boundary)],[hi[i]==hi[i+lag] for i in range(boundary-lag,boundary)])
        self.assertEqual(len(set(all_)),64);self.assertEqual(len(old),231);self.assertFalse(set(all_)&old)
    def test_reject_foreign_context(self):
        for args in [('x','compact3x2','persistent-alternative',0),('primary','compact3x2','persistent-alternative',4),('primary','compact3x2','persistent-alternative',True)]:
            with self.assertRaises(ValueError):D.stock_capture_profiles(*args)
from tools.i3_origin_marginal_fresh_switch_agreement_dev.predictor import forecast
def ring(rows,issue):
    slots=[None]*8
    for i,(t,b) in enumerate(rows):slots[i]=[t-1,b]
    return {'pulse':issue-1,'cursor':len(rows)%8,'latest':rows[-1][0]-1,'slots':slots}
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
