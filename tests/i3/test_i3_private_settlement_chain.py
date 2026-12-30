from unittest import TestCase
from copy import deepcopy
from tools.i3_optional_acquisition_dev.settlement_chain_fixture import settlement_fixture
from tools.i3_optional_acquisition_dev.verify_settlement_chain import verify,digest,native_step,private_step

def reseal(e):
    """Model a writer who can recompute hashes, not legitimate provenance."""
    c=e['context'];native=c['manifest_id'];cs=digest(c);priv=cs
    for x in e['steps']:
        native=native_step(native,x['record'],x['work'],x['accounting'],x['funding_phases']);x['native_step_head']=native
        priv=private_step(priv,cs,x['record']['t'],native,x['info'],x['private_state'],x['observed_world_accounting']);x['private_step_head']=priv
    native=digest({'previous':native,'terminal':e['native_terminal'],'accounting':e['native_accounting']})
    priv=digest({'previous':priv,'context_sha256':cs,'native_terminal_head':native,'steps_lived':e['steps_lived'],'terminal':e['native_terminal']})
    e['native_head']=native;e['private_head']=priv;return e

class PrivateSettlementChain(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.visible=settlement_fixture('visible');cls.masked=settlement_fixture('masked')
    def check(self,r,base=None):
        b=base or self.visible
        return verify(r,b['context'],b['native_head'],b['private_head'])
    def test_exact_paired_fixture_both_native_debits_and_private_use(self):
        for mode,original in [('visible',self.visible),('masked',self.masked)]:
            v=self.check(original,original);self.assertEqual(v['observed_direct_world_debits'],1);self.assertEqual(v['receipt_semantics']['actual_paid_reads'],1);self.assertEqual(v['receipt_semantics']['changed_branch_mix_scores'],int(mode=='visible'));self.assertEqual(v['native_life'],'NOT_RUN')
        # Same actual six direct-decision work bills and chosen commands.
        for a,b in zip(self.visible['steps'],self.masked['steps']):
            self.assertEqual(a['work'],b['work']);self.assertEqual(a['record']['action'],b['record']['action']);self.assertEqual(a['private_state'],b['private_state'])
    def test_foreign_arm_context_or_head_rejected(self):
        for a,b in [(self.visible,self.masked),(self.masked,self.visible)]:
            with self.assertRaises(ValueError):self.check(a,b)
        with self.assertRaises(ValueError):verify(self.visible,self.visible['context'],self.visible['native_head'],'0'*64)
    def test_original_native_head_does_not_cover_private_info_but_sidecar_does(self):
        r=deepcopy(self.visible);r['steps'][-1]['info']['dev_personal_transition']['optional']['used_p']=.5
        self.assertEqual(r['native_head'],self.visible['native_head'])
        with self.assertRaises(ValueError):self.check(r)
        # Re-sealing all hash links still does not establish semantic validity.
        reseal(r)
        with self.assertRaises(ValueError):self.check(r,r)
    def test_state_snapshot_resealed_tamper(self):
        r=deepcopy(self.visible);r['steps'][3]['private_state']['slots'][0][2]=not r['steps'][3]['private_state']['slots'][0][2]
        reseal(r)
        with self.assertRaises(ValueError):self.check(r,r)
    def test_step_reorder_gap_duplicate_and_truncation(self):
        for mode in ('reorder','gap','duplicate','truncate'):
            r=deepcopy(self.visible)
            if mode=='reorder':r['steps'][0],r['steps'][1]=r['steps'][1],r['steps'][0]
            elif mode=='gap':r['steps'][2]['record']['t']=4
            elif mode=='duplicate':r['steps'][3]=deepcopy(r['steps'][2])
            else:r['steps'].pop();r['steps_lived']-=1
            reseal(r)
            with self.subTest(mode=mode),self.assertRaises(ValueError):self.check(r,r)
    def test_native_decision_payment_and_learning_separate(self):
        for field in ('decision','learning'):
            r=deepcopy(self.visible);r['steps'][-1]['funding_phases'][field]['accounting']['energy']['paid']+=.1;reseal(r)
            with self.subTest(field=field),self.assertRaises(ValueError):self.check(r,r)
    def test_learning_receipt_cannot_replace_actual_decision_bill(self):
        r=deepcopy(self.visible);x=r['steps'][-1];x['funding_phases']['decision'],x['funding_phases']['learning']=x['funding_phases']['learning'],x['funding_phases']['decision'];reseal(r)
        with self.assertRaises(ValueError):self.check(r,r)
    def test_false_observed_world_witness_or_missing_direct_step(self):
        for mode in ('insert','remove','change'):
            r=deepcopy(self.visible)
            if mode=='insert':r['steps'][0]['observed_world_accounting']=r['steps'][0]['funding_phases']['decision']['accounting']
            elif mode=='remove':r['steps'][-1]['observed_world_accounting']=None
            else:r['steps'][-1]['observed_world_accounting']=deepcopy(r['steps'][-1]['observed_world_accounting']);r['steps'][-1]['observed_world_accounting']['energy']['paid']+=.1
            reseal(r)
            with self.subTest(mode=mode),self.assertRaises(ValueError):self.check(r,r)
    def test_terminal_early_or_post_death_rejected(self):
        for mode in ('premature_terminal','postdeath'):
            r=deepcopy(self.visible)
            if mode=='premature_terminal':r['native_terminal']='dead'
            else:r['steps'][2]['record']['dead']=['zero_food']
            reseal(r)
            with self.subTest(mode=mode),self.assertRaises(ValueError):self.check(r,r)
    def test_wrong_cognitive_debit_even_resealed(self):
        r=deepcopy(self.visible);r['steps'][-1]['funding_phases']['decision']['body_after_debit'][4]+=.01;reseal(r)
        with self.assertRaises(ValueError):self.check(r,r)
    def test_scope_and_actual_native_identity_not_claimed(self):
        r=deepcopy(self.visible);r['scope']='ACTUAL_NATIVE_LIFE'
        with self.assertRaises(ValueError):self.check(r,r)
    def test_exact_published_synthetic_bytes_and_external_expected_heads(self):
        import gzip,hashlib,json,sys
        from pathlib import Path
        from tools.i3_optional_acquisition_dev.verify_settlement_chain import canon
        root=Path(__file__).resolve().parents[2]/'docs/research/studies/i3-private-settlement-chain-fixture-20261231'
        pins=json.loads((root/'EXPECTED_HEADS.json').read_text())
        version=f'{sys.version_info.major}{sys.version_info.minor}'
        pin=pins['versions'][version];compressed=(root/pin['filename']).read_bytes()
        self.assertEqual(hashlib.sha256(compressed).hexdigest(),pin['gzip_sha256'])
        raw=gzip.decompress(compressed);self.assertEqual(len(raw),pin['raw_bytes']);self.assertEqual(hashlib.sha256(raw).hexdigest(),pin['raw_sha256'])
        self.assertEqual(raw,canon([self.visible,self.masked])+b'\n')
        rows=json.loads(raw)
        for row,expected in zip(rows,pin['contexts']):
            self.assertEqual(verify(row,expected['context'],expected['native_head'],expected['private_head'])['status'],'SYNTHETIC_FORMAT_VERIFIED')
