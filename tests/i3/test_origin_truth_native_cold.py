"""Fabricated native-format cold proof tests; no admitted life or truth data."""
from unittest import TestCase
from copy import deepcopy
from types import SimpleNamespace
from tests.i3.test_i3_private_transition_native_cold import synthetic_native_format,reseal
from tools.i3_history_nonperiodic_support_dev.phase_contract import canon,h,digest
from tools.i3_origin_truth_dev.native_cold import verify_original,TRUTH_POLICY,CONTROL_POLICY
from tools.i3_origin_truth_dev.pair_cold import verify_pair
from i3.runtime.personal_transition_truth_observer import DetachedTruthObserver

def synthetic_truth_pair_arm(truth,unavailable=False):
    out,expected=synthetic_native_format('masked')
    m=out['manifest'];review=expected['review']
    # Format-only fixture: explicit synthetic origin source and no real World
    # state or contemporaneous historic truth is reconstructed.
    m['world']['water']=[[m['world']['spawn'],{'gain':25.,'stock':1,'max_stock':1,'restock_every':0}]]
    m['world_sha256']=digest(m['world'])
    review['world_sha256']=m['world_sha256'];review['arm_index']=2 if truth else 1
    review['policy']=TRUTH_POLICY if truth else CONTROL_POLICY
    claim={'schema':'i3-internal-dev-native-claim/v1','key':digest([review['allocation_sha256'],review['arm_index']]),
           'review':review,'review_sha256':digest(review),'status':'CLAIMED_BEFORE_WORLD_NO_RETRY'}
    identity={k:review[k] for k in ('source_commit','source_sha256','world_sha256','genome_sha256','life_seed','horizon','policy','protocol')}
    entry={'claim_sha256':digest(claim),'actual_identity':identity,'pre_policy_manifest_sha256':digest({k:v for k,v in m.items() if k!='experimental_policy'}),
           'status':'ENTRY_BEFORE_WORLD_NO_RETRY'}
    adm={'claim':claim,'entry':entry,'entry_sha256':digest(entry),'may_retry':False}
    policy={'name':review['policy'],'mode':'masked','scope':'INTERNAL_DEV_NO_SCIENTIFIC_ADMISSION','admission':adm}
    if truth:policy['truth_observer']='ORIGIN_PREDECISION_WORLD_BIT_EXTERNAL_ONLY_V1'
    m['experimental_policy']=policy;out['experimental_policy']=policy;out['manifest_id']=digest(m)
    ctx={'manifest_id':out['manifest_id'],'admission_receipt_sha256':digest(adm)}
    side=out['private_transition_settlement'];side['context']=ctx
    out.update(observer_internal_position=[0,0],outcome_model_sha256='7'*64,spatial_beliefs_sha256='8'*64,
               retained_outcome_learning_updates=1,shadow_discarded_outcome_updates=0)
    reseal(out)
    if truth:
        observer=DetachedTruthObserver(ctx|{'world_sha256':m['world_sha256'],'origin_world':m['world']['spawn']})
        for row in side['rows']:
            t=row['t']
            w=SimpleNamespace(t=t-1,spec=SimpleNamespace(spawn=tuple(m['world']['spawn'])),
                water={} if unavailable else {tuple(m['world']['spawn']):SimpleNamespace(stock=t%2)})
            observer.before(w,t,row);observer.after(row,t)
        out['private_origin_truth_witness']=observer.finish(out['evidence_head'],out['terminal'],out['steps_lived'])
    expected.update(world=m['world'],review=review,local_claim=claim,local_entry=entry,native_raw_sha256=h(canon(out)+b'\n'))
    return out,expected

class NativeTruthFormat(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a,cls.e=synthetic_truth_pair_arm(True)
        cls.b,cls.f=synthetic_truth_pair_arm(False)
    def check(self,out=None,expected=None,repin=False):
        x=self.a if out is None else out; e=deepcopy(self.e if expected is None else expected);b=canon(x)+b'\n'
        if repin:e['native_raw_sha256']=h(b)
        return verify_original(b,e)
    def test_exact_native_truth_and_masked_pair(self):
        a,b=self.check(),self.check(self.b,self.f)
        self.assertEqual(a['origin_truth']['counts']['supported_labeled'],1)
        self.assertIsNone(b['origin_truth'])
        p=verify_pair(canon(self.a)+b'\n',self.e,canon(self.b)+b'\n',self.f)
        self.assertEqual(p['status'],'DEV_MATCHED_MASKED_OBSERVER_PARITY_WITNESSED')
        self.assertEqual(p['truth_report']['scientific_verdict'],'NOT_ISSUED')
    def test_unavailable_complete_witness_no_label(self):
        x,e=synthetic_truth_pair_arm(True,True);v=self.check(x,e)
        self.assertEqual(v['origin_truth']['counts']['supported_missing_truth'],1)
        self.assertEqual(v['origin_truth']['counts']['supported_labeled'],0)
        self.assertIsNone(v['origin_truth']['mean_squared_error_on_same_labeled_rows'])
    def test_sidecar_alias_scope_and_external_hash(self):
        for kind in ('missing','tag','control','bit'):
            if kind=='control':
                x=deepcopy(self.b);x['private_origin_truth_witness']=deepcopy(self.a['private_origin_truth_witness']);e=self.f
            else:
                x=deepcopy(self.a);e=self.e
                if kind=='missing':x.pop('private_origin_truth_witness')
                if kind=='tag':x['manifest']['experimental_policy']['truth_observer']='UNVERIFIED'
                if kind=='bit':x['private_origin_truth_witness']['rows'][-1]['primitive']['origin_wet']=True
            with self.subTest(kind=kind),self.assertRaises((ValueError,KeyError)):self.check(x,e,repin=True)
    def test_observer_state_difference_not_parity(self):
        x=deepcopy(self.b);rows=x['private_transition_settlement']['rows'];rows[1]['post_native_state_sha256']='a'*64;rows[2]['pre_native_state_sha256']='a'*64
        reseal(x);e=deepcopy(self.f);b=canon(x)+b'\n';e['native_raw_sha256']=h(b)
        verify_original(b,e)
        with self.assertRaises(ValueError):verify_pair(canon(self.a)+b'\n',self.e,b,e)
