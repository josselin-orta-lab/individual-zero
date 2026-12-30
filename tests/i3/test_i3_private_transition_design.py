from unittest import TestCase
from collections import Counter
from tools.i3_private_transition_dev.design import design,schedule,HORIZON
from i3.modules.genome import midpoint
class DesignDraft(TestCase):
    def test_matched_seed_roster_and_no_source_claim(self):
        p=design();self.assertEqual(p['status'],'DESIGN_ONLY_NO_SOURCE_CI_OR_RESERVATION')
        self.assertEqual(p['maximum_motor_ticks'],1536);coords=set();counts=Counter()
        for a,b in zip(p['units'][::2],p['units'][1::2]):
            self.assertEqual({a['arm'],b['arm']},{'visible','masked'})
            for k in ('world_seed','genome_seed','life_seed','world','genome','pair'):self.assertEqual(a[k],b[k])
            self.assertNotEqual(a['genome'],midpoint());self.assertNotEqual(a['index'],b['index']);counts[a['block'],a['root']]+=1
            q={a['index'],b['index'],a['world_seed'],a['genome_seed'],a['life_seed']};self.assertEqual(len(q),5);self.assertFalse(coords&q);coords|=q
            seq=schedule(a['world_seed'],a['replicate']);self.assertEqual(len(seq),HORIZON+1)
            for t in range(1,HORIZON+1,12):self.assertEqual(sum(seq[t:t+12]),6)
        self.assertEqual(len(coords),80);self.assertEqual(list(counts.values()),[4]*4)
