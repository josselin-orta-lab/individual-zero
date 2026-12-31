"""Software fixtures only; no authorized native life, reservation, or cohort."""
import copy,sys,unittest
from dataclasses import asdict
from unittest.mock import patch
from i3.modules.genome import midpoint
from i3.modules.body import CognitiveBudget,BodyLaws,CognitiveWork
from i3.modules.world import WorldSpec,World,WaterSource
from i3.modules.personal_temporal_dev_mind import PersonalTemporalDevMind
from i3.runtime import personal_temporal_admission as A,personal_transition_admission as OLD
from i3.runtime.personal_temporal_native_observer import TemporalSettlementChain,snapshot
from i3.runtime.personal_temporal_native_cold import cold_verify,check_receipt
from i3.runtime.personal_transition_truth_observer import DetachedTruthObserver,cold_verify as verify_truth
from i3.runtime.provenance import digest,world_snapshot
from i3.runtime.life import run_life

MAN='a'*64;ADMISSION={'fixture':'not a ticket'};END='b'*64
LAWS=BodyLaws()
def make_mind():return PersonalTemporalDevMind(midpoint(),123,observer_decision_diagnostics=True,observer_full_competition=True)
def cap(body,wet):return {'body':body,'inventory':(),'here':(wet,()),'neighbors':((False,()),(False,()),(False,()),(False,()))}
def receipt_record(t,b,info,action,param,physical,dead=()):
    z=asdict(CognitiveWork());return {'t':t,'info':info,'action':action,'param':param,'dead':list(dead),'body':list(physical),'funding_phases':{'decision':{'work':asdict(b.work),'body_before':list(b.body),'body_after_debit':list(b.remaining)},'learning':{'work':z,'body_before':list(physical),'body_after_debit':list(physical)}}}
def chain_fixture(with_truth=False,unfunded=False):
    # Deliberately fake physical settlement: no World.step, no run_life, no
    # actual admission. Native evidence will later need exact authorized heads.
    body=(0.,65.,45.,95.,0.) if unfunded else (80.,65.,45.,95.,100.)
    spec=WorldSpec('fixture',3,2,(1,0),body,water={(1,0):WaterSource(25.,1,1,0)})
    world=World(spec);m=make_mind();c=TemporalSettlementChain(MAN,ADMISSION);trace=[];heads=[]
    context={'manifest_id':MAN,'admission_receipt_sha256':digest(ADMISSION),'world_sha256':digest(world_snapshot(spec)),'origin_world':[1,0]};truth=DetachedTruthObserver(context) if with_truth else None
    for t in range(1,2 if unfunded else 4):
        capture=world.capture();b=CognitiveBudget(capture['body'],LAWS);c.before_decision(m,world,capture)
        if truth:truth.before(world,t,c.pre)
        a,p,w,info=m.decide(capture,b);c.after_decision(m,info)
        # The synthetic event is explicit and deliberately no World physics.
        world.t+=1;world.body=b.remaining;m.after_temporal_body_settlement();c.after_body(m,world,{'body':world.body,'dead':world.dead})
        native=digest({'synthetic_only':t});c.after_settlement(m,world,info,t,native)
        if truth:truth.after(c.rows[-1],t)
        trace.append(receipt_record(t,b,info,a,p,world.body));heads.append(native)
    witness=c.finish(END,'censored',len(trace));return witness,trace,heads,truth.finish(END,'censored',len(trace)) if truth else None,context

