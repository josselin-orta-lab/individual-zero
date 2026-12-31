"""Supplied synthetic physical events only; never call World.step or run_life."""
import copy,unittest
from dataclasses import asdict
from i3.modules.genome import midpoint
from i3.modules.body import CognitiveBudget,BodyLaws,CognitiveWork
from i3.modules.world import WorldSpec,World,WaterSource
from i3.modules.personal_perceptual_feedback_dev_mind import PersonalPerceptualFeedbackDevMind
from i3.runtime.personal_perceptual_feedback_native_observer import PerceptualFeedbackSettlementChain
from i3.runtime.personal_perceptual_feedback_native_cold import cold_verify
from i3.runtime.provenance import digest,world_snapshot
from i3.runtime.personal_transition_truth_observer import DetachedTruthObserver,cold_verify as verify_truth
LAWS=BodyLaws();MAN='a'*64;END='b'*64
def fixture(unfunded=False,rich=False,external=False,include_world=False):
    body=(0.,65.,45.,95.,0.) if unfunded else (100.,100.,100.,100.,100.)
    count=1 if unfunded else (12 if rich else 3)
    w=World(WorldSpec('fixture',5,3,(1,1),body,water={(1,1):WaterSource(25.,1,1,0)},changes=tuple((t,'water_stock',(1,1),1) for t in range(1,count+1))))
    m=PersonalPerceptualFeedbackDevMind(midpoint(),123,observer_decision_diagnostics=True,observer_full_competition=True)
    admission={'fixture':'not admission'};chain=PerceptualFeedbackSettlementChain(MAN,admission,[1,1]);trace=[];heads=[]
    ctx={'manifest_id':MAN,'admission_receipt_sha256':digest(admission),'world_sha256':digest(world_snapshot(w.spec)),'origin_world':[1,1]};truth=DetachedTruthObserver(ctx) if external else None
    for t in range(1,count+1):
        cap=w.capture();b=CognitiveBudget(cap['body'],LAWS);chain.before_decision(m,w,cap)
        if truth:truth.before(w,t,chain.pre)
        act,param,work,info=m.decide(cap,b);chain.after_decision(m,info)
        # Explicit supplied physical event; not native motor/metabolism.
        w.t+=1;w.body=b.remaining;m.after_temporal_body_settlement()
        if rich and t==8:
            w.pos=(3,1);m.pos=(2,0);m.map={(0,0):(True,()),(1,0):(False,()),(2,0):(False,())};m.hist={(0,0):[8,.5,{}],(1,0):[1,0.,{}],(2,0):[1,0.,{}]};w.body=(100.,100.,15.,100.,100.)
        if rich and t==9:w.body=(100.,100.,100.,100.,100.);w.pos=(2,1);m.pos=(1,0)
        if rich and t==10:w.pos=(1,1);m.pos=(0,0)
        chain.after_body(m,w,{'body':w.body,'dead':w.dead});native=digest({'synthetic_only':t});chain.after_settlement(m,w,info,t,native)
        if truth:truth.after(chain.rows[-1],t)
        trace.append({'t':t,'info':info,'action':act,'param':param,'pos':list(w.pos),'body':list(w.body),'dead':list(w.dead),'funding_phases':{'decision':{'work':asdict(b.work),'body_before':list(b.body),'body_after_debit':list(b.remaining)},'learning':{'work':asdict(CognitiveWork()),'body_before':list(w.body),'body_after_debit':list(w.body)}}});heads.append(native)
    witness=chain.finish(END,'censored',count)
    if truth:
        result=(witness,trace,heads,truth.finish(END,'censored',count),ctx)
        return result+(world_snapshot(w.spec),) if include_world else result
    return witness,trace,heads
def check(w,t,h):return cold_verify(w,w['context'],t,h,END,'censored',len(t))
class PerceptualFeedbackChain(unittest.TestCase):
    def test_synthetic_chain_visible_and_state_digest(self):
        w,t,h=fixture();r=check(w,t,h);self.assertEqual((r['settled_ticks'],r['stored'],r['feedback_registered'],r['feedback_settled']),(3,3,0,0))
    def test_synthetic_unfunded_advances_pulse_without_feedback(self):
        w,t,h=fixture(unfunded=True);r=check(w,t,h);self.assertEqual(r['settled_ticks'],1);self.assertEqual(r['stored'],0);self.assertEqual(w['rows'][0]['feedback_before'],w['rows'][0]['feedback_after_settlement'])
    def test_chain_rich_supplied_events(self):
        w,t,h=fixture(rich=True);r=check(w,t,h)
        self.assertGreaterEqual(r['feedback_registered'],1);self.assertGreaterEqual(r['feedback_settled'],1)
        self.assertEqual(r['feedback_registered'],r['feedback_settled']+r['feedback_missing_at_due']+r['feedback_expired_without_witness']+r['feedback_terminal_pending']);self.assertLessEqual(r['feedback_distinct_paid_target_captures'],r['feedback_settled'])
    def test_passive_truth_observer_does_not_change_supplied_chain(self):
        w,t,h=fixture(rich=True);a,b,c,truth,ctx=fixture(rich=True,external=True)
        self.assertEqual((w,t,h),(a,b,c));r=verify_truth(truth,ctx,w['rows'],END,'censored',len(t));self.assertGreater(r['available_truth_bits'],0)
    def test_tampering(self):
        w,t,h=fixture()
        for case in ('feedback','head','money','tick','native','prepos','postpos','relative','recorded_position'):
            a,b,c=copy.deepcopy(w),copy.deepcopy(t),list(h)
            if case=='feedback':a['rows'][1]['feedback_after_settlement']['pending_count']=1
            elif case=='head':a['rows'][1]['head']='0'*64
            elif case=='money':b[1]['funding_phases']['decision']['body_after_debit'][0]+=1
            elif case=='tick':a['rows'][1]['before']['pulse']+=1
            elif case=='prepos':a['rows'][1]['pre_world_pos'][0]+=1
            elif case=='postpos':a['rows'][1]['post_world_pos'][0]+=1
            elif case=='relative':a['rows'][1]['relative_position'][0]+=1
            elif case=='recorded_position':b[0]['pos'][0]+=1
            else:c[1]='0'*64
            with self.subTest(case=case),self.assertRaises(ValueError):check(a,b,c)
if __name__=='__main__':unittest.main()
