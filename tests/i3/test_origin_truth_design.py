"""Fixed prospective design shape only; no World object or native life."""
import collections
import unittest
from tools.i3_origin_truth_dev.design import design,POLICIES,GATE
from tools.i3_origin_truth_dev.schedule import BLOCKS,ROOTS,ECOLOGIES,ARMS,HORIZON,REPLICATES
from tools.i3_history_nonperiodic_support_dev.phase_contract import canon,h,digest

class TruthDesign(unittest.TestCase):
    def test_exact_paired_roster_and_candidate_digest(self):
        p=design()
        self.assertEqual(p['status'],'DESIGN_ONLY_NO_SOURCE_CI_OR_RESERVATION')
        self.assertEqual(h(canon(p)+b'\n'),'e969153b9db0e22092b792b3144fb5cd5d3a3e08441c4d7ccdc88286b599d196')
        self.assertEqual(p['gate'],GATE)
        self.assertEqual(len(p['units']),64)
        self.assertEqual(p['maximum_motor_ticks'],3072)
        coords={u[k] for u in p['units'] for k in ('index','world_seed','genome_seed','life_seed')}
        self.assertEqual(len(coords),160)
        self.assertTrue(all(type(x) is int and x.bit_length()==256 for x in coords))
        counts=collections.Counter()
        for i in range(0,len(p['units']),2):
            a,b=p['units'][i:i+2]
            self.assertEqual(a['pair'],b['pair'])
            self.assertEqual({a['arm'],b['arm']},set(ARMS))
            self.assertEqual({a['policy'],b['policy']},set(POLICIES.values()))
            self.assertEqual(a['world'],b['world']);self.assertEqual(a['genome'],b['genome'])
            self.assertEqual([a[k] for k in ('world_seed','genome_seed','life_seed')],[b[k] for k in ('world_seed','genome_seed','life_seed')])
            self.assertNotEqual(a['index'],b['index'])
            counts[a['block'],a['root'],a['ecology']]+=1
            w=a['world'];self.assertEqual(digest(w),a['world_sha256'])
            self.assertEqual(len(w['changes']),96)
            stock={tuple(pos):v for pos,v in w['water']}
            self.assertEqual(stock[(1,0)]['max_stock'],1);self.assertEqual(stock[(0,1)]['max_stock'],1)
            for pos in [(1,0),(0,1)]:
                seq=[v for t,k,p,v in w['changes'] if tuple(p)==pos]
                self.assertEqual(len(seq),48)
                expected=12 if pos==(0,1) and a['ecology']==ECOLOGIES[0] else 6
                self.assertEqual([sum(seq[x:x+12]) for x in range(0,48,12)],[expected]*4)
        self.assertEqual(set(counts),{(b,r,e) for b in BLOCKS for r in ROOTS for e in ECOLOGIES})
        self.assertTrue(all(n==REPLICATES for n in counts.values()))
