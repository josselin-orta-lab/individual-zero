"""External truth observer contract and direct synthetic World/Mind probes.

No run_life exposure, prospective reservation or scientific cohort. The
run_life checks below deliberately reject before constructing a World.
"""
import copy
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from i3.modules.body import CognitiveBudget
from i3.modules.genome import midpoint
from i3.modules.world import WorldSpec,World,WaterSource,FoodPatch
from i3.modules.personal_transition_dev_mind import PersonalTransitionDevMind
from i3.runtime.personal_transition_admission import PROTOCOL,TRUTH_MASKED_POLICY
from i3.runtime.personal_transition_observer import state_digest
from i3.runtime.personal_transition_truth_observer import DetachedTruthObserver,cold_verify,digest
from i3.runtime.life import run_life
from tools.i3_origin_truth_dev.score_truth import score_life

C={'manifest_id':'a'*64,'admission_receipt_sha256':'b'*64,'world_sha256':'c'*64,'origin_world':[1,0]}
PRE={'capture_sha256':'d'*64,'pre_native_state_sha256':'e'*64}
NATIVE={'t':1,'head':'f'*64,'native_step_head':'1'*64,'post_native_state_sha256':'2'*64,'info_sha256':'3'*64,**PRE}
SPEC=WorldSpec('SYNTHETIC_DIRECT_TRUTH_BOUNDARY_NOT_COHORT',3,2,(1,0),(80.,65.,45.,95.,100.),
               water={(1,0):WaterSource(25.,1,1,0),(0,1):WaterSource(18.)},
               food={(2,1):FoodPatch('nutrient-a',4,4,0)},token_effects={'nutrient-a':(16.,0.)},
               changes=((1,'water_stock',(1,0),0),(2,'water_stock',(1,0),1)))


def fake_world(stock,t=0,origin=(1,0)):
    return SimpleNamespace(t=t,spec=SimpleNamespace(spawn=origin),water={(1,0):SimpleNamespace(stock=stock)})


def make_scoring_fixture(mode='masked',status='MEASURED',n=2,w=0,stock=1):
    world=fake_world(stock)
    info={'mode':mode,'refresh':'PAID','target':'BRANCH_MIX_WITH_OPTIONAL_DISPOSITION',
          'memory':{'origin_visible':False},
          'optional':{'status':status,'source_entered':status=='MEASURED','content_applied':False,
                      'delivered_p':None,'baseline_p':.4,'used_p':.4,
                      'raw_paid_estimate':{'support':n,'wet':w,'probability':w/n if n>=2 else None,
                                            'paid_epoch_gap':1,'previous_bit':False,'slots_inspected':8} if status=='MEASURED' else None}}
    trace=[{'t':1,'info':{'dev_personal_transition':info}}]
    native=[NATIVE|{'info_sha256':digest(trace[0]['info'])}]
    observer=DetachedTruthObserver(C);observer.before(world,1,PRE);observer.after(native[0],1)
    return dict(witness=observer.finish('4'*64,'censored',1),external=C,settled_rows=native,trace=trace,
                native_terminal_head='4'*64,terminal='censored',steps_lived=1)


