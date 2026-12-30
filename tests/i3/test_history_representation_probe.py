"""Synthetic direct Mind decisions, no native World, motor step, or life."""
from contextlib import nullcontext
import copy,sys,unittest
from i3.modules.mind import Mind
from i3.modules.genome import midpoint
from i3.modules.body import BodyLaws,CognitiveBudget
from i3.runtime.native_engineering_session import state_hash
from tools.i3_history_representation_probe import HistoryRepresentationProbe,OPTION,work
from tools import i3_history_representation_cold as C

BODY=(80.,65.,45.,95.,100.)
DRY=(False,());WET=(True,())

def fixture(*,observed=True,effects=True,limited=None):
    g=midpoint();m=Mind(g,123456,observer_decision_diagnostics=True,observer_full_competition=True)
    # Declared synthetic learned-effects table, not a prior recovered life.
    if effects:m.effects.observe(('se_deplacer',),[-2.,0.,-1.,0.,0.]);m.effects.observe(('boire',),[-.5,0.,20.,0.,0.])
    seq=[((0,0),WET,BODY,BodyLaws()),((2,0),DRY,BODY,BodyLaws()),((1,0),DRY,BODY,BodyLaws()),((0,0),DRY,BODY,BodyLaws()),((2,0),DRY,BODY,BodyLaws())]
    if limited is not None:
        seq=seq[:2];pos,here,b,laws=seq[1]
        if limited=='unfunded':b=b[:-1]+(.01,)
        else:laws=BodyLaws(energy_per_simulated_step=limited)
        seq[1]=(pos,here,b,laws)
    probe=HistoryRepresentationProbe() if observed else None;trace=[];resource=[];receipts=[]
    with (probe or nullcontext()):
        for i,(pos,here,b,laws) in enumerate(seq,1):
            # Fixture-only explicit coordinate, not a native motor trajectory.
            m.pos=pos;cap={'body':b,'inventory':(),'here':here,'neighbors':(DRY,)*4};budget=CognitiveBudget(b,laws);action,param,w,info=m.decide(cap,budget);receipts.append((action,param,work(w),copy.deepcopy(info),budget.remaining,state_hash(m)))
            # Standalone pure linkage fixture. Full native motor/phase/custody
            # verification is separate and is not claimed by this synthetic test.
            post=seq[i][0] if i<len(seq) else pos;trace.append({'t':i,'pos':list(post),'action':action,'param':param,'option':info['option'],'info':copy.deepcopy(info),'funding_phases':{'decision':{'work':work(w)}}});res=[]
            for x in info['observer']['score_witness']:
                if x['option'] in ('attendre','dormir') or x['option'].startswith(('explorer:','move:')):continue
                res.append({'option':x['option'],'base_return':x['base_return'],'total_score':x['total_score'],'uncertainty':x['uncertainty'],'curiosity_applied':x['curiosity_bonus_applied'],'risk_applied':x['risk_penalty_applied']})
            resource.append({'step':i,'personal_position':list(pos),'capture_here_water':here[0],'decision_funding':info['funding'],'paid_decision_work':work(w),'action':action,'param':param,'chosen_option':info['option'],'paid_resource_scores':res})
    original={'manifest':{'genome':g,'world':{'spawn':[0,0]}},'steps_lived':len(seq),'trace':trace,'observer_resource_acquisition':{'steps':resource}}
    return (probe.rows() if probe else None),original,receipts

