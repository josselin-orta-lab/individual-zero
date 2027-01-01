import copy,unittest
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev.reduce_shadow import *
def fixtures():
    rows=[]
    for b in BLOCKS:
        for x in PROFILES:
            stable=x in ('stable-low-prevalence','stable-high-prevalence')
            for j in range(4):
                sel=[]
                for t in (15,18):
                    s=t-1;target=t+1;gate=FAVORABLE if stable else NEGATIVE
                    sel.append({'token':f'{t}:{target}','issue':t,'target':target,'pre_tick_witness':gate,'native_probability':'3/4','shadow_probability':'3/4' if stable else '1/2','shadow_status':'NATIVE_P' if stable else 'ANALYST_CONSTANT_ON_REFUSAL','source':s,'arrival_target':target+1,'gap':target-s,'support':2,'personal_status':'PERSONAL_PAID_TARGET_SETTLED','personal_bit':stable,'external_bit':stable})
                rows.append({'pair':f'{b}/{x}/{j}','block':b,'profile':x,'registered':2,'duplicates':0,'selected':sel})
    return rows
class Test(unittest.TestCase):
    def test_exact_pass_fixture_not_activation(self):
        x=reduce(fixtures(),4);self.assertEqual((x['covered_comparisons'],x['passed_comparisons']),(20,20));self.assertIn('PASS_CONSIDER',x['status']);self.assertEqual(x['activation'],'NOT_AUTHORIZED')
    def test_missing_coverage(self):
        r=fixtures();r[0]['selected'][0]['external_bit']=None
        x=reduce(r,4);self.assertEqual(x['covered_comparisons'],19);self.assertIn('NO_POSITIVE',x['status'])
    def test_refusal_on_insufficient_counts_as_shadow_not_deleted(self):
        r=fixtures();z=r[0]['selected'][0];z['pre_tick_witness']=INSUFFICIENT;z['shadow_probability']='1/2';z['shadow_status']='ANALYST_CONSTANT_ON_REFUSAL'
        x=reduce(r,4);a=next(v for v in x['cells'] if v['block']==r[0]['block'] and v['profile']==r[0]['profile'] and v['label']=='external_bit');self.assertEqual(a['labels'],8);self.assertEqual(a['eligible_labels'],7);self.assertFalse(a['coverage'])
    def test_no_hidden_probability(self):
        r=fixtures();r[0]['selected'][0]['shadow_probability']='1/3'
        with self.assertRaises((ValueError,TypeError)):reduce(r,4)
    def test_duplicate_selected_target(self):
        r=fixtures();z=r[0]['selected'][1];z['target']=r[0]['selected'][0]['target']
        with self.assertRaises((ValueError,TypeError)):reduce(r,4)
    def test_personal_missing_not_scored(self):
        r=fixtures();z=r[0]['selected'][0];z['personal_bit']=None;z['personal_status']='SELECTED_TARGET_DUE_NO_PERSONAL_SCORE:NOT_RUN'
        x=reduce(r,4);self.assertEqual(x['covered_comparisons'],19)
    def test_no_native_advantage_negative(self):
        r=fixtures()
        for p in r:
            if p['profile'].startswith('switch'):
                for z in p['selected']:z['native_probability']='1/2'
        x=reduce(r,4);self.assertEqual(x['passed_comparisons'],20);self.assertIn('NO_POSITIVE',x['status'])
if __name__=='__main__':unittest.main()
