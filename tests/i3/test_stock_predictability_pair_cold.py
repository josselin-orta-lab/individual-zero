"""Engine-free cold pair semantics using synthetic rows and fixed design."""
import copy,json,unittest
from unittest.mock import patch
from tools.i3_stock_predictability_dev.design import design
from tools.i3_stock_predictability_dev import pair_cold as P
from tools.i3_stock_predictability_dev.schedule import ARMS,HORIZON
from tools.i3_origin_truth_dev.native_cold import TRUTH_POLICY
def contexts():
    x,y=design()['units'][:2]
    def e(u):
        return {'review':{'policy':TRUTH_POLICY,'arm_index':u['index'],'world_sha256':u['world_sha256'],'seed':u['life_seed']},
                'genome':u['genome'],'python':{'version':'3.12.16'},'engine_files':278,'world':u['world']}
    return e(x),e(y)
def summary(bits,n=1,err=.25):
    c=dict.fromkeys(P.KEYS,0);c['settled_ticks']=n;c['supported_measurements']=n
    rows=[{'t':i+1,'pre_water':45.,'pre_pos':[1,0],'post_pos':[1,0],'origin_wet_before':bool(bits[i]),'optional_status':'MEASURED'} for i in range(n)]
    means={k:err for k in P.EST}
    return {'steps':n,'terminal':'censored','native_head':'a'*64,
            'origin_truth':{'counts':{'supported_labeled':n},'squared_error_sums':{k:v*n for k,v in means.items()},'mean_squared_error_on_same_labeled_rows':means},
            'water_path':{'counts':c,'rows':rows,'target_dispositions':{}},'personal_clock':{'counts':{'measurements':n}}}
class PairCold(unittest.TestCase):
    def test_matched_schedule_and_alternative_rejected(self):
        a,b=contexts();oa,ob=P.check_contexts(a,b)
        self.assertEqual(len(oa),HORIZON+1);self.assertEqual(sum(oa),sum(ob));self.assertNotEqual(oa,ob)
        z=copy.deepcopy(b);z['world']['changes'][1][-1]^=1
        with self.assertRaises(ValueError):P.check_contexts(a,z)
        z=copy.deepcopy(b);z['world']['changes'][0][-1]^=1
        with self.assertRaises(ValueError):P.check_contexts(a,z)
        z=copy.deepcopy(b);z['world']['laws']['water_decay']=.4
        with self.assertRaises(ValueError):P.check_contexts(a,z)
    def test_undefined_labels_not_zero_errors(self):
        a,b=contexts();oa,_=P.check_contexts(a,b)
        v=summary(oa)
        v['origin_truth']['counts']['supported_labeled']=0;v['origin_truth']['mean_squared_error_on_same_labeled_rows']=None
        v['origin_truth']['squared_error_sums']=dict.fromkeys(P.EST,0.)
        x=P.arm(v,oa)
        self.assertIsNone(x['raw_minus_baseline']);self.assertIsNone(x['shrink_minus_baseline'])
        self.assertEqual(x['supported_truth_labels'],0)
        self.assertEqual(x['assigned_predecision_lag1_agreement'],P.agreement(oa[:HORIZON]))
    def test_pair_keeps_observed_prefix_and_means(self):
        a,b=contexts();oa,ob=P.check_contexts(a,b);v,w=summary(oa,1,.25),summary(ob,2,.5)
        raw_a=json.dumps({'trace':[{'action':'attendre','param':None}]}).encode()
        raw_b=json.dumps({'trace':[{'action':'attendre','param':None}]*2}).encode()
        with patch.object(P,'verify_original',side_effect=[v,w]):
            x=P.verify_pair(raw_a,a,raw_b,b)
        self.assertEqual(x['common_observed_ticks'],1)
        self.assertEqual(x['unshared_ticks'],{ARMS[0]:0,ARMS[1]:1})
        self.assertEqual(x[ARMS[0]]['mean_squared_errors']['baseline_p'],.25)
        self.assertEqual(x[ARMS[1]]['mean_squared_errors']['baseline_p'],.5)
        self.assertEqual(x['scientific_verdict'],'NOT_ISSUED')
if __name__=='__main__':unittest.main()
