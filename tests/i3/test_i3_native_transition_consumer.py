"""Direct native decisions on synthetic input; no run_life or registered policy."""
import copy,unittest
from unittest.mock import patch
from i3.modules.body import CognitiveBudget,CognitiveWork,CognitiveFundingError,BodyLaws,cognitive_cost
from i3.modules.genome import midpoint
from i3.modules.mind import Mind
from i3.modules.world import World,WorldSpec
from tools.i3_optional_acquisition_dev.personal_transition_mind import ExperimentalPersonalTransitionMind,PRIVATE_REFRESH,STORE,APPRAISAL,SCAN,add,TARGET

def mind(mode):
    m=Mind(midpoint(),2,observer_full_competition=True) if mode=='native' else ExperimentalPersonalTransitionMind(midpoint(),2,mode=mode,observer_full_competition=True)
    # Synthetic prior personal effect observations, not lived training or science.
    for key,delta in [(('boire',),(-.5,-.2,25.,0.,0.)),(('se_deplacer',),(-2.,-.2,-.4,0.,0.)),(('dormir',),(3.,-.3,-.4,0.,4.)),(('attendre',),(-.35,-.2,-.4,0.,0.))]:m.effects.observe(key,delta)
    return m

def cap(bit=False,v=100.,e=80.,water=45.,west=False):return {'body':(e,65.,water,95.,v),'here':(bit,()),'neighbors':((False,()),(False,()),(False,()),(west,())),'inventory':()}
def run(m,c,pos):
    m.pos=pos # synthetic pose supplied by test, not a physical trajectory
    b=CognitiveBudget(c['body'],BodyLaws());r=m.decide(c,b);assert r[2]==b.work;return r

def prepare(m):
    rr=[]
    for bit in (False,True,False,True,False):rr.append(run(m,cap(bit), (0,0)))
    return rr