class TemporalNativeDraft(unittest.TestCase):
    def test_guard_refuses_missing_and_legacy_ticket_before_manifest_or_world(self):
        for policy in A.POLICIES:
            for ticket in (None,object.__new__(OLD.Ticket)):
                with self.subTest(policy=policy),patch('i3.runtime.life.build_manifest',side_effect=AssertionError('manifest should not be built')),patch('i3.runtime.life.World',side_effect=AssertionError('world should not open')):
                    with self.assertRaises(PermissionError):run_life({},None,1,1,protocol=A.PROTOCOL,decision_policy=policy,admission=ticket)
    def test_guard_refuses_incomplete_trace_and_foreign_protocol_before_manifest(self):
        fake=object.__new__(A.Ticket)
        with patch('i3.runtime.life.build_manifest',side_effect=AssertionError('manifest should not be built')):
            with self.assertRaises(PermissionError):run_life({},None,1,1,protocol=OLD.PROTOCOL,decision_policy=A.MASKED_POLICY,admission=fake)
            with self.assertRaises(PermissionError):run_life({},None,1,1,protocol=A.PROTOCOL,decision_policy=A.MASKED_POLICY,admission=fake)
    def test_guard_requires_postmortem_digest_before_manifest(self):
        fake=object.__new__(A.Ticket)
        with patch('i3.runtime.life.build_manifest',side_effect=AssertionError('manifest should not be built')):
            with self.assertRaises(PermissionError):run_life({},None,1,1,protocol=A.PROTOCOL,decision_policy=A.MASKED_POLICY,admission=fake,keep_trace=True,observer_decision_diagnostics=True,observer_full_competition=True,observer_mind_digest=False)
    def test_temporal_protocol_cannot_be_used_by_reference(self):
        with patch('i3.runtime.life.build_manifest',side_effect=AssertionError('manifest should not be built')):
            with self.assertRaises(PermissionError):run_life({},None,1,1,protocol=A.PROTOCOL,decision_policy='reference')
    def test_unminted_ticket_cannot_enter_even_with_full_trace_flags(self):
        fake=object.__new__(A.Ticket)
        with patch('i3.runtime.life.build_manifest',return_value={}),patch('i3.runtime.life.World',side_effect=AssertionError('world should not open')):
            with self.assertRaises(PermissionError):run_life({},None,1,1,protocol=A.PROTOCOL,decision_policy=A.MASKED_POLICY,admission=fake,keep_trace=True,observer_decision_diagnostics=True,observer_full_competition=True,observer_mind_digest=True)
    def test_admission_review_policy_and_protocol_separate(self):
        args=dict(allocation_sha256='a'*64,exclusion_sha256='b'*64,binding_sha256='c'*64,marker_commit='d'*40,source_commit='e'*40,source_sha256='f'*64,arm_index=1,world_seed=2,genome_seed=3,life_seed=4,world_sha256='1'*64,genome_sha256='2'*64,horizon=48)
        self.assertEqual(A.Review(**args,policy=A.MASKED_POLICY).protocol,A.PROTOCOL)
        with self.assertRaises(PermissionError):OLD.Review(**args,policy=A.MASKED_POLICY)
        with self.assertRaises(PermissionError):A.Review(**args,policy=OLD.TRUTH_MASKED_POLICY)
        with self.assertRaises(PermissionError):A.Review(**args,policy=A.MASKED_POLICY,protocol=OLD.PROTOCOL)
    def test_synthetic_paid_turn_chain_and_detached_truth_parity(self):
        w,tr,heads,_,ctx=chain_fixture();a,b,h,truth,ctx2=chain_fixture(True);self.assertEqual(w,a);self.assertEqual(tr,b);self.assertEqual(heads,h);self.assertEqual(ctx,ctx2)
        report=cold_verify(w,w['context'],tr,heads,END,'censored',3);self.assertEqual((report['settled_ticks'],report['stored'],report['measured']),(3,3,0));self.assertEqual(verify_truth(truth,ctx,w['rows'],END,'censored',3)['available_truth_bits'],3)
    def test_synthetic_unfunded_turn_advances_only_body_pulse(self):
        w,tr,h,_,_=chain_fixture(unfunded=True);r=w['rows'][0];self.assertEqual(r['before']['slots'],r['after_settlement']['slots']);self.assertEqual(r['after_settlement']['pulse'],1);self.assertEqual(r['storage']['status'],'NO_PROCESSING_BUDGET');self.assertEqual(r['query']['status'],'NOT_OFFERED');self.assertEqual(cold_verify(w,w['context'],tr,h,END,'censored',1)['stored'],0)
    def test_actual_mind_paid_masked_origin_branch_fixture(self):
        m=make_mind()
        for i in range(8):
            m._temporal_memory.store_visible(CognitiveBudget((100.,100.,100.,100.,100.),LAWS),bool(i%2==0));m.after_temporal_body_settlement()
        m.after_temporal_body_settlement();m.pos=(2,0);m.map={(0,0):(True,()),(1,0):(False,()),(2,0):(False,())};m.hist={(0,0):[8,.5,{}],(1,0):[1,0.,{}],(2,0):[1,0.,{}]}
        before=snapshot(m);body=(100.,100.,15.,100.,100.);b=CognitiveBudget(body,LAWS);a,p,w,info=m.decide(cap(body,False),b);r=info['dev_personal_temporal'];q=r['query'];self.assertEqual(q['status'],'MEASURED');self.assertEqual((q['raw_receipt']['elapsed_gap'],q['raw_receipt']['planned_moves'],q['raw_receipt']['arrival_gap'],q['raw_receipt']['support']),(2,2,4,2));self.assertEqual(q['used_p'],q['baseline_p']);self.assertFalse(r['branch_mix']['content_applied']);after=snapshot(m);self.assertEqual(before,after);m.after_temporal_body_settlement();row={'info_sha256':digest(info),'storage':r['storage'],'query':q,'route':{'target':'goto-boire:0,0','travel_moves':2,'travel_sha256':digest([['se_deplacer']]*2),'baseline_p':q['baseline_p']},'before':before,'after_decision':after,'after_settlement':snapshot(m),'physical_body':list(b.remaining),'dead':[]}
        record=receipt_record(10,b,info,a,p,b.remaining);self.assertTrue(check_receipt(row,record)['supported'])
        for key in ('route','body','query','work'):
            rr,rec=copy.deepcopy(row),copy.deepcopy(record)
            if key=='route':rr['route']['travel_moves']=3
            elif key=='body':rr['physical_body'][0]=0
            elif key=='query':rr['query']['raw_receipt']['support']=5
            else:rec['funding_phases']['decision']['work']['cycles']-=1
            with self.subTest(key=key),self.assertRaises(ValueError):check_receipt(rr,rec)
    def test_cold_rejects_wrong_pulse_and_foreign_native_head(self):
        w,tr,h,_,_=chain_fixture()
        bad=copy.deepcopy(w);bad['rows'][1]['after_settlement']['pulse']+=1
        with self.assertRaises(ValueError):cold_verify(bad,w['context'],tr,h,END,'censored',3)
        with self.assertRaises(ValueError):cold_verify(w,w['context'],tr,['e'*64]+h[1:],END,'censored',3)
if __name__=='__main__':unittest.main()
