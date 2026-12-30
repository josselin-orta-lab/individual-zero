"""Synthetic first-tick prefix outcomes; no World, RNG preview or native launch."""
import base64,copy,gzip,hashlib,json,pathlib,unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch
from tools.i3_funded_prefix_dev import cold as C,phase_contract as P,plan as Pmod,runner as R,verify as V
ROOT=pathlib.Path(__file__).resolve().parents[2]
PLAN_PATH=ROOT/R.PLAN_PATH
PLAN=json.loads(PLAN_PATH.read_text())
PREV={r[2]:(ROOT/r[2].replace('/originals/','/')) for r in R.PRIOR_STUDIES.values()}

def synthetic_plan():
 p=copy.deepcopy(PLAN);p['schema']='FICTITIOUS_FUNDED_PREFIX';p['horizon']=1;files={'fixture.py':'1'*64};p['engine_source_sha256']=P.digest(files);p['engine_files']=1;return p,files

def fixture(p,files,u,contains_sleep,partial=False):
 n=u['expected_first_tick_scores'];eco=u['condition'].split('/')[0]
 opts=['attendre','dormir'] if eco=='rest-only' else ['attendre','dormir','boire','collecter:tok0','collecter+manger:tok0']
 # Rest-only two-score necessarily includes sleep; no fictitious impossible prefix.
 contains_sleep=contains_sleep or n==2 and eco=='rest-only';partial=partial and contains_sleep and n==2
 names=(['attendre','dormir'] if partial else ['dormir','attendre'][:n]) if contains_sleep else [a for a in opts if a!='dormir'][:n]
 admitted=contains_sleep;action='dormir' if admitted else None;funding='FUNDED' if admitted else 'NO_FUNDED_MOTOR';cat=C.CATEGORIES[funding]
 attempts=[{'option':o,'admitted':o=='dormir'} for o in names];attempts=attempts[:next((i+1 for i,a in enumerate(attempts) if a['admitted']),len(attempts))]
 w1={'cycles':3,'simulated_steps':9*n,'memory_items':31,'replays':0};w2={k:0 for k in w1}
 def phase(b,w):
  bill=P.cost(u['world']['laws'],w);aft=b[:]
  for c,i in (('energy',0),('vigilance',4)):aft[i]-=bill[c]
  return {'work':w,'body_before':b,'body_after_debit':aft,'accounting':{c:{'requested':v,'paid':v,'unpaid':0.} for c,v in bill.items()}}
 d1=phase(u['world']['body'][:],w1);l=phase(d1['body_after_debit'][:],w2);a={c:{k:d1['accounting'][c][k]+l['accounting'][c][k] for k in P.FIELDS} for c in P.CHANNELS};w={k:w1[k]+w2[k] for k in P.WORK}
 fam=lambda oo:{'resource':sum(o not in ('dormir','attendre') for o in oo),'movement':0,'exploration':0,'rest':sum(o in ('dormir','attendre') for o in oo)}
 witness=[{'option':o,'base_return':float(n-i),'curiosity_bonus_applied':0.,'risk_penalty_applied':0.,'curiosity_bonus_computed':0.,'risk_penalty_computed':0.,'total_score':float(n-i)} for i,o in enumerate(names)]
 comp={'scored_order':names,'winner_before_control':names[0],'control_order':names,'control_attempts':attempts,'paid_competition_cycles':0,'status':'ACTION_ADMITTED' if admitted else 'ALL_CONTROLS_REJECTED','final_admitted_option':action,'final_admitted_action':action,'tie_candidates':[names[0]],'selection_mechanism':'raw_score_fallback'}
 diag={'decision_outcome':cat,'offered_options':len(opts),'scored_options':n,'rejected_controls':sum(not x['admitted'] for x in attempts),'offered_families':fam(opts),'scored_families':fam(names),'pre_body':u['world']['body'],'score_witness':witness,'competition_witness':comp}
 if admitted:diag['admitted_action']=action
 obs={'step_observation':'POST_DECISION_PRE_PHYSICS','body_before_decision':u['world']['body'],'funding':funding,'decision_outcome':cat,'offered_options':len(opts),'scored_options':n,'offered_families':fam(opts),'scored_families':fam(names),'paid_option_scores':witness,'competition':comp,'chosen_option':action,'physical_action':action,'physical_param':None,'paid_decision_work':w1}
 m={'schema':'i3-life-manifest/v2','execution_model':'i3-funded-v2','protocol':p['schema'],'python':p['python'],'source':{'sha256':P.digest(files),'files':files,'git_head':p['engine_source_commit'],'working_tree_dirty':False},'world':u['world'],'world_sha256':u['world_sha256'],'genome':p['genome'],'life_seed':u['seed'],'horizon':1}
 base={'t':1,'action':action,'param':None,'option':action,'body':l['body_after_debit'],'pos':u['world']['spawn'],'dead':[]};phases={'decision':d1,'learning':l};r={**base,'cognitive_work':w,'cognitive_accounting':a,'funding_phases':phases,'info':{'funding':funding,'option':action,'observer':diag}}
 mid=P.digest(m);head=P.h(json.dumps([p['genome_sha256'],u['world']['name'],u['seed'],1],separators=(',',':')).encode());head=P.h((head+json.dumps(base,separators=(',',':'),sort_keys=True)).encode());e=P.digest({'previous':mid,'record':base,'work':w,'accounting':a,'funding_phases':phases})
 acct={'schema':'i3-cognitive-funding/v2','status':'SETTLED_FOR_DECLARED_WORK','learning_updates':0,'replays_executed':0,'inactive_steps':int(not admitted),'shortfall_steps':0,'pending_replays':0,'pending_energy':0.,'pending_vigilance':0.,'totals':a}
 agg={**{k:int(k==cat) for k in C.CATEGORIES.values()},'offered_options':len(opts),'scored_options':n,'rejected_controls':diag['rejected_controls'],'offered_families':fam(opts),'scored_families':fam(names)}
 return {'manifest':m,'manifest_id':mid,'genome':p['genome_sha256'],'world':u['world']['name'],'life_seed':u['seed'],'horizon':1,'trace':[r],'steps_lived':1,'terminal':'censored','death_causes':[],'final_body':[round(x,6) for x in base['body']],'actions':{action or 'physical_inactivity':1},'drinks':0,'meals':0,'first_drink_step':None,'trace_head':head,'evidence_head':P.digest({'previous':e,'terminal':'censored','accounting':acct}),'cognitive_accounting':acct,'observer_decision_diagnostics':agg,'observer_full_competition':{'schema':'i3-p5e-full-paid-competition/v1','status':'DEVELOPMENT_ONLY_EXTERNAL_WITNESS','steps':[obs]},'effect_readout':'full','score_addend_mode':'normal'}

