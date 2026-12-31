"""Marginal scoring/parity fixtures only; no native life entrypoint."""
import copy,json,unittest
from unittest.mock import patch
from i3.runtime.personal_transition_truth_observer import digest,settle_primitive,SCHEMA,SCOPE
from tools.i3_origin_marginal_dev.score_marginal import score_life
from tools.i3_origin_marginal_dev import pair_cold as P

def fixture(steps=3):
    world={'spawn':[0,0],'water':[[[0,0],{'gain':25.,'stock':1,'max_stock':1,'restock_every':0}]],'changes':[[1,'water_stock',[0,0],0],[2,'water_stock',[0,0],1],[3,'water_stock',[0,0],0]]};external={'manifest_id':'a'*64,'admission_receipt_sha256':'b'*64,'world_sha256':digest(world),'origin_world':[0,0],'horizon':3};ctx={k:v for k,v in external.items() if k!='horizon'};head=digest(ctx);trace=[];settlements=[];truth=[]
    for t in range(1,steps+1):
        q={'status':'MEASURED','baseline_p':.5,'used_p':.5,'raw_receipt':{'support':2,'wet':2,'empirical_p':1.,'beta11_p':.75,'slots_inspected':8,'planned_moves':2,'elapsed_gap':1,'arrival_gap':3}} if t==1 else {'status':'NOT_OFFERED'}
        info={'dev_personal_marginal':{'query':q}};tr={'t':t,'info':info};trace.append(tr);row={'t':t,'head':format(t+10,'064x'),'native_step_head':format(t+20,'064x'),'capture_sha256':format(t+30,'064x'),'pre_native_state_sha256':format(t+40,'064x'),'post_native_state_sha256':format(t+50,'064x'),'info_sha256':digest(info)};settlements.append(row);primitive={'t':t,'world_tick_before':t-1,'origin_world':[0,0],'capture_sha256':row['capture_sha256'],'pre_native_state_sha256':row['pre_native_state_sha256'],'status':'OBSERVED_PREDECISION_WORLD_BIT','origin_wet':t!=2,'reason':None};r=settle_primitive(ctx,head,primitive,row,t);head=r['head'];truth.append(r)
    end='e'*64;terminal='censored' if steps==3 else 'dead';w={'schema':SCHEMA,'scope':SCOPE,'context':ctx,'rows':truth,'head':digest({'previous':head,'context_sha256':digest(ctx),'native_terminal_head':end,'steps_lived':steps,'terminal':terminal}),'status':'COMPLETE_OBSERVER_WITNESS','scientific_verdict':'NOT_ISSUED'};return dict(witness=w,external=external,settled_rows=settlements,trace=trace,world=world,native_terminal_head=end,terminal=terminal,steps_lived=steps)
class MarginalCold(unittest.TestCase):
    def test_paid_query_scores_planned_tick_and_not_current_truth_as_future(self):
        r=score_life(**fixture());self.assertEqual(r['counts']['supported_schedule_labeled'],1);self.assertEqual(r['scheduled_future_mse']['marginal_raw_p'],0.);self.assertEqual(r['scheduled_future_mse']['marginal_beta11_p'],.0625);self.assertEqual(r['rows'][0]['arrival_tick'],3);self.assertEqual(r['rows'][0]['arrival_gap'],3);self.assertEqual(r['rows'][0]['actual_future_status'],'ACTUAL_FUTURE_CAPTURE_BIT_OBSERVED');self.assertIn('NO_ACTUAL_VISIT',r['scope'])
    def test_terminal_absence_not_dry(self):
        r=score_life(**fixture(2));row=r['rows'][0];self.assertEqual(row['actual_future_status'],'SCHEDULE_ONLY_BEYOND_NATIVE_TERMINAL');self.assertIsNone(row['actual_future_bit']);self.assertTrue(row['scheduled_future_bit']);self.assertEqual(r['counts']['schedule_labeled_beyond_native_terminal'],1)
    def test_truth_tampering_rejected(self):
        args=fixture();args['witness']['rows'][-1]['primitive']['origin_wet']=False
        with self.assertRaises(ValueError):score_life(**args)
    def test_pair_rejects_changed_paid_state_or_trace(self):
        keys=('steps_lived','terminal','death_causes','actions','drinks','meals','first_drink_step','final_body','cognitive_accounting','observer_internal_position','outcome_model_sha256','spatial_beliefs_sha256','retained_outcome_learning_updates','shadow_discarded_outcome_updates')
        state={'t':1,'capture_sha256':'1','pre_native_state_sha256':'2','post_native_state_sha256':'3','info_sha256':'4','before':{},'after_decision':{},'after_settlement':{'pulse':1},'storage':{},'query':{},'route':None,'physical_body':[],'dead':[]};x={k:None for k in keys}|{'trace':[{'native':'same'}],'observer_full_competition':{},'observer_decision_diagnostics':{},'private_marginal_settlement':{'rows':[state]}};y=copy.deepcopy(x);a={'receipt_semantics':{},'water_path':{'status':'truth','counts':{}},'marginal_diagnostic':{},'steps':1,'native_head':'a'};b={'receipt_semantics':{},'water_path':{'status':'control','counts':{}},'marginal_diagnostic':None,'steps':1,'native_head':'b'};ea={'review':{'policy':P.TRUTH_POLICY,'arm_index':1,'life_seed':3}};eb={'review':{'policy':P.CONTROL_POLICY,'arm_index':2,'life_seed':3}}
        with patch.object(P,'verify_original',side_effect=[a,b]):self.assertEqual(P.verify_pair(json.dumps(x).encode(),ea,json.dumps(y).encode(),eb)['status'],'DEV_MATCHED_MARGINAL_OBSERVER_PARITY_WITNESSED')
        for k in ('trace','pulse'):
            y=copy.deepcopy(x)
            if k=='trace':y['trace'][0]['native']='changed'
            else:y['private_marginal_settlement']['rows'][0]['after_settlement']['pulse']=2
            with patch.object(P,'verify_original',side_effect=[a,b]),self.assertRaises(ValueError):P.verify_pair(json.dumps(x).encode(),ea,json.dumps(y).encode(),eb)
if __name__=='__main__':unittest.main()
