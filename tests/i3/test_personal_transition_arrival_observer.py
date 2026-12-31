"""Pure observer/guard tests. No native cohort or admitted life."""
import copy,json,unittest
from types import SimpleNamespace
from unittest.mock import patch
from i3.runtime.personal_transition_arrival_observer import *
from i3.runtime.personal_transition_admission import ARRIVAL_TRUTH_MASKED_POLICY,TRUTH_MASKED_POLICY,PROTOCOL
from i3.runtime import life
CTX={'manifest_id':'a'*64,'admission_receipt_sha256':'b'*64,'world_sha256':'c'*64,'origin_world':[1,0],'horizon':4}
PRE={'capture_sha256':'d'*64,'pre_native_state_sha256':'e'*64}
def info(disposition='MEASURED'):
    measured=disposition=='MEASURED'
    return {'dev_personal_transition':{'mode':'masked','refresh':'PAID','target':'BRANCH_MIX_WITH_OPTIONAL_DISPOSITION',
        'optional':{'status':disposition,'baseline_p':.4,'used_p':.4,'delivered_p':None,'content_applied':False,'source_entered':measured,'raw_paid_estimate':{'probability':.5} if measured else None}},
        'observer':{'score_witness':[{'option':TARGET}]}}
def mind(n=3):return SimpleNamespace(_presence={TARGET:(.4,[('se_deplacer',)]*n)})
def native(t,inf):return {'t':t,'head':'f'*64,'native_step_head':'1'*64,'post_native_state_sha256':'2'*64,'info_sha256':digest(inf),**PRE}
class ArrivalWitness(unittest.TestCase):
    def test_exact_funded_physical_offset_no_world_and_no_mutation(self):
        m=mind(3);i=info();old=copy.deepcopy(vars(m));iold=copy.deepcopy(i)
        row=capture_after_decision(m,i,CTX,2,PRE)
        self.assertEqual(row['status'],'FUNDED_TARGET_PLAN_OFFSET')
        self.assertEqual(row['travel_moves'],3);self.assertEqual(row['arrival_tick'],5) # beyond horizon is explicit offset, never future bit
        self.assertEqual(vars(m),old);self.assertEqual(i,iold)
        self.assertNotIn('world_truth',row)
        self.assertNotIn('future_bit',row)
    def test_declined_offer_has_offset_but_no_content(self):
        row=capture_after_decision(mind(2),info('DECLINED_WHILE_AFFORDABLE'),CTX,1,PRE)
        self.assertEqual(row['status'],'FUNDED_TARGET_PLAN_OFFSET');self.assertEqual(row['disposition'],'DECLINED_WHILE_AFFORDABLE')
    def test_missing_offer_does_not_read_stale_route(self):
        class NoRead:
            @property
            def _presence(self):raise AssertionError('stale presence accessed')
        i={'dev_personal_transition':{'mode':'masked','refresh':'UNFUNDED','target':'NOT_SCORED'}}
        row=capture_after_decision(NoRead(),i,CTX,1,PRE)
        self.assertEqual(row['status'],'NO_OPTIONAL_OFFER');self.assertIsNone(row['arrival_tick'])
    def test_invalid_missing_route_or_score_is_unavailable_not_dry(self):
        i=info();m=mind();m._presence[TARGET]=(.4,[('se_deplacer',),('boire',)])
        r=capture_after_decision(m,i,CTX,1,PRE);self.assertEqual(r['reason'],'TARGET_PLAN_INVALID');self.assertIsNone(r['travel_moves'])
        i=info();i['observer']['score_witness']=[]
        self.assertEqual(capture_after_decision(mind(),i,CTX,1,PRE)['reason'],'TARGET_SCORE_MISSING')
        i=info();i['dev_personal_transition']['optional']['source_entered']=False
        self.assertEqual(capture_after_decision(mind(),i,CTX,1,PRE)['reason'],'PRIVATE_RECEIPT_INVALID')
    def test_chain_binds_occurrence_and_terminal(self):
        o=DetachedArrivalObserver(CTX);i=info()
        o.after_decision(mind(),i,1,PRE);n=native(1,i);o.after(n,1)
        w=o.finish('3'*64,'dead',1);self.assertEqual(w['status'],'COMPLETE_OBSERVER_WITNESS')
        self.assertEqual(cold_verify(w,CTX,[n],'3'*64,'dead',1)['counts']['FUNDED_TARGET_PLAN_OFFSET'],1)
        for key,value in (('travel_moves',4),('arrival_tick',99),('t',True)):
            bad=copy.deepcopy(w);bad['rows'][0]['primitive'][key]=value
            with self.assertRaises((ValueError,TypeError)):cold_verify(bad,CTX,[n],'3'*64,'dead',1)
        bad=copy.deepcopy(n);bad['info_sha256']='4'*64
        with self.assertRaises(ValueError):cold_verify(w,CTX,[bad],'3'*64,'dead',1)
    def test_chronology_unavailable_is_distinct_from_incomplete(self):
        i=info();o=DetachedArrivalObserver(CTX);o.after_decision(SimpleNamespace(_presence={}),i,1,PRE);n=native(1,i);o.after(n,1)
        w=o.finish('3'*64,'dead',1)
        self.assertEqual(cold_verify(w,CTX,[n],'3'*64,'dead',1)['counts']['UNAVAILABLE'],1)
        o=DetachedArrivalObserver(CTX);o.after(n,1)
        w=o.finish('3'*64,'dead',1);self.assertEqual(w['status'],'INCOMPLETE_OBSERVER_WITNESS')
        with self.assertRaises(ValueError):cold_verify(w,CTX,[n],'3'*64,'dead',1)
    def test_new_guard_refuses_without_admission_before_world(self):
        kwargs=dict(decision_policy=ARRIVAL_TRUTH_MASKED_POLICY,protocol=PROTOCOL,keep_trace=True,observer_decision_diagnostics=True,observer_full_competition=True)
        with patch.object(life,'World',side_effect=AssertionError('World should not enter')):
            with self.assertRaises(PermissionError):life.run_life({},None,1,4,**kwargs)
        self.assertNotEqual(ARRIVAL_TRUTH_MASKED_POLICY,TRUTH_MASKED_POLICY)
if __name__=='__main__':unittest.main()