class TruthObserver(unittest.TestCase):
    def test_detached_predecision_bit_survives_native_mutation(self):
        for stock,wanted in [(0,False),(1,True),(None,True)]:
            w=fake_world(stock);o=DetachedTruthObserver(C);o.before(w,1,PRE)
            w.water[(1,0)].stock=0 if wanted else 1;w.t=1
            o.after(NATIVE,1);report=o.finish('4'*64,'censored',1)
            self.assertIs(report['rows'][0]['primitive']['origin_wet'],wanted)
            self.assertEqual(cold_verify(report,C,[NATIVE],'4'*64,'censored',1)['available_truth_bits'],1)

    def test_missing_invalid_and_wrong_origin_not_truth(self):
        cases=[fake_world(-1),fake_world(True),fake_world(0,1),fake_world(1,origin=(0,0)),
               SimpleNamespace(t=0,spec=SimpleNamespace(spawn=(1,0)),water={})]
        for w in cases:
            o=DetachedTruthObserver(C);o.before(w,1,PRE);o.after(NATIVE,1);report=o.finish('4'*64,'censored',1)
            self.assertEqual(cold_verify(report,C,[NATIVE],'4'*64,'censored',1)['unavailable_truth_bits'],1)
            self.assertIsNone(report['rows'][0]['primitive']['origin_wet'])

    def test_wrong_settlement_and_tampered_chain_rejected(self):
        o=DetachedTruthObserver(C);o.before(fake_world(1),1,PRE);o.after(NATIVE|{'capture_sha256':'9'*64},1)
        report=o.finish('4'*64,'censored',1)
        self.assertEqual(report['status'],'INCOMPLETE_OBSERVER_WITNESS')
        with self.assertRaises(ValueError):cold_verify(report,C,[NATIVE],'4'*64,'censored',1)
        o=DetachedTruthObserver(C);o.before(fake_world(1),1,PRE);o.after(NATIVE,1);report=o.finish('4'*64,'censored',1)
        for k,v in [('origin_wet',False),('t',2),('capture_sha256','9'*64)]:
            bad=copy.deepcopy(report);bad['rows'][0]['primitive'][k]=v
            with self.assertRaises(ValueError):cold_verify(bad,C,[NATIVE],'4'*64,'censored',1)

    def test_direct_synthetic_world_mind_observer_isolation(self):
        # Direct 3-method fixture only, not run_life or an admitted exposure.
        w1,w2=World(SPEC),World(SPEC)
        m1,m2=(PersonalTransitionDevMind(midpoint(),5,mode='masked',observer_full_competition=True) for _ in range(2))
        o=DetachedTruthObserver(C);rows=[]
        for t in range(1,4):
            cap1,cap2=w1.capture(),w2.capture()
            self.assertEqual(cap1,cap2)
            before=state_digest(m1,w1);self.assertEqual(before,state_digest(m2,w2))
            rng=(m1.rng.getstate(),m1._budget_rng.getstate())
            pre={'pre_native_state_sha256':before,'capture_sha256':digest(cap1)}
            o.before(w1,t,pre)
            self.assertEqual(state_digest(m1,w1),before)
            self.assertEqual((m1.rng.getstate(),m1._budget_rng.getstate()),rng)
            self.assertEqual(cap1,cap2)
            a1=m1.decide(cap1,CognitiveBudget(w1.body,w1.laws))
            a2=m2.decide(cap2,CognitiveBudget(w2.body,w2.laws))
            self.assertEqual(a1,a2)
            res1=w1.step(*a1[:3]);res2=w2.step(*a2[:3])
            self.assertEqual(res1,res2)
            post=state_digest(m1,w1);self.assertEqual(post,state_digest(m2,w2))
            nr={'t':t,'head':digest(['fixture',t]),'native_step_head':digest(['fixture-native',t]),
                'post_native_state_sha256':post,'info_sha256':digest(a1[3]),**pre}
            rows.append(nr);o.after(nr,t)
            self.assertEqual(state_digest(m1,w1),post)
        report=o.finish('4'*64,'censored',3)
        self.assertEqual(cold_verify(report,C,rows,'4'*64,'censored',3)['available_truth_bits'],3)
        self.assertEqual([x['primitive']['origin_wet'] for x in report['rows']],[True,False,True])

    def test_new_truth_policy_requires_native_admission(self):
        kwargs=dict(decision_policy=TRUTH_MASKED_POLICY,protocol=PROTOCOL,keep_trace=True,
                    observer_decision_diagnostics=True,observer_full_competition=True)
        with patch('i3.runtime.life.World',side_effect=AssertionError('World forbidden')) as w:
            with self.assertRaises(PermissionError):run_life(midpoint(),SPEC,300,32,**kwargs)
            with self.assertRaises(PermissionError):run_life(midpoint(),SPEC,300,32,admission=object(),**kwargs)
            w.assert_not_called()

    def test_descriptive_scorer_exact_same_tick_only(self):
        x=score_life(**make_scoring_fixture());self.assertEqual(x['counts']['supported_labeled'],1)
        self.assertEqual(x['rows'][0]['support_shrunk_q'],.2)
        self.assertIs(x['rows'][0]['external_same_tick_origin_bit'],True)
        for kw,k in [({'n':1,'w':0},'measured_insufficient_support'),({'status':'DECLINED_WHILE_AFFORDABLE'},'optional_not_measured'),
                     ({'stock':-1},'supported_missing_truth')]:
            x=score_life(**make_scoring_fixture(**kw));self.assertEqual(x['counts'][k],1)
            self.assertIsNone(x['mean_squared_error_on_same_labeled_rows'])
        with self.assertRaises(ValueError):score_life(**make_scoring_fixture(mode='visible'))


if __name__=='__main__':unittest.main()
