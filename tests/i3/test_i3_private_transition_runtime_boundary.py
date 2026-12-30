"""Negative boundary checks only; no native World constructed or life exposed."""
from unittest import TestCase
from unittest.mock import patch
from types import SimpleNamespace
from tempfile import TemporaryDirectory
from pathlib import Path
from dataclasses import asdict
from i3.modules.genome import midpoint
from i3.modules.world import WorldSpec
from i3.modules.body import BodyLaws
from random import Random
from i3.runtime.life import run_life
from i3.runtime.personal_transition_admission import Review,mint_after_transport_review,PROTOCOL
from i3.runtime.personal_transition_observer import SettlementChain
from i3.runtime.provenance import digest

MODE='dev_personal_transition_visible_v1'
FLAGS={'decision_policy':MODE,'protocol':PROTOCOL,'keep_trace':True,'observer_decision_diagnostics':True,'observer_full_competition':True}
SPEC=WorldSpec('negative-guard-synthetic',3,2,(0,0),(80.,65.,45.,95.,90.))

def fake_world():
    return SimpleNamespace(t=0,body=SPEC.body,pos=SPEC.spawn,inventory={},water={},food={},effects={},dead=(),laws=BodyLaws(),spec=SPEC)

class RuntimeBoundary(TestCase):
    def test_no_ticket_never_constructs_world(self):
        with patch('i3.runtime.life.World',side_effect=AssertionError('World forbidden')) as w:
            with self.assertRaises(PermissionError):run_life(midpoint(),SPEC,300,32,**FLAGS)
            w.assert_not_called()
    def test_foreign_ticket_never_constructs_world(self):
        with patch('i3.runtime.life.World',side_effect=AssertionError('World forbidden')) as w:
            with self.assertRaises(PermissionError):run_life(midpoint(),SPEC,300,32,admission=object(),**FLAGS)
            w.assert_not_called()
    def test_wrong_protocol_observers_or_inputs_rejected_before_world(self):
        r=Review('1'*64,'2'*64,'3'*64,'4'*40,'5'*40,'6'*64,0,100,200,300,'7'*64,'8'*64,32,MODE)
        with TemporaryDirectory() as d:
            ticket=mint_after_transport_review(root=Path(d).resolve(),review=r,expected_review_sha256=digest(asdict(r)))
            for overrides in ({'protocol':'STAGE2'},{'keep_trace':False},{'observer_decision_diagnostics':False},{'observer_full_competition':False},{'observer_resource_acquisition':True},{}):
                with self.subTest(overrides=overrides),patch('i3.runtime.life.World',side_effect=AssertionError('World forbidden')) as w:
                    with self.assertRaises(PermissionError):run_life(midpoint(),SPEC,300,32,admission=ticket,**(FLAGS|overrides))
                    w.assert_not_called()
            self.assertEqual(list(Path(d).iterdir()),[])
    def test_observer_chain_detects_state_info_mutation_and_missing_rows(self):
        m=SimpleNamespace(_personal_epoch=1,_origin_stamp=(1,False),_transition_slots=[(0,False,False)]*8,_transition_cursor=0)
        info={'dev_personal_transition':{'scope':'SYNTHETIC'}}
        for mode in ('state','info','zero'):
            with self.subTest(mode=mode):
                m._personal_epoch=1;info['dev_personal_transition']['scope']='SYNTHETIC'
                c=SettlementChain('a'*64,{'entry_sha256':'b'*64})
                world=fake_world();c.before_decision(m,world,{'body':SPEC.body});c.after_decision(m,info)
                if mode=='state':m._personal_epoch+=1
                if mode=='info':info['dev_personal_transition']['scope']='MUTATED'
                if mode=='zero':
                    with self.assertRaises(RuntimeError):c.finish('c'*64,'censored',1)
                else:
                    with self.assertRaises(RuntimeError):c.after_settlement(m,world,info,1,'c'*64)
    def test_observer_chain_same_state_one_terminal_receipt(self):
        m=SimpleNamespace(_personal_epoch=1,_origin_stamp=(1,False),_transition_slots=[(0,False,False)]*8,_transition_cursor=0)
        c=SettlementChain('a'*64,{'entry_sha256':'b'*64});info={'dev_personal_transition':{'scope':'SYNTHETIC'}}
        world=fake_world();c.before_decision(m,world,{'body':SPEC.body});c.after_decision(m,info);c.after_settlement(m,world,info,1,'c'*64)
        out=c.finish('d'*64,'censored',1)
        self.assertEqual(out['rows'][0]['native_step_head'],'c'*64)
        self.assertEqual(out['rows'][0]['private_state']['stamp'],[1,False])
        self.assertEqual(out['scope'],'INTERNAL_DEV_NO_SCIENTIFIC_VERDICT')
    def test_digest_only_observer_preserves_rng_and_excludes_explicit_mode(self):
        from i3.runtime.personal_transition_observer import state_digest
        a=SimpleNamespace(dev_mode='visible',rng=Random(10),_budget_rng=Random(12),history={'a':1,'b':2})
        b=SimpleNamespace(dev_mode='masked',rng=Random(10),_budget_rng=Random(12),history={'a':1,'b':2})
        w=fake_world();before=a.rng.getstate();self.assertEqual(state_digest(a,w),state_digest(b,w));self.assertEqual(a.rng.getstate(),before)
        b.history={'b':2,'a':1};self.assertNotEqual(state_digest(a,w),state_digest(b,w))
        b.history={'a':1,'b':2};b.rng.random();self.assertNotEqual(state_digest(a,w),state_digest(b,w))
    def test_between_step_state_drift_rejected(self):
        m=SimpleNamespace(_personal_epoch=1,_origin_stamp=(1,False),_transition_slots=[(0,False,False)]*8,_transition_cursor=0)
        c=SettlementChain('a'*64,{'entry_sha256':'b'*64});world=fake_world();info={}
        c.before_decision(m,world,{'body':SPEC.body});c.after_decision(m,info);c.after_settlement(m,world,info,1,'c'*64)
        world.t+=1
        with self.assertRaises(RuntimeError):c.before_decision(m,world,{'body':SPEC.body})
    def test_registered_source_matches_unregistered_direct_methods_except_scope(self):
        from i3.modules.personal_transition_dev_mind import PersonalTransitionDevMind
        from i3.modules.body import CognitiveBudget
        from tools.i3_optional_acquisition_dev.native_transition_consumer_fixture import make,capture
        from i3.runtime.personal_transition_observer import state_digest
        from copy import deepcopy
        for mode in ('visible','masked'):
            old=make(mode);native=PersonalTransitionDevMind(midpoint(),2,mode=mode,observer_full_competition=True)
            native.effects.stats=deepcopy(old.effects.stats);w=fake_world()
            for bit in (False,True,False,True,False):
                c=capture(bit);old.pos=native.pos=(0,0)
                actual=native.decide(c,CognitiveBudget(c['body'],BodyLaws()))
                historical=old.decide(c,CognitiveBudget(c['body'],BodyLaws()))
                # Observer does not consume any random draw or modify decisions.
                before=native.rng.getstate();self.assertEqual(len(state_digest(native,w)),64);self.assertEqual(native.rng.getstate(),before)
                historical[3]['dev_personal_transition']['scope']='INTERNAL_DEV_PERSONAL_TRANSITION_DECISION'
                self.assertEqual(actual,historical)
    def test_runtime_ticket_exact_local_entry_synthetic_manifest_only(self):
        from i3.runtime.personal_transition_admission import enter
        from i3.runtime.provenance import world_snapshot
        from dataclasses import replace
        from i3.modules.genome import digest as gd
        files={'synthetic_not_engine.py':'a'*64};world=world_snapshot(SPEC);g=midpoint()
        m={'schema':'i3-life-manifest/v2','execution_model':'i3-funded-v2','protocol':PROTOCOL,'source':{'files':files,'sha256':digest(files),'git_head':'5'*40,'working_tree_dirty':False},'world':world,'world_sha256':digest(world),'genome':g,'life_seed':300,'horizon':32}
        r=Review('1'*64,'2'*64,'3'*64,'4'*40,'5'*40,digest(files),0,100,200,300,digest(world),gd(g),32,MODE)
        with TemporaryDirectory() as d:
            root=Path(d).resolve()
            def ticket(r):return mint_after_transport_review(root=root,review=r,expected_review_sha256=digest(asdict(r)))
            t=ticket(r);receipt=enter(t,m,MODE);self.assertEqual(receipt['entry']['pre_policy_manifest_sha256'],digest(m));self.assertEqual(receipt['entry']['status'],'ENTRY_BEFORE_WORLD_NO_RETRY')
            self.assertEqual(sorted(x.name for x in (root/r.key()).iterdir()),['CLAIM.json','ENTERED.json'])
            with self.assertRaises(PermissionError):enter(t,m,MODE)
            with self.assertRaises(FileExistsError):enter(ticket(r),m,MODE)
            masked=replace(r,policy='dev_personal_transition_masked_v1')
            with self.assertRaises(FileExistsError):enter(ticket(masked),m,masked.policy)
            bad=replace(r,arm_index=1,horizon=31)
            with self.assertRaises(PermissionError):enter(ticket(bad),m,MODE)
            self.assertFalse((root/bad.key()).exists())
