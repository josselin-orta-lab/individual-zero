import copy
import unittest
from collections import defaultdict
from tools.i3_stock_predictability_dev.design import design,POLICY
from tools.i3_stock_predictability_dev.schedule import ARMS,HORIZON,REPLICATES,stock,agreement,coordinate

class DesignTest(unittest.TestCase):
    def setUp(self):
        self.plan=design()
    def test_exact_coordinate_roster(self):
        p=self.plan
        self.assertEqual(p,design())
        self.assertEqual(p['status'],'DESIGN_ONLY_NO_SOURCE_CI_OR_RESERVATION')
        self.assertEqual(p['scientific_verdict'],'NOT_ISSUED')
        self.assertEqual(len(p['units']),64)
        self.assertEqual(len({u[k] for u in p['units'] for k in ('index','world_seed','genome_seed','life_seed')}),160)
        self.assertTrue(all(u['policy']==POLICY for u in p['units']))
    def test_matched_stock_not_world_or_policy_change(self):
        bypair=defaultdict(dict)
        for u in self.plan['units']:
            bypair[u['pair']][u['arm']]=u
        self.assertEqual(len(bypair),32)
        for pair,d in bypair.items():
            a,b=(d[v] for v in ARMS)
            self.assertEqual({k:v for k,v in a.items() if k not in ('unit','index','arm','world','world_sha256')},
                             {k:v for k,v in b.items() if k not in ('unit','index','arm','world','world_sha256')})
            def split(u):
                w=copy.deepcopy(u['world'])
                origin=w['spawn'];changes=w.pop('changes');own=[x for x in changes if x[2]==origin];other=[x for x in changes if x[2]!=origin]
                self.assertEqual([x[0] for x in own],list(range(1,HORIZON+1)))
                self.assertTrue(all(x[1]=='water_stock' for x in own))
                self.assertTrue(all(sum(x[3] for x in own[i:i+12])==6 for i in range(0,HORIZON,12)))
                return w,other,own
            wa,oa,ca=split(a);wb,ob,cb=split(b)
            self.assertEqual(wa,wb);self.assertEqual(oa,ob)
            self.assertNotEqual(ca,cb)
            self.assertEqual([x[3] for x in ca[11::12]],[x[3] for x in cb[11::12]])
            self.assertEqual(wa['laws']['water_decay'],.8)
    def test_fixed_manipulation_no_resampling(self):
        r=self.plan['assigned_stock_contrasts']
        self.assertEqual(len(r),32)
        self.assertTrue(all(z['same_scheduled_wet_count'] and z['same_predecision_block_wet_counts'] for z in r))
        deltas=[z['assigned_predecision_lag1_agreement'][ARMS[1]]-z['assigned_predecision_lag1_agreement'][ARMS[0]] for z in r]
        # Witness actual selected fixed namespace, not a resampling criterion.
        self.assertEqual((min(deltas),max(deltas),sum(deltas)),(6,26,524))
    def test_stock_context_and_alternative(self):
        for rep in range(REPLICATES):
            for source in ('origin','alternative'):
                a,b=(stock(42,source,rep,arm) for arm in ARMS)
                self.assertEqual(len(a),HORIZON+1);self.assertEqual(len(b),HORIZON+1)
                self.assertEqual(a[0],b[0]);self.assertEqual(sum(a),sum(b))
                if source=='alternative':self.assertEqual(a,b)
        for seed,source,rep,arm in ((True,'origin',0,ARMS[0]),(1,'unknown',0,ARMS[0]),(1,'origin',4,ARMS[0]),(1,'origin',0,'unknown')):
            with self.assertRaises(ValueError):stock(seed,source,rep,arm)
if __name__=='__main__':unittest.main()
