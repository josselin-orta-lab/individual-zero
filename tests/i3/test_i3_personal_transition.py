"""Bounded paid personal transition store, synthetic only."""
import unittest,copy,json
from i3.modules.body import CognitiveBudget,CognitiveWork,BodyLaws
from tools.i3_optional_acquisition_dev.personal_transition import PaidTransitionTable,Transition,GapQuery,STORE,APPRAISAL,SCAN,CAPACITY
from tools.i3_optional_acquisition_dev.optional_gate import Prior,work_add

def b(v=90.,e=80.):return CognitiveBudget((e,65.,45.,95.,v),BodyLaws())
def store(m,gap,prev,bit):
    w=b();self_token=object();out=m.record(self_token,w,direct_paid_visible=True,previous_paid_stamp=True,source=lambda:Transition(gap,prev,bit));assert out=='STORED' and w.work==STORE
class TransitionFixture(unittest.TestCase):
    def test_exact_gap_and_last_bit_no_substitution_or_smoothing(self):
        m=PaidTransitionTable()
        for row in [(2,False,True),(2,False,False),(1,False,True),(2,True,True)]:store(m,*row)
        w=b();q=m.estimate(object(),w,Prior(.5,1.),eligible=True,mode='visible',query_source=lambda:GapQuery(2,False));v=q['value'];self.assertEqual(w.work,work_add(APPRAISAL,SCAN));self.assertEqual((v['support_count'],v['wet_count'],v['probability'],v['slots_inspected']),(2,1,.5,8));self.assertEqual(v['target'],'PERSONALLY_RETAINED_NEXT_OBSERVATION_AT_EXACT_PAID_GAP')
        q=m.estimate(object(),b(),Prior(.5,1.),eligible=True,mode='visible',query_source=lambda:GapQuery(2,True));self.assertEqual(q['value']['support_count'],1);self.assertIsNone(q['value']['probability']);self.assertEqual(q['value']['support_status'],'INSUFFICIENT_PERSONAL_MATCHES')
    def test_ring_eviction_actual_fixed_scan(self):
        m=PaidTransitionTable();store(m,2,False,True)
        for i in range(CAPACITY):store(m,2,False,False)
        q=m.estimate(object(),b(),Prior(.5,1.),eligible=True,mode='visible',query_source=lambda:GapQuery(2,False))['value'];self.assertEqual((q['support_count'],q['wet_count'],q['probability']),(8,0,0.))
    def test_unfunded_or_ineligible_storage_never_calls_supplier(self):
        m=PaidTransitionTable();w=b(.01);self.assertEqual(m.record(object(),w,direct_paid_visible=True,previous_paid_stamp=True,source=lambda:self.fail('unfunded storage source')),'STORE_UNFUNDED');self.assertEqual(w.work,CognitiveWork());w=b();self.assertEqual(m.record(object(),w,direct_paid_visible=False,previous_paid_stamp=True,source=lambda:self.fail('ineligible storage source')),'STORE_OUT_OF_SCOPE');self.assertEqual(w.work,CognitiveWork());self.assertIsNone(m.estimate(object(),b(),Prior(.5,1.),eligible=True,mode='visible',query_source=lambda:GapQuery(2,False))['value']['probability'])
    def test_nonread_dispositions_do_not_enter_query(self):
        for v,prior,status,app_paid in ((.01,Prior(.5,1.),'EVALUATION_UNFUNDED',False),(.07,Prior(.5,1.),'MEASUREMENT_UNAFFORDABLE',True),(90.,Prior(1.,1.),'DECLINED_WHILE_AFFORDABLE',True)):
            m=PaidTransitionTable();w=b(v);out=m.estimate(object(),w,prior,eligible=True,mode='masked',query_source=lambda:self.fail('nonread query'));self.assertEqual(out,{'status':status,'value':None});self.assertEqual(w.work,APPRAISAL if app_paid else CognitiveWork())
    def test_visible_masked_equal_work_and_actual_paid_query(self):
        rows=[]
        for mode in ('visible','masked'):
            m=PaidTransitionTable();store(m,2,False,True);store(m,2,False,False);w=b();w.spend(CognitiveWork(memory_items=3));before=w.work;calls=[]
            out=m.estimate(object(),w,Prior(.5,1.),eligible=True,mode=mode,query_source=lambda:calls.append(w.work) or GapQuery(2,False));self.assertEqual(calls,[work_add(work_add(before,APPRAISAL),SCAN)]);self.assertEqual(out['value']['probability'] if out['value'] is not None else None,.5 if mode=='visible' else None);a=m.close_audit();self.assertTrue(a['events'][-1]['source_entered']);rows.append((w.work,a['events'][-1]['raw']))
        self.assertEqual(rows[0],rows[1])
    def test_duplicate_occurrences_and_fault_stop(self):
        m=PaidTransitionTable();t=object();w=b();m.record(t,w,direct_paid_visible=True,previous_paid_stamp=True,source=lambda:Transition(2,False,True));self.assertRaises(ValueError,m.record,t,b(),direct_paid_visible=True,previous_paid_stamp=True,source=lambda:self.fail('duplicate'));self.assertRaises(ValueError,m.estimate,t,b(),Prior(.5,1.),eligible=True,mode='visible',query_source=lambda:self.fail('recorded occurrence cannot purchase read'));q=object();m.estimate(q,b(),Prior(.5,1.),eligible=True,mode='visible',query_source=lambda:GapQuery(2,False));self.assertRaises(ValueError,m.estimate,q,b(),Prior(.5,1.),eligible=True,mode='masked',query_source=lambda:self.fail('duplicate'))
        m=PaidTransitionTable();w=b();self.assertRaises(RuntimeError,m.record,object(),w,direct_paid_visible=True,previous_paid_stamp=True,source=lambda:(_ for _ in ()).throw(RuntimeError('fault')));self.assertEqual(w.work,STORE);self.assertRaises(ValueError,m.estimate,object(),b(),Prior(.5,1.),eligible=True,mode='visible',query_source=lambda:GapQuery(2,False));self.assertEqual(m.close_audit()['status'],'STOP_FAULT')
    def test_independent_cold_ring_and_falsifiers(self):
        from tools.i3_optional_acquisition_dev.verify_personal_transition import verify
        m=PaidTransitionTable();store(m,2,False,True)
        for _ in range(8):store(m,2,False,False)
        m.estimate(object(),b(),Prior(.5,1.),eligible=True,mode='masked',query_source=lambda:GapQuery(2,False));a=json.loads(json.dumps(m.close_audit()));x=verify(a);self.assertEqual(x['recorded_transitions'],9);self.assertEqual(x['support_counts'],[8]);self.assertEqual(a['events'][-1]['raw']['probability'],0.)
        for mutate in (lambda x:x['events'][-1]['raw'].update(wet_count=1),lambda x:x['events'][-1]['raw'].update(support_count=9),lambda x:x['events'][-1].update(consumer_value=x['events'][-1]['raw']),lambda x:x['events'][-1]['after']['cumulative_work'].update(memory_items=2),lambda x:x['events'][1]['transition'].update(paid_epoch_gap=1),lambda x:x.update(status='STOP_FAULT')):
            y=copy.deepcopy(a);mutate(y);self.assertRaises(ValueError,verify,y)
    def test_cold_insufficient_not_dry_and_nonread_paths(self):
        from tools.i3_optional_acquisition_dev.verify_personal_transition import verify
        m=PaidTransitionTable();store(m,1,True,False);m.record(object(),b(.01),direct_paid_visible=True,previous_paid_stamp=True,source=lambda:self.fail('no payment'));m.record(object(),b(),direct_paid_visible=False,previous_paid_stamp=True,source=lambda:self.fail('no eligibility'));m.estimate(object(),b(),Prior(.5,1.),eligible=True,mode='visible',query_source=lambda:GapQuery(1,True));m.estimate(object(),b(),Prior(1.,1.),eligible=True,mode='visible',query_source=lambda:self.fail('refused'));m.estimate(object(),b(.07),Prior(.5,1.),eligible=True,mode='masked',query_source=lambda:self.fail('unaffordable'));a=m.close_audit();self.assertEqual(verify(a)['support_counts'],[1]);self.assertIsNone(a['events'][3]['raw']['probability'])
    def test_fixed_report_exact_engine_free_cold(self):
        import subprocess,sys
        from pathlib import Path
        from tools.i3_optional_acquisition_dev.verify_personal_transition import verify
        root=Path(__file__).resolve().parents[2];p=root/'docs/research/studies/i3-personal-observed-transition-dev-20261230/FIXTURE_REPORT.json';raw=p.read_bytes();self.assertEqual(raw,subprocess.check_output([sys.executable,'-B','-m','tools.i3_optional_acquisition_dev.personal_transition_fixture'],cwd=root,timeout=10));x=json.loads(raw);self.assertEqual(len(x['cases']),7);self.assertEqual([verify(c['audit']) for c in x['cases']],[c['cold'] for c in x['cases']])
if __name__=='__main__':unittest.main()
