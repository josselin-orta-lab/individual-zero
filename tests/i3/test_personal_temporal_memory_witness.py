"""Synthetic independent witness reducer; no World or native life imported."""
import copy,unittest
from dataclasses import asdict
from i3.modules.body import CognitiveBudget,BodyLaws,CognitiveWork
from i3.modules.personal_temporal_memory import PersonalTemporalMemory,STAMP_WORK,SCAN_WORK,APPRAISAL_WORK
from i3.runtime.personal_temporal_memory_witness import validate_chain,validate_step,STAMP,SCAN,APPRAISAL,FIELDS

def snap(m):return {'pulse':m._pulse,'slots':[list(v) if v is not None else None for v in m._slots],'cursor':m._cursor,'latest':m._latest}
def fixture():
    m=PersonalTemporalMemory();rows=[]
    for i in range(10):
        b=CognitiveBudget((100.,100.,100.,100.,100.),BodyLaws());start=snap(m);wb=asdict(b.work);bit=(i%2==0) if i<8 else None
        st=m.store_visible(b,bit) if bit is not None else 'NO_VISIBLE_OBSERVATION';wa=asdict(b.work);before_query=asdict(b.work)
        if i>=8:
            q=m.measure_masked(b,.5,2.,lambda:2);query={'status':q.status.name,'work_before':before_query,'work_after':asdict(b.work),'baseline_p':q.baseline_p,'used_p':q.used_p,'raw_receipt':asdict(q.raw_receipt) if q.raw_receipt else None}
        else:query={'status':'NOT_OFFERED','work_before':before_query,'work_after':before_query,'baseline_p':None,'used_p':None,'raw_receipt':None}
        after=snap(m);m.after_body_settlement();rows.append({'settlement_id':format(i+1,'064x'),'before':start,'after_decision':after,'after_settlement':snap(m),'storage':{'status':st,'visible_bit':bit,'work_before':wb,'work_after':wa},'query':query})
    return rows
class TemporalWitness(unittest.TestCase):
    def test_literal_independent_prices_match_component(self):
        self.assertEqual(tuple(asdict(STAMP_WORK)[k] for k in FIELDS),STAMP);self.assertEqual(tuple(asdict(SCAN_WORK)[k] for k in FIELDS),SCAN);self.assertEqual(tuple(asdict(APPRAISAL_WORK)[k] for k in FIELDS),APPRAISAL)
    def test_actual_component_fixture_and_independent_pair_reducer(self):
        r=validate_chain(fixture());self.assertEqual((r['steps'],r['stored'],r['measured'],r['supported']),(10,8,2,2));self.assertIn('FIXTURE_ONLY',r['scope'])
    def test_wrong_pulse_or_duplicate_settlement_rejected(self):
        for kind in ('early','no_advance','double','duplicate','continuity'):
            rows=fixture()
            if kind=='early':rows[0]['after_decision']['pulse']+=1
            elif kind=='no_advance':rows[0]['after_settlement']['pulse']-=1
            elif kind=='double':rows[0]['after_settlement']['pulse']+=1
            elif kind=='duplicate':rows[1]['settlement_id']=rows[0]['settlement_id']
            else:rows[1]['before']['latest']=None
            with self.subTest(kind=kind),self.assertRaises(ValueError):validate_chain(rows)
    def test_unpaid_or_fabricated_stamp_rejected(self):
        for kind in ('free_store','invented_bit','store_without_visibility'):
            rows=fixture();r=rows[0]
            if kind=='free_store':r['storage']['work_after']=r['storage']['work_before']
            elif kind=='invented_bit':r['after_decision']['slots'][0][1]=False
            else:r['storage']['status']='NO_VISIBLE_OBSERVATION';r['storage']['visible_bit']=None
            with self.subTest(kind=kind),self.assertRaises(ValueError):validate_chain(rows)
    def test_unpaid_query_fabricated_support_and_policy_gain_rejected(self):
        for kind in ('bill','support','future','visible','policy','pair_count'):
            rows=fixture();r=rows[-1]
            if kind=='bill':r['query']['work_after']=r['query']['work_before']
            elif kind=='support':r['query']['raw_receipt']['support']+=1
            elif kind=='future':r['query']['raw_receipt']['arrival_gap']+=1
            elif kind=='visible':r['storage']['status']='STAMP_UNFUNDED';r['storage']['visible_bit']=True
            elif kind=='policy':r['query']['used_p']=.9
            else:r['query']['raw_receipt']['pairs_inspected']=27
            with self.subTest(kind=kind),self.assertRaises(ValueError):validate_chain(rows)
    def test_unoffered_query_does_not_invent_baseline(self):
        rows=fixture();rows[0]['query']['baseline_p']=.5;rows[0]['query']['used_p']=.5
        with self.assertRaises(ValueError):validate_chain(rows)
    def test_no_query_offer_after_visible_stamp(self):
        rows=fixture();q=rows[0]['query'];q['status']='EVALUATION_UNFUNDED';q['baseline_p']=.5;q['used_p']=.5
        with self.assertRaises(ValueError):validate_chain(rows)
    def test_unfunded_inactive_turn_still_requires_pulse(self):
        z=asdict(CognitiveWork());a={'pulse':0,'slots':[None]*8,'cursor':0,'latest':None};c=a|{'pulse':1}; storage={'status':'NO_PROCESSING_BUDGET','visible_bit':None,'work_before':z,'work_after':z};q={'status':'NOT_OFFERED','work_before':z,'work_after':z,'baseline_p':None,'used_p':None,'raw_receipt':None};self.assertFalse(validate_step(a,a,c,storage,q)['measured']);
        with self.assertRaises(ValueError):validate_step(a,a,a,storage,q)
if __name__=='__main__':unittest.main()