class PrefixCold(unittest.TestCase):
 def test_exact_design_and_prior(self):
  self.assertEqual(PLAN_PATH.read_bytes(),R.canonical(Pmod.design())+b'\n');coords=lambda p:{r[k] for r in p['units'] for k in ('index','seed')};old=set()
  for path in PREV.values():
   x=coords(json.loads(path.read_bytes()));self.assertFalse(old&x);old|=x
  self.assertEqual(len(old),80);self.assertEqual(len(coords(PLAN)),64);self.assertFalse(old&coords(PLAN));self.assertEqual({n.bit_length() for n in coords(PLAN)},{256});self.assertEqual(PLAN['maximum_motor_ticks'],128)
 def test_paid_prefix_all_reject_sleep_and_partial(self):
  p,files=synthetic_plan()
  for u in p['units']:
   for sleep in (True,False):
    out=fixture(p,files,u,sleep,True);r=C.check(p,u,out)['first_tick'];self.assertTrue(r['first_tick_qualified']);self.assertEqual(r['sleep_admitted'],r['sleep_in_funded_prefix']);self.assertEqual(r['all_controls_rejected'],not r['sleep_in_funded_prefix'])
    if u['expected_first_tick_scores']==2 and r['sleep_admitted']:self.assertTrue(r['partial_rejection_then_sleep'])
 def test_falsify_prefix_without_erasing_other_native_evidence(self):
  p,files=synthetic_plan();u=p['units'][0];o=fixture(p,files,u,False);r=o['trace'][0];self.assertTrue(C.first_tick(u,r)['first_tick_qualified']);r['funding_phases']['decision']['work']['simulated_steps']=8;self.assertFalse(C.first_tick(u,r)['first_tick_qualified'])
  o=fixture(p,files,u,False);o['trace'][0]['info']['observer']['competition_witness']['control_attempts'][0]['admitted']=True
  with self.assertRaises((ValueError,KeyError)):C.check(p,u,o)
 def test_complete_cold_report_and_insufficient_gate(self):
  for both in (True,False):
   with self.subTest(both=both),TemporaryDirectory() as d:
    root=pathlib.Path(d);p,files=synthetic_plan();pr=R.canonical(p)+b'\n';assigned=R.roster(p)
    delta={'assigned':assigned,'status':'NO_CONFLICT_IN_REVIEWED_SCOPE','global_freshness':'NOT_ESTABLISHED','prior_completed_studies':p['prior_completed_studies']};dr=R.canonical(delta)+b'\n';bind={'manifest_sha256':R.h(pr),'exclusion_delta_sha256':R.h(dr),'transport_pins':{}};br=R.canonical(bind)+b'\n';marker={'assigned':assigned,'manifest_sha256':R.h(pr),'binding_sha256':R.h(br),'source_commit':p['engine_source_commit'],'transport_pins':{},'status':'CONSUMED_BEFORE_EXPOSURE_NO_RETRY'}
    for name,b in (('PLAN.json',pr),('BINDING.json',br),('EXCLUSION_DELTA.json',dr),('REMOTE_MARKER.json',R.canonical(marker)+b'\n'),('REMOTE_COMMIT.txt',b'a'*40+b'\n')):R.write(root/name,b)
    rows=[]
    for i,u in enumerate(p['units']):
     sleep=u['replicate']%2==0 or (not both and u['block']=='technical-repeat');o=fixture(p,files,u,sleep,True);raw=R.canonical(o)+b'\n';gz=gzip.compress(raw,mtime=0);receipt=C.check(p,u,json.loads(raw));receipt.update(raw_sha256=R.h(raw),gzip_sha256=R.h(gz),raw_bytes=len(raw),gzip_bytes=len(gz));folder=root/(f'unit-{i:02d}');folder.mkdir();R.write(folder/'ATTEMPT_ENTERED.json',R.canonical(u)+b'\n');R.write(folder/'ORIGINAL.json.gz',gz);R.write(folder/'RECEIPT.json',R.canonical(receipt)+b'\n');rows.append({'unit':u['unit'],'status':'SEALED_NATIVE_DEV'})
    R.write(root/'DISPOSITIONS.json',R.canonical(rows)+b'\n');res=V.verify(root);self.assertEqual(res['status'],'DEV_FUNDED_PREFIX_COVERAGE_PASS' if both else 'DEV_INSUFFICIENT_COVERAGE');self.assertEqual(res['sealed'],32);self.assertEqual(res['motor_ticks'],32)
    (root/'unit-03/ORIGINAL.json.gz').write_bytes(b'corrupt')
    with self.assertRaises((ValueError,PermissionError,gzip.BadGzipFile)):V.verify(root)