def receipt(r):return r[3]['dev_personal_transition']
def score(r):return next(x for x in r[3]['observer']['score_witness'] if x['option']==TARGET)
def native_snapshot(m):return copy.deepcopy((m.map,m.hist,m.visible,m.tokens,m.external,m.intention,m.acc,m.last,m.effects.stats,m.values,m.rng.getstate(),m._budget_rng.getstate()))
class Consumer(unittest.TestCase):
    def test_reference_copy_identical_to_actual_reference(self):
        a= mind('native');b=mind('reference')
        for c,p in [(cap(False),(0,0)),(cap(True),(0,0)),(cap(False),(1,0)),(cap(False),(2,0)),(cap(False,v=.01),(2,0)),(cap(False,v=.17),(2,0))]:
            self.assertEqual(run(a,c,p),run(b,c,p));self.assertEqual(native_snapshot(a),native_snapshot(b))
    def test_real_native_rollout_mix_consumes_only_paid_supported_visible(self):
        a,b=mind('visible'),mind('masked');prepare(a);prepare(b);self.assertEqual(native_snapshot(a),native_snapshot(b));r=run(a,cap(),(2,0));s=run(b,cap(),(2,0));x,y=receipt(r)['optional'],receipt(s)['optional'];self.assertEqual(x['status'],y['status']);self.assertEqual(x['status'],'MEASURED');self.assertEqual(x['raw_paid_estimate'],y['raw_paid_estimate']);self.assertEqual(x['raw_paid_estimate']['support'],2);self.assertEqual(x['raw_paid_estimate']['probability'],1.);self.assertEqual(x['work_before'],y['work_before']);self.assertEqual(x['work_after'],y['work_after']);self.assertEqual(x['success_return'],y['success_return']);self.assertEqual(x['failure_return'],y['failure_return']);self.assertNotEqual(x['success_return'],x['failure_return']);self.assertEqual(x['baseline_p'],y['baseline_p']);self.assertEqual(x['used_p'],1.);self.assertEqual(y['used_p'],y['baseline_p']);self.assertIsNone(y['delivered_p']);self.assertTrue(x['content_applied']);self.assertFalse(y['content_applied']);self.assertEqual(score(r)['base_return'],x['used_p']*x['success_return']+(1-x['used_p'])*x['failure_return']);self.assertEqual(score(s)['base_return'],y['baseline_mixed_return']);self.assertNotEqual(score(r)['base_return'],score(s)['base_return']);self.assertEqual([q for q in r[3]['observer']['score_witness'] if q['option']!=TARGET],[q for q in s[3]['observer']['score_witness'] if q['option']!=TARGET])
    def test_true_paid_query_without_support_explicit_baseline_fallback(self):
        m=mind('visible');prepare(m);run(m,cap(),(2,0));r=run(m,cap(),(2,0));x=receipt(r)['optional'];self.assertEqual(x['status'],'MEASURED');self.assertEqual(x['raw_paid_estimate']['paid_epoch_gap'],2);self.assertEqual(x['raw_paid_estimate']['support'],0);self.assertIsNone(x['raw_paid_estimate']['probability']);self.assertIsNone(x['delivered_p']);self.assertEqual(x['used_p'],x['baseline_p']);self.assertEqual(x['consumed_mixed_return'],x['baseline_mixed_return'])
    def test_never_offer_suppressed_origin_or_visible_candidate(self):
        m=mind('visible');run(m,cap(False),(0,0));r=run(m,cap(False),(2,0));self.assertEqual(receipt(r)['target'],'TARGET_NOT_OFFERED');self.assertNotIn('optional',receipt(r));m=mind('visible');run(m,cap(True),(0,0));r=run(m,cap(False,west=True),(1,0));self.assertEqual(receipt(r)['target'],'NOT_NONVISIBLE_KNOWN_ORIGIN');self.assertNotIn('optional',receipt(r))
    def test_unfunded_processing_does_not_increment_private_clock(self):
        m=mind('visible');run(m,cap(True),(0,0));r=run(m,cap(False,v=.01),(2,0));self.assertEqual(receipt(r)['refresh'],'UNFUNDED');self.assertEqual(r[2],CognitiveWork());self.assertEqual(m._personal_epoch,1);self.assertEqual(m._origin_stamp,(1,True))
    def test_unfunded_optional_storage_does_not_freeze_paid_stamp(self):
        m=mind('visible');run(m,cap(True),(0,0));r=run(m,cap(False,v=.17),(0,0));self.assertEqual(receipt(r)['memory']['storage_status'],'STORE_UNFUNDED');self.assertEqual(m._origin_stamp,(2,False));r=run(m,cap(True),(0,0));self.assertEqual(receipt(r)['memory']['stored_transition'],[1,False,True]);self.assertEqual(m._transition_cursor,1)
    def test_partial_target_failure_branch_never_buys_read(self):
        m=mind('visible');prepare(m);original=m.simulate;target_seen=False
        def simulate(body,plan,h,budget):
            nonlocal target_seen
            if target_seen:
                budget.spend(CognitiveWork(simulated_steps=1));raise CognitiveFundingError('fixture partial failure branch')
            r=original(body,plan,h,budget)
            if plan==[('se_deplacer',),('se_deplacer',),('boire',)]:target_seen=True
            return r
        with patch.object(m,'simulate',side_effect=simulate):r=run(m,cap(),(2,0))
        self.assertTrue(target_seen);self.assertEqual(receipt(r)['target'],'TARGET_OFFERED_NOT_SCORED');self.assertNotIn('optional',receipt(r));self.assertFalse(any(q['option']==TARGET for q in r[3]['observer']['score_witness']));self.assertGreater(r[2].simulated_steps,1)
    def test_genuine_funded_but_truncated_resource_plan_no_optional_query(self):
        m=mind('visible');prepare(m);run(m,cap(),(1,0));run(m,cap(),(2,0));r=run(m,cap(v=8.6),(3,0));self.assertEqual(receipt(r)['target'],'RESOURCE_SIMULATION_UNREACHED');self.assertNotIn('optional',receipt(r));self.assertIsNotNone(score(r));self.assertEqual(r[3]['horizon'],2)
    def test_actual_single_world_settlement_of_native_selected_command(self):
        for mode in ('visible','masked'):
            m=mind(mode);prepare(m);w=World(WorldSpec('synthetic-transition-decision-settlement',5,3,(2,1),cap()['body']));m.pos=(2,0);b=CognitiveBudget(w.body,w.laws);action,param,work,info=m.decide(w.capture(),b);self.assertEqual(work,b.work);self.assertEqual(info['dev_personal_transition']['world_settlement'],'NOT_ESTABLISHED');self.assertEqual(info['dev_personal_transition']['optional']['status'],'MEASURED');out=w.step(action,param,work);self.assertEqual(w.t,1)
            for k,price in zip(('energy','vigilance'),cognitive_cost(w.laws,work)):
                self.assertEqual(out['cognitive_accounting'][k]['paid'],price);self.assertEqual(out['cognitive_accounting'][k]['unpaid'],0.)
    def test_voluntary_decline_preserves_existing_mix(self):
        m=mind('visible');prepare(m);r=run(m,cap(water=80.),(2,0));x=receipt(r)['optional'];self.assertEqual(x['status'],'DECLINED_WHILE_AFFORDABLE');self.assertFalse(x['source_entered']);self.assertEqual(x['used_p'],x['baseline_p']);self.assertEqual(score(r)['base_return'],x['baseline_mixed_return'])
    def test_independent_cold_decision_and_world_receipt_falsifiers(self):
        import json
        from tools.i3_optional_acquisition_dev.native_transition_consumer_fixture import report
        from tools.i3_optional_acquisition_dev.verify_native_transition_consumer import verify
        x=json.loads(json.dumps(report()));a,b=x['cases'];self.assertEqual(a['cold']['content_applied_scores'],1);self.assertEqual(a['cold']['changed_branch_mix_scores'],1);self.assertEqual(b['cold']['content_applied_scores'],0);self.assertEqual(a['cold']['direct_world_settlements'],1);self.assertEqual(b['cold']['direct_world_settlements'],1)
        for mutate in (lambda r:r[-1]['info']['dev_personal_transition']['optional']['raw_paid_estimate'].update(support=3),lambda r:r[-1]['info']['dev_personal_transition']['optional'].update(used_p=.2),lambda r:r[-1]['info']['dev_personal_transition']['optional'].update(consumed_mixed_return=0.),lambda r:r[1]['info']['dev_personal_transition']['memory'].update(paid_epoch=9),lambda r:r[-1]['world_accounting']['energy'].update(paid=0.),lambda r:r[-1]['info']['observer']['score_witness'].clear(),lambda r:r[-1]['work'].update(memory_items=0)):
            rows=copy.deepcopy(a['rows']);mutate(rows);self.assertRaises(ValueError,verify,rows)
    def test_fixed_versioned_reports_and_fresh_engine_free_cold_fixture(self):
        import json,subprocess,sys,hashlib
        from pathlib import Path
        from tools.i3_optional_acquisition_dev.verify_native_transition_consumer import verify
        root=Path(__file__).resolve().parents[2];doc=root/'docs/research/studies/i3-native-transition-consumer-fixture-20261230';digests={'311': '9f5debdc50f219e3a229c081e0846204e908a678cf5922dd0019108aa3d8b8ce', '312': 'aff68505dfb362b22955f57d51a38d78c94fce982187fb1952e28df0a5d41131'};fixed=[]
        for version,sha in digests.items():
            raw=(doc/f'FIXTURE_REPORT_{version}.json').read_bytes();self.assertEqual(hashlib.sha256(raw).hexdigest(),sha);x=json.loads(raw);self.assertEqual([verify(c['rows']) for c in x['cases']],[c['cold'] for c in x['cases']]);fixed.append(x)
        fresh=json.loads(subprocess.check_output([sys.executable,'-B','-m','tools.i3_optional_acquisition_dev.native_transition_consumer_fixture'],cwd=root,timeout=10));self.assertEqual([verify(c['rows']) for c in fresh['cases']],[c['cold'] for c in fresh['cases']]);self.assertEqual([c['cold'] for c in fixed[0]['cases']],[c['cold'] for c in fixed[1]['cases']]);self.assertEqual([c['cold'] for c in fresh['cases']],[c['cold'] for c in fixed[0]['cases']])
        # Distinct exact interpreter artifacts are preserved; never round away
        # reference floating differences to assert raw cross-version parity.
        for c0,c1 in zip(fixed[0]['cases'],fixed[1]['cases']):
            self.assertEqual([(r['action'],r['param'],r['work'],r['world_accounting']) for r in c0['rows']],[(r['action'],r['param'],r['work'],r['world_accounting']) for r in c1['rows']])
if __name__=='__main__':unittest.main()
