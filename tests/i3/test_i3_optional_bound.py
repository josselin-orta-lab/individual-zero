import copy,unittest
from dataclasses import asdict,replace
from i3.modules.body import CognitiveBudget,BodyLaws,CognitiveWork
from tools.i3_optional_acquisition_dev.optional_gate import Offer,Prior
from tools.i3_optional_acquisition_dev.bound_gate import Occurrence,Claims,BoundGate,digest
from tools.i3_optional_acquisition_dev.verify_bound import verify

def occurrence(arm='fixture-a'):
 return Occurrence('a'*64,'b'*64,arm,5,'PERSONAL_RETURN_INFORMATION_CANDIDATE',3)
def build(claims=None,occ=None,mode='visible'):
 b=CognitiveBudget((100.,60.,45.,90.,100.),BodyLaws());o=occ or occurrence();g=BoundGate(claims or Claims(),o,b,Offer(True,True),Prior(.5,1.),mode);return b,o,g
class Contract(unittest.TestCase):
 def valid(self):
  b,o,g=build();p=g.run(lambda:.7);a=g.audit();return o,p,a
 def test_expected_context_and_chain(self):
  o,p,a=self.valid();self.assertEqual(p['consumer_value'],.7);self.assertTrue(verify(a,asdict(o),a['context_sha256'])['accepted']);self.assertRaises(ValueError,verify,a,asdict(replace(o,arm_id='foreign')) ,a['context_sha256']);self.assertRaises(ValueError,verify,a,asdict(o),'f'*64)
 def test_duplicate_occurrence_across_gate_and_mode_and_age(self):
  c=Claims();b,o,g=build(c);g.run(lambda:.2);forbidden=replace(o,previous_observation_tick=4);b2,_,h=build(c,forbidden,'masked');called=[];self.assertRaises(ValueError,h.run,lambda:called.append(1) or .1);self.assertEqual(called,[]);self.assertEqual(b2.work,CognitiveWork())
 def test_separate_arms_same_manifest_distinct_valid(self):
  c=Claims();b,o,g=build(c,occurrence('fixture-a'));b2,o2,h=build(c,occurrence('fixture-b'),'masked');self.assertEqual(g.run(lambda:.7)['consumer_value'],.7);self.assertIsNone(h.run(lambda:.7)['consumer_value']);self.assertTrue(verify(h.audit(),asdict(o2),h.audit()['context_sha256'])['accepted']);self.assertEqual(b.work,b2.work)
 def test_preentry_drift_burns_once_without_source(self):
  c=Claims();b,o,g=build(c);b.spend(CognitiveWork(cycles=1));calls=[];self.assertEqual(g.run(lambda:calls.append(1))['status'],'STOP_PRE_ENTRY_CONTEXT_DRIFT');a=g.audit();self.assertFalse(verify(a,asdict(o),a['context_sha256'])['accepted']);self.assertEqual(calls,[]);_,_,h=build(c,o);self.assertRaises(ValueError,h.run,lambda:.1)
 def test_laws_drift_after_source_never_delivered(self):
  b,o,g=build();defective=lambda:setattr(b,'laws',BodyLaws(energy_per_cycle=.03)) or .7;self.assertEqual(g.run(defective)['status'],'STOP_CONTEXT_OR_AUDIT_DRIFT');a=g.audit();self.assertIsNone(a['consumer']['consumer_value']);self.assertFalse(verify(a,asdict(o),a['context_sha256'])['accepted'])
 def test_chain_and_seal_tampering(self):
  o,p,a=self.valid();x=copy.deepcopy(a);x['gate_audit']['events'][3]['expected_value']=0.;self.assertRaises(ValueError,verify,x,asdict(o),a['context_sha256']);x['seal_sha256']=digest({k:v for k,v in x.items() if k!='seal_sha256'});self.assertRaises(ValueError,verify,x,asdict(o),a['context_sha256'])
 def test_resealed_fabricated_ledger_still_rejected(self):
  o,p,a=self.valid();x=copy.deepcopy(a);x['gate_audit']['events'][3]['acquisition_affordable']=False;prev=x['context_sha256'];chain=[]
  for i,e in enumerate(x['gate_audit']['events'],1):
   z={'previous':prev,'event_sha256':digest(e),'sequence':i};prev=digest(z);chain.append(z|{'head':prev})
  x['event_chain']=chain;x['seal_sha256']=digest({k:v for k,v in x.items() if k!='seal_sha256'});self.assertRaises(ValueError,verify,x,asdict(o),a['context_sha256'])
if __name__=='__main__':unittest.main()
