"""Static synthetic checks of equal-pair shadow reduction; no cohort or native run."""
import unittest
from fractions import Fraction as F
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev.reduce_shadow import (
    BLOCKS,PROFILES,FAVORABLE,INSUFFICIENT,NEGATIVE,label_reduce,reduce,
)

def row(t,p,gate=NEGATIVE,personal=False,external=False):
    return {'token':f'{t}:{t+1}','issue':t,'target':t+1,'pre_tick_witness':gate,
            'native_probability':str(F(p)),'shadow_probability':str(F(p)) if gate==FAVORABLE else '1/2',
            'shadow_status':'NATIVE_P' if gate==FAVORABLE else 'ANALYST_CONSTANT_ON_REFUSAL',
            'source':t-1,'arrival_target':t+2,'gap':2,'support':2,
            'personal_status':'PERSONAL_PAID_TARGET_SETTLED' if personal is not None
                               else 'SELECTED_TARGET_DUE_NO_PERSONAL_SCORE:NOT_RUN',
            'personal_bit':personal,'external_bit':external}

class TestEqualPairWeighting(unittest.TestCase):
    def test_unequal_label_density_reverses_pooled_direction(self):
        # Supplied arbitrary witnesses; no inference about native eligibility.
        # Eight labels in A, one apiece in B/C/D: row pooling would claim gain.
        rr=[('A',row(t,'3/4')) for t in range(15,23)]
        rr += [(p,row(15,'0')) for p in ('B','C','D')]
        for label in ('external_bit','personal_bit'):
            o=label_reduce(rr,label)
            self.assertTrue(o['coverage'])
            self.assertEqual((o['labels'],o['pairs'],o['eligible_labels'],o['eligible_pairs']),(11,4,11,4))
            self.assertEqual(o['full_equal_pair_mse'],{'native':'9/64','shadow':'1/4','constant':'1/4'})
            delta=F(o['full_equal_pair_mse']['shadow'])-F(o['full_equal_pair_mse']['native'])
            pooled=sum(((F(z['shadow_probability'])-int(z[label]))**2-
                        (F(z['native_probability'])-int(z[label]))**2 for _,z in rr),F(0))/len(rr)
            self.assertEqual(delta,F(7,64))
            self.assertEqual(pooled,F(-7,44))
            self.assertEqual(label_reduce(list(reversed(rr)),label),o)

    def test_eligible_diagnostic_cannot_rescue_full_filter(self):
        # Each pair has two eligible and four insufficient selected labels.
        # Dropping refusals would reverse the full-cell conclusion.
        pairs=[]
        for b in BLOCKS:
            for profile in PROFILES:
                for j in range(4):
                    selected=[row(15,'3/4'),row(17,'3/4')]
                    selected += [row(t,'0',INSUFFICIENT) for t in (19,21,23,25)]
                    pairs.append({'pair':f'{b}/{profile}/{j}','block':b,'profile':profile,
                                  'registered':len(selected),'duplicates':0,'selected':selected})
        out=reduce(pairs,expected_per_cell=4)
        self.assertEqual((out['covered_comparisons'],out['passed_comparisons']),(20,0))
        for c in out['cells']:
            self.assertEqual((c['labels'],c['eligible_labels'],c['pairs'],c['eligible_pairs']),(24,8,4,4))
            self.assertEqual(c['full_equal_pair_mse'],{'native':'3/16','shadow':'1/4','constant':'1/4'})
            self.assertEqual(c['eligible_equal_pair_mse_diagnostic_only'],{'native':'9/16','shadow':'1/4','constant':'1/4'})
            self.assertFalse(c['passes_fixed_comparison'])
        self.assertIn('NO_POSITIVE_ELIGIBILITY',out['status'])
        self.assertEqual(out['activation'],'NOT_AUTHORIZED')

    def test_personal_and_external_rows_have_distinct_denominators(self):
        rr=[('A',row(15,'3/4',personal=False,external=True)),
            ('B',row(15,'3/4',personal=None,external=False)),
            ('C',row(15,'0',personal=None,external=None))]
        ext,personal=(label_reduce(rr,l) for l in ('external_bit','personal_bit'))
        self.assertEqual((ext['labels'],ext['pairs']),(2,2))
        self.assertEqual((personal['labels'],personal['pairs']),(1,1))
        self.assertEqual(ext['full_equal_pair_mse']['native'],'5/16')
        self.assertEqual(personal['full_equal_pair_mse']['native'],'9/16')
        self.assertFalse(ext['coverage']);self.assertFalse(personal['coverage'])

    def test_no_observed_label_never_becomes_zero_loss(self):
        rr=[('A',row(15,'0',INSUFFICIENT,personal=None,external=None))]
        for label in ('external_bit','personal_bit'):
            out=label_reduce(rr,label)
            self.assertEqual((out['labels'],out['pairs']),(0,0))
            self.assertEqual(out['full_equal_pair_mse'],{'native':None,'shadow':None,'constant':None})
            self.assertFalse(out['coverage'])

if __name__=='__main__':unittest.main()
