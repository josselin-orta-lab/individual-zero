"""Fixed design dry-run only; no native run, allocation or source qualification."""
import unittest
from collections import Counter
from tools.i3_origin_arrival_dev.design import design,POLICIES
from tools.i3_origin_arrival_dev.schedule import ARMS,PATTERNS,stock,HORIZON
class Design(unittest.TestCase):
    def test_exact_paired_roster(self):
        x=design();self.assertEqual(x,design());self.assertEqual(x['status'],'DESIGN_ONLY_NO_SOURCE_CI_OR_RESERVATION')
        self.assertEqual(len(x['units']),64);self.assertEqual(len({u[k] for u in x['units'] for k in ('index','world_seed','genome_seed','life_seed')}),160)
        counts=Counter()
        for i in range(0,64,2):
            a,b=x['units'][i:i+2]
            self.assertEqual({a['arm'],b['arm']},set(ARMS));self.assertEqual({a['policy'],b['policy']},set(POLICIES.values()))
            ignore={'unit','arm','index','policy'}
            self.assertEqual({k:v for k,v in a.items() if k not in ignore},{k:v for k,v in b.items() if k not in ignore})
            counts[(a['block'],a['root'],a['alternative'],a['stock_pattern'])]+=1
        self.assertEqual(len(counts),16);self.assertEqual(set(counts.values()),{2})
    def test_fixed_stock_changes_and_boundaries(self):
        for r in range(2):
            a,b=(stock(42,'origin',r,p) for p in PATTERNS)
            self.assertEqual(a[0],b[0]);self.assertEqual(len(a),HORIZON+1)
            self.assertEqual(a[12::12],b[12::12]);self.assertTrue(all(sum(a[i:i+12])==sum(b[i:i+12]) for i in range(0,HORIZON,12)))
            self.assertEqual(stock(42,'alternative',r,PATTERNS[0]),stock(42,'alternative',r,PATTERNS[1]))
if __name__=='__main__':unittest.main()
