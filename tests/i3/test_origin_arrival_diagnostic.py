"""Synthetic fixture for future stock label vs actual reached capture."""
import copy,unittest
from types import SimpleNamespace
from i3.runtime.personal_transition_arrival_observer import DetachedArrivalObserver, TARGET, digest
from i3.runtime.personal_transition_truth_observer import DetachedTruthObserver
from tools.i3_origin_arrival_dev.score_arrival import score_life,scheduled
WORLD={'spawn':[1,0],'water':[[[1,0],{'stock':1,'max_stock':1,'restock_every':0,'gain':25.}]],
       'changes':[[1,'water_stock',[1,0],0],[2,'water_stock',[1,0],0],[3,'water_stock',[1,0],1],[4,'water_stock',[1,0],0]]}
PRE={'capture_sha256':'d'*64,'pre_native_state_sha256':'e'*64}
def fixture(steps=2,bad_truth=False):
    world=copy.deepcopy(WORLD);ctx={'manifest_id':'a'*64,'admission_receipt_sha256':'b'*64,'world_sha256':digest(world),'origin_world':[1,0],'horizon':4};truth_ctx={k:v for k,v in ctx.items() if k!='horizon'}
    a=DetachedArrivalObserver(ctx);truth=DetachedTruthObserver(truth_ctx);trace=[];native=[]
    for t in range(1,steps+1):
        if t==1 or (t==2 and steps==2):
            route=2 if t==1 else 3
            info={'dev_personal_transition':{'mode':'masked','refresh':'PAID','target':'BRANCH_MIX_WITH_OPTIONAL_DISPOSITION',
                  'memory':{'origin_visible':False},'optional':{'status':'MEASURED','source_entered':True,'baseline_p':.75,'used_p':.75,
                  'content_applied':False,'delivered_p':None,'raw_paid_estimate':{'slots_inspected':8,'support':2,'wet':1,'paid_epoch_gap':1,'previous_bit':False,'probability':.5}}},
                  'observer':{'score_witness':[{'option':TARGET}]}}
            mind=SimpleNamespace(_presence={TARGET:(.75,[('se_deplacer',)]*route)})
        else:
            info={'dev_personal_transition':{'mode':'masked','refresh':'PAID','target':'TARGET_NOT_OFFERED'}};mind=SimpleNamespace()
        bit=scheduled(world,4)[t-1]
        if bad_truth and t==1:bit=not bit
        fake=SimpleNamespace(t=t-1,spec=SimpleNamespace(spawn=(1,0)),water={(1,0):SimpleNamespace(stock=int(bit))})
        truth.before(fake,t,PRE);a.after_decision(mind,info,t,PRE)
        n={'t':t,'head':'f'*64,'native_step_head':'1'*64,'post_native_state_sha256':'2'*64,'info_sha256':digest(info),**PRE}
        truth.after(n,t);a.after(n,t);native.append(n);trace.append({'t':t,'info':info})
    term='dead';head='3'*64
    return {'arrival_witness':a.finish(head,term,steps),'truth_witness':truth.finish(head,term,steps),'external':ctx,'settled_rows':native,'trace':trace,'world':world,'native_terminal_head':head,'terminal':term,'steps_lived':steps}
class ArrivalDiagnostic(unittest.TestCase):
    def test_schedule_label_beyond_terminal_not_actual_visit(self):
        r=score_life(**fixture());c=r['counts'];row=r['rows'][0]
        self.assertEqual(c['supported_schedule_labeled'],1);self.assertEqual(c['supported_out_of_horizon'],1)
        self.assertEqual(c['schedule_labeled_beyond_native_terminal'],1)
        self.assertEqual(row['arrival_tick'],3);self.assertTrue(row['current_truth_bit']);self.assertFalse(row['scheduled_future_bit'])
        self.assertIsNone(row['actual_future_bit']);self.assertEqual(row['actual_future_status'],'SCHEDULE_ONLY_BEYOND_NATIVE_TERMINAL')
        self.assertEqual(r['same_rows_current_mse']['baseline_p'],.0625);self.assertEqual(r['same_rows_future_mse']['baseline_p'],.5625)
    def test_actual_future_capture_separate_from_visit(self):
        r=score_life(**fixture(3));self.assertEqual(r['counts']['schedule_labeled_actual_future_observed'],1)
        self.assertIs(r['rows'][0]['actual_future_bit'],False);self.assertEqual(r['rows'][0]['actual_future_status'],'ACTUAL_FUTURE_CAPTURE_BIT_OBSERVED')
        self.assertNotIn('visit',r['rows'][0])
    def test_unsupported_schedule_and_truth_mismatch_rejected(self):
        x=copy.deepcopy(WORLD);x['changes'].pop()
        with self.assertRaises(ValueError):scheduled(x,4)
        x=copy.deepcopy(WORLD);x['changes'].append(x['changes'][0])
        with self.assertRaises(ValueError):scheduled(x,4)
        with self.assertRaises(ValueError):score_life(**fixture(bad_truth=True))
if __name__=='__main__':unittest.main()