class Probe(unittest.TestCase):
    def test_exact_reference_decision_and_rng_state_neutral_on_fixture(self):
        rows,original,after=fixture();_,base,before=fixture(observed=False);self.assertEqual(original,base);self.assertEqual(after,before);self.assertIsNone(sys.getprofile());self.assertEqual(len(rows),5)
        # Visible dry updates retained numeric belief; nonvisible t5 actually
        # consumes a fractional historical probability and unequal branch returns.
        r=rows[4];self.assertEqual(r['before_refresh']['hist_count'],3);self.assertFalse(r['refresh']['target_visible']);self.assertEqual(r['before_refresh']['hist_water_belief'],.5476);self.assertEqual(r['offer']['probability'],.5476);self.assertNotEqual(r['branches'][0]['return_value'],r['branches'][1]['return_value']);self.assertEqual(r['score']['base_return'],.5476*r['branches'][0]['return_value']+(1-.5476)*r['branches'][1]['return_value']);self.assertEqual(r['previous_observation_age_ticks'],1)
        self.assertEqual(rows[1]['presence_reads'][0]['source'],'NONVISIBLE_HISTORY_BELIEF');self.assertEqual(rows[2]['presence_reads'][0]['source'],'VISIBLE_DIRECT_BIT');self.assertEqual(rows[2]['presence_reads'][0]['value'],0.);self.assertEqual(rows[2]['previous_observation_age_ticks'],2);self.assertEqual(rows[2]['before_refresh']['map_water'],True);self.assertEqual(rows[2]['refresh']['map_water'],False)
        q=C.validate(rows,original);self.assertEqual(q['counts']['nonvisible_paid_score_rows'],2);self.assertEqual(q['counts']['nonvisible_fractional_belief_score_rows'],1);self.assertEqual(q['counts']['unequal_branch_return_scores'],2);self.assertEqual(q['scientific_verdict'],'NOT_ISSUED')
    def test_unfunded_preexisting_visibility_not_a_fresh_frame(self):
        rows,orig,after=fixture(effects=False,limited='unfunded');_,base,before=fixture(observed=False,effects=False,limited='unfunded');self.assertEqual(orig,base);self.assertEqual(after,before);r=rows[1];self.assertEqual(r['funding'],'NO_PROCESSING_BUDGET');self.assertIsNone(r['refresh']);self.assertTrue(r['before_refresh']['target_visible']);self.assertEqual(r['before_refresh'],r['after_decision']);self.assertEqual(r['last_paid_observation_after'],1);self.assertIsNone(r['score']);C.validate(rows,orig)
    def test_partial_target_branches_stay_paid_no_score(self):
        for cost,expected in ((1.0,[True,False]),(1.1,[False]),(1.3,[])):
            with self.subTest(cost=cost):
                rows,original,after=fixture(effects=False,limited=cost);_,_,before=fixture(observed=False,effects=False,limited=cost);self.assertEqual(after,before);r=rows[1];self.assertIsNotNone(r['offer']);self.assertEqual([x['complete'] for x in r['branches']],expected);self.assertIsNone(r['score']);self.assertFalse(r['target_admitted']);self.assertTrue(all('return_value' not in x for x in r['branches'] if not x['complete']));C.validate(rows,original)
    def test_existing_profiler_and_exception_refuse(self):
        def other(*args):pass
        sys.setprofile(other)
        try:
            with self.assertRaises(PermissionError):
                with HistoryRepresentationProbe():pass
            self.assertIs(sys.getprofile(),other)
        finally:sys.setprofile(None)
        p=HistoryRepresentationProbe();m=Mind(midpoint(),123456,observer_decision_diagnostics=True,observer_full_competition=True);cap={'body':BODY,'inventory':(),'here':WET,'neighbors':(DRY,)*4}
        with self.assertRaisesRegex(RuntimeError,'fixture stop'):
            with p:
                m.decide(cap,CognitiveBudget(BODY,BodyLaws()));raise RuntimeError('fixture stop')
        self.assertIsNone(sys.getprofile());self.assertRaises(PermissionError,p.rows)
    def test_no_hidden_prior_or_second_mind(self):
        m=Mind(midpoint(),123456,observer_decision_diagnostics=True,observer_full_competition=True);cap={'body':BODY,'inventory':(),'here':WET,'neighbors':(DRY,)*4};m.perceive(cap,0.)
        with self.assertRaisesRegex(PermissionError,'fresh birth'):
            with HistoryRepresentationProbe():m.decide(cap,CognitiveBudget(BODY,BodyLaws()))
        self.assertIsNone(sys.getprofile())
        m=Mind(midpoint(),123456,observer_decision_diagnostics=True,observer_full_competition=True);n=Mind(midpoint(),123456,observer_decision_diagnostics=True,observer_full_competition=True)
        with self.assertRaisesRegex(PermissionError,'multiple/foreign'):
            with HistoryRepresentationProbe():
                m.decide(cap,CognitiveBudget(BODY,BodyLaws()));n.decide(cap,CognitiveBudget(BODY,BodyLaws()))
        self.assertIsNone(sys.getprofile())
    def test_cold_mutation_and_wrong_scope_falsifiers(self):
        rows,orig,_=fixture()
        for mutation in (lambda q:q[4].update(previous_observation_age_ticks=99),lambda q:q[4]['before_refresh'].update(hist_water_belief=.8),lambda q:q[4]['presence_reads'][0].update(value=.1),lambda q:q[4]['branches'][1]['work_delta'].update(simulated_steps=1),lambda q:q[4]['score'].update(actual_mixed_return=.4),lambda q:q[4].update(scope='NATIVE_EVIDENCE_ATTESTED'),lambda q:q.pop()):
            q=copy.deepcopy(rows);mutation(q);self.assertRaises((ValueError,KeyError),C.validate,q,orig)
        for mutation in (lambda q:q['trace'][4]['info']['observer']['score_witness'].remove(next(x for x in q['trace'][4]['info']['observer']['score_witness'] if x['option']==OPTION)),lambda q:q['observer_resource_acquisition']['steps'][0].update(capture_here_water=False),lambda q:q['trace'][4]['funding_phases']['decision']['work'].update(cycles=99)):
            q=copy.deepcopy(orig);mutation(q);self.assertRaises((ValueError,KeyError),C.validate,rows,q)

if __name__=='__main__':unittest.main()
