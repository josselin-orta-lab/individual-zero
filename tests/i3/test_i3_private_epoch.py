"""Synthetic private paid perception epoch and actual native helper allowance."""
import inspect,unittest,copy,json
from i3.modules.body import CognitiveBudget,CognitiveWork,BodyLaws
from tools.i3_optional_acquisition_dev.private_epoch import PaidOriginMemory,OriginObservation,AgeReading,REFRESH_MEMORY,AGE_APPRAISAL,AGE_READ,RefreshFault
from tools.i3_optional_acquisition_dev.optional_gate import Prior,work_add
from tools.i3_optional_acquisition_dev.verify_private_epoch import verify
BASE=CognitiveWork(cycles=3,memory_items=20)
def b(v=90.,e=80.):return CognitiveBudget((e,65.,45.,95.,v),BodyLaws())
def refresh(m,budget,visible=False,bit=None,known=True):return m.refresh(budget,BASE,lambda:OriginObservation(visible,known,bit))['token']
class Epoch(unittest.TestCase):
    def test_paid_epoch_age_excludes_unfunded_decisions_and_no_tick_parameter(self):
        results=[]
        for unpaid in (0,3):
            m=PaidOriginMemory();w=b();refresh(m,w,True,False);self.assertEqual(w.work,work_add(BASE,REFRESH_MEMORY))
            for i in range(unpaid):
                low=b(.01);x=m.refresh(low,BASE,lambda:self.fail('unfunded perception called'));self.assertEqual(x,{'status':'REFRESH_UNFUNDED','token':None});self.assertEqual(low.work,CognitiveWork())
            x=b();refresh(m,x);y=b();token=refresh(m,y);value=m.offer_age(token,y,Prior(.5,1.),reachable=True,mode='visible');self.assertEqual(value['value'],AgeReading(2,False));results.append(value);self.assertEqual(y.work,work_add(work_add(work_add(BASE,REFRESH_MEMORY),AGE_APPRAISAL),AGE_READ));m.close_audit()
        self.assertEqual(results[0],results[1]);self.assertEqual(list(inspect.signature(PaidOriginMemory.refresh).parameters),['self','budget','base_work','perceive'])
    def test_visible_refresh_replaces_stamp_on_paid_epoch_only(self):
        m=PaidOriginMemory();refresh(m,b(),True,False);refresh(m,b());refresh(m,b(),True,True);last=b();token=refresh(m,last);self.assertEqual(m.offer_age(token,last,Prior(.5,1.),reachable=True,mode='visible')['value'],AgeReading(1,True))
    def test_visible_unknown_unreachable_not_optional_payment(self):
        for case in ('visible','unknown','unreachable'):
            m=PaidOriginMemory();w=b()
            if case=='visible':t=refresh(m,w,True,False)
            elif case=='unknown':t=refresh(m,w,known=False)
            else:refresh(m,b(),True,True);t=refresh(m,w)
            self.assertEqual(m.offer_age(t,w,Prior(.5,1.),reachable=case!='unreachable',mode='visible'),{'status':'AGE_OUT_OF_SCOPE','value':None});self.assertEqual(w.work,work_add(BASE,REFRESH_MEMORY));self.assertFalse(m.close_audit()['events'][-1]['source_entered'])
    def test_unfunded_appraisal_unaffordable_purchase_and_affordable_decline(self):
        for v,prior,status,app_paid in ((.16,Prior(.5,1.),'EVALUATION_UNFUNDED',False),(.22,Prior(.5,1.),'MEASUREMENT_UNAFFORDABLE',True),(90.,Prior(1.,1.),'DECLINED_WHILE_AFFORDABLE',True)):
            m=PaidOriginMemory();refresh(m,b(),True,False);w=b(v);t=refresh(m,w);out=m.offer_age(t,w,prior,reachable=True,mode='visible');self.assertEqual(out,{'status':status,'value':None});expect=work_add(BASE,REFRESH_MEMORY);self.assertEqual(w.work,work_add(expect,AGE_APPRAISAL) if app_paid else expect);self.assertFalse(m.close_audit()['events'][-1]['source_entered'])
    def test_hidden_mode_is_same_real_paid_measurement(self):
        work=[];raw=[]
        for mode in ('visible','masked'):
            m=PaidOriginMemory();refresh(m,b(),True,True);w=b();t=refresh(m,w);w.spend(CognitiveWork(memory_items=3));out=m.offer_age(t,w,Prior(.5,1.),reachable=True,mode=mode);self.assertEqual(out['value'],AgeReading(1,True) if mode=='visible' else None);work.append(w.work);audit=m.close_audit();self.assertTrue(audit['events'][-1]['source_entered']);raw.append(audit['events'][-1]['raw_paid_age']);self.assertRaises(ValueError,m.close_audit)
        self.assertEqual(work[0],work[1]);self.assertEqual(raw,[{'paid_perception_epochs':1,'last_retained_bit':True}]*2)
    def test_stale_foreign_and_duplicate_tokens_never_reenter(self):
        m=PaidOriginMemory();w=b();t=refresh(m,w,True,True);x=b();u=refresh(m,x);self.assertRaises(ValueError,m.offer_age,t,w,Prior(.5,1.),reachable=True,mode='visible');self.assertRaises(ValueError,m.offer_age,u,b(),Prior(.5,1.),reachable=True,mode='visible');m.offer_age(u,x,Prior(.5,1.),reachable=True,mode='visible');self.assertRaises(ValueError,m.offer_age,u,x,Prior(.5,1.),reachable=True,mode='masked')
    def test_faulty_paid_perception_burns_and_cannot_continue(self):
        m=PaidOriginMemory();w=b();calls=[]
        def fail():calls.append(w.work);raise RuntimeError('fixture')
        self.assertRaises(RefreshFault,m.refresh,w,BASE,fail);self.assertEqual(calls,[work_add(BASE,REFRESH_MEMORY)]);self.assertRaises(ValueError,m.refresh,b(),BASE,fail);self.assertEqual(len(calls),1);self.assertEqual(m.close_audit()['status'],'STOP_FAULT')
    def test_perception_callback_mutation_or_unpaid_known_claim_rejected(self):
        for kind in ('mutated','foreign-known'):
            m=PaidOriginMemory();w=b()
            def invalid():
                if kind=='mutated':w.spend(CognitiveWork(cycles=1));return OriginObservation(True,True,True)
                return OriginObservation(False,True,None)
            self.assertRaises(RefreshFault,m.refresh,w,BASE,invalid);self.assertEqual(m.close_audit()['status'],'STOP_FAULT')
    def test_cold_reducer_reconstructs_paid_epoch_and_falsifiers(self):
        m=PaidOriginMemory();refresh(m,b(),True,True);m.refresh(b(.01),BASE,lambda:self.fail('unfunded source'));refresh(m,b());w=b();t=refresh(m,w);m.offer_age(t,w,Prior(.5,1.),reachable=True,mode='masked');a=json.loads(json.dumps(m.close_audit()));reduced=verify(a);self.assertEqual(reduced['observed_paid_epoch_ages'],[2]);self.assertEqual(reduced['paid_refreshes'],3);self.assertEqual(reduced['unfunded_refreshes'],1);self.assertEqual(reduced['motor_tick_age'],'NOT_AVAILABLE')
        for mutate in (lambda x:x['events'][-1]['raw_paid_age'].update(paid_perception_epochs=3),lambda x:x['events'][-1].update(consumer_value=x['events'][-1]['raw_paid_age']),lambda x:x['events'][-1]['after']['cumulative_work'].update(cycles=1),lambda x:x['events'][1].update(source_entered=True),lambda x:x['events'][2]['observation'].update(bit=True),lambda x:x.update(status='STOP_FAULT')):
            q=copy.deepcopy(a);mutate(q);self.assertRaises(ValueError,verify,q)
    def test_cold_reducer_all_nonread_dispositions(self):
        for v,prior in ((.16,Prior(.5,1.)),(.22,Prior(.5,1.)),(90.,Prior(1.,1.))):
            m=PaidOriginMemory();refresh(m,b(),True,False);w=b(v);t=refresh(m,w);m.offer_age(t,w,prior,reachable=True,mode='masked');self.assertEqual(verify(m.close_audit())['paid_age_reads'],0)
        m=PaidOriginMemory();w=b();t=refresh(m,w,known=False);m.offer_age(t,w,Prior(.5,1.),reachable=True,mode='visible');self.assertEqual(verify(m.close_audit())['paid_age_reads'],0)
    def test_fixed_fixture_report_exact_and_independent_cold(self):
        from pathlib import Path
        import subprocess,sys
        root=Path(__file__).resolve().parents[2];path=root/'docs/research/studies/i3-private-paid-epoch-dev-20261230/FIXTURE_REPORT.json';raw=path.read_bytes();self.assertEqual(raw,subprocess.check_output([sys.executable,'-B','-m','tools.i3_optional_acquisition_dev.private_epoch_fixture'],cwd=root,timeout=10));cases=json.loads(raw)['cases'];self.assertEqual(len(cases),5);self.assertEqual([verify(c['audit']) for c in cases],[c['cold'] for c in cases])
if __name__=='__main__':unittest.main()
