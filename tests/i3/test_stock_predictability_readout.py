import copy,unittest
from tools.i3_stock_predictability_dev.readout import *
def fixture():
    pairs=[]
    for b in BLOCKS:
        for r in ROOTS:
            for e in ECOLOGIES:
                for i in range(4):
                    p={'pair':f'{b}/{r}/{e}/r{i}','block':b,'root':r,'ecology':e,'status':'DEV_MATCHED_STOCK_INPUTS_AND_WATER_PATHS_WITNESSED'}
                    for arm,q in zip(ARMS,(.5,.125)):
                        m={'baseline_p':.25,'empirical_q':q,'support_shrunk_q':.25}
                        p[arm]={'supported_truth_labels':1,'squared_error_sums':m.copy(),'mean_squared_errors':m.copy(),'raw_minus_baseline':q-.25,'shrink_minus_baseline':0.,
                                'steps':48,'terminal':'censored','counts':{'MEASURED':1},'assigned_predecision_wet_ticks':24,'assigned_predecision_lag1_agreement':20 if arm==ARMS[0] else 36,'observed_predecision_lag1_agreement':20,'clock_counts':{}}
                    pairs.append(p)
    return {'schema':'i3-stock-predictability-cohort-cold/v1','scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED','assigned':64,'sealed':64,'complete_pairs':32,'status':'DEV_STOCK_PREDICTABILITY_SUPPORTED_LABEL_COVERAGE_PASS','pairs':pairs}
def run(x):
    b=canon(x);return reduce(b,h(b))
class ReadoutTest(unittest.TestCase):
    def test_strict_positive_all_cells_screen_only(self):
        r=run(fixture());self.assertTrue(r['raw_dev_screen']);self.assertEqual(r['scientific_verdict'],'NOT_ISSUED');self.assertEqual(len(r['cells']),8)
        self.assertTrue(all(c['comparable_pairs']==4 and c['mean_Dq_equal_pairs']==-.375 for c in r['cells']))
    def test_missing_labels_never_imputed(self):
        x=fixture()
        for p in x['pairs'][:2]:
            a=p[ARMS[0]];a.update(supported_truth_labels=0,squared_error_sums=dict.fromkeys(EST,0.),mean_squared_errors=None,raw_minus_baseline=None,shrink_minus_baseline=None)
        r=run(x);self.assertFalse(r['raw_dev_screen']);self.assertEqual(r['cells'][0]['comparable_pairs'],2);self.assertEqual(r['cells'][0]['Dq_signs']['undefined'],2)
    def test_adverse_primary_not_rescued_by_secondary(self):
        x=fixture();p=x['pairs'][0][ARMS[1]];p['mean_squared_errors']['empirical_q']=1.;p['squared_error_sums']['empirical_q']=1.;p['raw_minus_baseline']=.75
        for p in x['pairs'][1:4]:
            a=p[ARMS[1]];a['mean_squared_errors']['empirical_q']=.5;a['squared_error_sums']['empirical_q']=.5;a['raw_minus_baseline']=.25
        self.assertFalse(run(x)['raw_dev_screen'])
    def test_stop_and_incomplete_never_screen(self):
        x=fixture();x['pairs']=x['pairs'][:1];x.update(sealed=2,complete_pairs=1,status='DEV_INCOMPLETE_STOP_NO_RETRY')
        r=run(x);self.assertFalse(r['raw_dev_screen']);self.assertEqual(sum(c['Dq_signs']['undefined'] for c in r['cells']),31)
    def test_tampering_rejected(self):
        x=fixture();x['pairs'][0][ARMS[1]]['mean_squared_errors']['empirical_q']=.9
        with self.assertRaises(ValueError):run(x)
        x=fixture();x['pairs'][0][ARMS[1]]['assigned_predecision_wet_ticks']=23
        with self.assertRaises(ValueError):run(x)
        b=canon(fixture())
        with self.assertRaises(ValueError):reduce(b,'0'*64)
if __name__=='__main__':unittest.main()
