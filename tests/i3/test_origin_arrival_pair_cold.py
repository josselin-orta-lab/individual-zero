"""Synthetic matched observer parity and admission controls; no native life."""
import copy,json,unittest
from unittest.mock import patch
from tools.i3_origin_arrival_dev import pair_cold as P
from tools.i3_origin_arrival_dev import native_cold as N
def fixture():
    x={'trace':[{'t':1,'action':'attendre'}],'observer_full_competition':{},'observer_decision_diagnostics':{},
       'private_transition_settlement':{'rows':[{'t':1,'capture_sha256':'a','pre_native_state_sha256':'b','post_native_state_sha256':'c','info_sha256':'d','private_state_sha256':'e','private_state':{}}]},
       'private_origin_truth_witness':{'rows':[{'primitive':{'t':1,'origin_wet':False},'head':'a'}]}}
    for k in ('steps_lived','terminal','death_causes','actions','drinks','meals','first_drink_step','final_body','cognitive_accounting','observer_internal_position','outcome_model_sha256','spatial_beliefs_sha256','retained_outcome_learning_updates','shadow_discarded_outcome_updates'):x[k]=1
    y=copy.deepcopy(x);y['private_origin_truth_witness']['rows'][0]['head']='b'
    e={'review':{'policy':P.ARRIVAL_POLICY,'arm_index':1,'world_seed':4}};f={'review':{'policy':P.CONTROL_POLICY,'arm_index':2,'world_seed':4}}
    t={'counts':{'settled_ticks':1},'rows':[{'t':1,'private_settlement_head':'c','truth_head':'a','baseline_p':.5}]}
    u=copy.deepcopy(t);u['rows'][0]['private_settlement_head']='d';u['rows'][0]['truth_head']='b'
    a={'steps':1,'native_head':'a','origin_truth':t,'water_path':{'rows':[]},'arrival_diagnostic':{'labels':1}}
    b={'steps':1,'native_head':'b','origin_truth':u,'water_path':{'rows':[]},'arrival_diagnostic':None}
    return x,y,e,f,a,b
def run(x,y,e,f,a,b):
    with patch.object(P,'verify_original',side_effect=[a,b]):return P.verify_pair(json.dumps(x).encode(),e,json.dumps(y).encode(),f)
class PairCold(unittest.TestCase):
    def test_exact_native_parity_distinct_manifest_bound_heads(self):
        r=run(*fixture());self.assertEqual(r['status'],'DEV_MATCHED_ARRIVAL_OBSERVER_PARITY_WITNESSED');self.assertEqual(r['scientific_verdict'],'NOT_ISSUED')
    def test_divergence_not_observer_parity(self):
        for kind in ('motor','state','truth','source_pair','placement'):
            x,y,e,f,a,b=fixture()
            if kind=='motor':y['trace'][0]['action']='se_deplacer'
            if kind=='state':y['private_transition_settlement']['rows'][0]['post_native_state_sha256']='other'
            if kind=='truth':y['private_origin_truth_witness']['rows'][0]['primitive']['origin_wet']=True
            if kind=='source_pair':f['review']['world_seed']=5
            if kind=='placement':b['arrival_diagnostic']={}
            with self.subTest(kind=kind),self.assertRaises(ValueError):run(x,y,e,f,a,b)
    def test_distinct_policy_roster_not_old_visible(self):
        self.assertEqual(N.POLICIES,{N.ARRIVAL_POLICY:'masked',N.CONTROL_POLICY:'masked'})
        self.assertNotIn('dev_personal_transition_visible_v1',N.POLICIES)
if __name__=='__main__':unittest.main()