class Admission(unittest.TestCase):
 def setUp(self):
    self.rootctx=TemporaryDirectory()
    self.addCleanup(self.rootctx.cleanup)
    self.base=pathlib.Path(self.rootctx.name)
    self.root=self.base/"work"
    self.manifest=R.canonical_read(PLAN_PATH.read_bytes());self.raw=PLAN_PATH.read_bytes()
    self.pins=R.pin_files();self.commit="a"*40;self.prereg="b"*40;self.cihead="c"*40;self.tree="d"*40
    self.delta={"schema":"i3-funded-prefix-exclusions/v1","status":"NO_CONFLICT_IN_REVIEWED_SCOPE",
      "assigned":R.roster(self.manifest),"global_freshness":"NOT_ESTABLISHED","unresolved_operational_claims":[],"matching_blob_ids":[],
      "live_claim_ref_absent":True,"live_originals_ref_absent":True,"live_ref_snapshot_sha256":"e"*64,"history_scan_sha256":R.h((ROOT/R.HISTORY_PATH).read_bytes()),"prior_completed_studies":self.manifest["prior_completed_studies"]}
    self.deltaraw=R.canonical(self.delta)+b"\n"
    self.binding={"schema":"i3-funded-prefix-binding/v1","prereg_commit":self.prereg,"ci_head":self.cihead,"ci_run":234,
     "source_commit":self.manifest["engine_source_commit"],"manifest_sha256":R.h(self.raw),"transport_pins":self.pins,
     "exclusion_delta_sha256":R.h(self.deltaraw),"run_attempt":1,"work_root_sha256":R.h(str(self.root).encode()),"scope":"INTERNAL_DEV_ONLY"}
    self.bindingraw=R.canonical(self.binding)+b"\n"
    self.markerraw=R.canonical(R.marker_payload(self.manifest,self.raw,self.bindingraw,self.pins,self.root))+b"\n"
    for n,b in (("binding.json",self.bindingraw),("delta.json",self.deltaraw),("marker.json",self.markerraw)): (self.base/n).write_bytes(b)
    self.calls=[]
    self.mode="ok"
    self.addCleanup(patch.stopall)
    patch.object(R,"verified_ref_snapshot",return_value=self.delta["live_ref_snapshot_sha256"]).start()
 def get(self,path):
    self.calls.append(path)
    for study in self.manifest["prior_completed_studies"]:
       claim_ref,originals_ref,_=R.PRIOR_STUDIES[study["schema"]]
       if path=="/git/ref/heads/"+claim_ref.removeprefix("refs/heads/"):
          return {"ref":claim_ref,"object":{"type":"commit","sha":study["consumed_commit"]}}
       if path=="/git/ref/heads/"+originals_ref.removeprefix("refs/heads/"):
          return {"ref":originals_ref,"object":{"type":"commit","sha":study["original_commit"] if self.mode!="prior-drift" else "0"*40}}
    if path.startswith("/git/ref/"):
       return {"ref":R.REF,"object":{"sha":self.commit if self.mode!="foreign-ref" else "0"*40,"type":"commit","url":"https://api.github.com/repos/"+R.REPO+"/git/commits/"+self.commit}}
    if path.endswith("/jobs?per_page=100"):
       return {"total_count":2,"jobs":[{"name":"I3 software (Python "+v+")","status":"completed","conclusion":"success"} for v in ("3.11","3.12")]}
    if path.startswith("/actions/runs/"):
       return {"id":234,"head_sha":self.cihead,"event":"pull_request","name":"I3 proposal software checks","run_attempt":1,"status":"completed","conclusion":"success" if self.mode!="failed-ci" else "failure","repository":{"full_name":R.REPO}}
    if path.startswith("/git/commits/"):
       sha=path.rsplit("/",1)[1]
       return {"sha":sha,"tree":{"sha":self.tree if self.mode!="foreign-tree" or sha==self.prereg else "0"*40}}
    p=path.removeprefix("/contents/").split("?ref=")[0]
    if p==R.MARKER:b=self.markerraw if self.mode!="changed-marker" else b"forged"
    elif p==R.PLAN_PATH:b=self.raw
    elif p in (R.HISTORY_PATH,R.POSTHOC_PATH):b=(ROOT/p).read_bytes() if self.mode!="changed-history" else b"changed"
    elif p in {v[2] for v in R.PRIOR_STUDIES.values()}:
       b=PREV[p].read_bytes() if self.mode!="prior-bytes" else b"forged"
    elif p.startswith(R.TOOLS):b=(ROOT/p).read_bytes() if self.mode!="changed-transport" else b"changed"
    else:raise AssertionError(path)
    return {"encoding":"base64","path":p,"content":base64.b64encode(b).decode()}
 def verify(self,**kwargs):
    a=dict(raw=self.markerraw,commit=self.commit,manifest=self.manifest,manifest_raw=self.raw,binding_raw=self.bindingraw,delta_raw=self.deltaraw,pins=self.pins,root=self.root);a.update(kwargs)
    return R.marker_check(**a)
 def test_static_plan_exact_and_domain(self):
    self.assertEqual(self.raw,R.canonical(Pmod.design())+b"\n")
    nums=[u[k] for u in self.manifest["units"] for k in ("seed","index")]
    self.assertEqual(len(set(nums)),64);self.assertEqual({n.bit_length() for n in nums},{256})
    self.assertEqual(self.manifest["maximum_motor_ticks"],128)
    with patch.object(Pmod,"source_snapshot",return_value={"sha256":"0"*64,"files":{},"git_head":"a"*40,"working_tree_dirty":False}):
      with self.assertRaises(PermissionError):Pmod.plan()
 def test_marker_binding_and_refusals(self):
    with patch.object(R,"get",side_effect=self.get):
       self.assertEqual(self.verify()["prereg_commit"],self.prereg)
       for mode in ("foreign-ref","changed-marker","failed-ci","foreign-tree","changed-transport","prior-drift","prior-bytes","changed-history"):
          self.mode=mode
          with self.subTest(mode=mode),self.assertRaises(PermissionError):self.verify()
       self.mode="ok"
       with patch.object(R,"verified_ref_snapshot",return_value="0"*64),self.assertRaises(PermissionError):self.verify()
       for override in ({"raw":b"forged"},{"root":self.base/"other"},{"delta_raw":b"{}\n"},{"pins":{}},{"commit":"0"}):
          with self.subTest(override=list(override)),self.assertRaises(PermissionError):self.verify(**override)
    self.assertFalse(self.root.exists())
 def test_missing_claim_and_failure_burns_once(self):
    # Patching only the engine callable to prove no native execution in fixtures.
    with patch.object(R,"plan",return_value=self.manifest),patch.object(R,"get",side_effect=self.get),patch("i3.runtime.life.run_life",side_effect=RuntimeError("fixture")) as native:
       args=(PLAN_PATH,self.base/"binding.json",self.base/"delta.json",self.base/"marker.json",self.commit,self.root)
       self.mode="foreign-ref"
       with self.assertRaises(PermissionError):R.execute(*args)
       native.assert_not_called();self.assertFalse(self.root.exists())
       self.mode="ok"
       with self.assertRaises(RuntimeError):R.execute(*args)
       native.assert_called_once()
       with self.assertRaises(PermissionError):R.execute(*args)
       native.assert_called_once()
    self.assertTrue((self.root/"unit-00/ATTEMPT_ENTERED.json").is_file())
    self.assertFalse((self.root/"unit-01").exists())
    r=V.verify(self.root)
    self.assertEqual(r["status"],"DEV_INCOMPLETE_NO_RETRY");self.assertEqual(r["sealed"],0)
    self.assertEqual([x["status"] for x in r["dispositions"]],["ATTEMPT_ENTERED"]+["NOT_STARTED"]*31)

if __name__=="__main__":unittest.main()
