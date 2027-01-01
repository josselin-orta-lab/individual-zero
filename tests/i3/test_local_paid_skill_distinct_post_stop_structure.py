import hashlib,itertools,unittest
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev import schedule_structures as F
from tools.i3_origin_personal_perceptual_gap_two_retained_paid_dev import schedule_structures as P
from tools.i3_origin_personal_perceptual_local_paid_skill_dev import schedule_structures as I
class Structure(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=F.design()
    def test_exact_pins(self):
        self.assertEqual(hashlib.sha256(P.canon(self.d)).hexdigest(),'33c068bf75a18d9cbd4e795157fff5a40225afc5f819ec137012cd5fa92fa687')
        self.assertEqual((self.d['prior_unique_origin_profiles'],self.d['new_unique_origin_profiles'],self.d['semantic_contexts'],self.d['hypothetical_pairs'],self.d['hypothetical_lives']),(1095,320,64,320,640))
        self.assertEqual(self.d['status'],'PREVIEW_NO_RESERVATION')
        self.assertEqual(self.d['scientific_verdict'],'NOT_ISSUED')
    def test_no_reused_pattern_including_stopped(self):
        old=I.prior_roster();stopped={tuple(v) for c in I.design()['cells'] for v in c['origin_profiles'].values()};new=[tuple(v) for c in self.d['cells'] for v in c['origin_profiles'].values()]
        self.assertEqual((len(old),len(stopped),len(new),len(set(new))),(775,320,320,320))
        self.assertFalse(old&stopped or (old|stopped)&set(new))
    def test_uniform_contexts_five_profiles(self):
        expects=set(itertools.product(F.BLOCKS,F.ROOTS,F.ALTERNATIVES,range(8)))
        self.assertEqual({(c['block'],c['root'],c['alternative'],c['replicate']) for c in self.d['cells']},expects)
        self.assertEqual(len(self.d['cells']),len(expects))
        for c in self.d['cells']:
            self.assertEqual(set(c['origin_profiles']),set(F.PROFILES))
            self.assertEqual(len(c['alternative_capture_bits']),48)
    def test_each_phase_marginal_and_matched_lags(self):
        for c in self.d['cells']:
            for j,(a,b) in enumerate(((0,12),(12,30),(30,48))):
                rows={k:tuple(v[a:b]) for k,v in c['origin_profiles'].items()}
                n=b-a
                for k,v in rows.items():
                    self.assertTrue(set(v)<={0,1})
                    self.assertEqual(sum(v),F.COUNTS[n]['LNH'.index(F.PROFILES[k][j])])
                self.assertEqual(len({(v[:3],v[-3:],*(F.agreement(v,l) for l in (1,2,3))) for v in rows.values()}),1)
                self.assertEqual({F.agreement(v,2) for v in rows.values()},{F.LAG2[n]})
    def test_no_cross_boundary_lag_confound(self):
        for c in self.d['cells']:
            self.assertEqual(len({tuple(F.agreement(v,l) for l in (1,2,3)) for v in c['origin_profiles'].values()}),1)
            for k in (12,30):
                for lag in (1,2,3):
                    self.assertEqual(len({tuple(v[i]==v[i+lag] for i in range(k-lag,k)) for v in c['origin_profiles'].values()}),1)
    def test_alternative_control(self):
        for c in self.d['cells']:
            for a,b in ((0,12),(12,30),(30,48)):
                n=b-a;expected=n if c['alternative']==F.ALTERNATIVES[0] else n//2
                self.assertEqual(sum(c['alternative_capture_bits'][a:b]),expected)
    def test_no_native_coordinates_or_scores(self):
        self.assertEqual(self.d['scope'],'LOCAL_STRUCTURE_ONLY_NO_ALLOCATION_NO_COORDINATES_NO_NATIVE')
        for c in self.d['cells']:
            self.assertFalse(set(c)&{'world_seed','genome_seed','life_seed','index','score','native_receipt'})
    def test_out_of_design_context_refused(self):
        for args in ((F.BLOCKS[0],F.ROOTS[0],F.ALTERNATIVES[0],8),('bad',F.ROOTS[0],F.ALTERNATIVES[0],0),(F.BLOCKS[0],F.ROOTS[0],F.ALTERNATIVES[0],True)):
            with self.assertRaises(ValueError):F.stock_capture_profiles(*args)
if __name__=='__main__':unittest.main()
