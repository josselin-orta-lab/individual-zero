"""Synthetic nonvisible history-score boundary and fixed prefix chronology; no native run."""
import base64,copy,gzip,hashlib,json,pathlib,unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch
from tools.i3_history_score_dev import cold as C,phase_contract as P,plan as Pmod,runner as R,verify as V
from tools.i3_history_score_dev.funding_contract import CATEGORIES
ROOT=pathlib.Path(__file__).resolve().parents[2];PLAN_PATH=ROOT/R.PLAN_PATH;PLAN=json.loads(PLAN_PATH.read_text());PREV={r[2]:(ROOT/r[2].replace('/originals/','/')) for r in R.PRIOR_STUDIES.values()}
def synthetic_plan():
 p=copy.deepcopy(PLAN);p['schema']='FICTITIOUS_HISTORY_SCORE';p['horizon']=8;files={'fixture.py':'1'*64};p['engine_source_sha256']=P.digest(files);p['engine_files']=1;return p,files

def fixture(p,files,u,returning,force_target=None):
 def phase(b,w):
  bill=P.cost(u['world']['laws'],w);aft=b[:]
  for c,i in (('energy',0),('vigilance',4)):aft[i]-=bill[c]
  return {'work':w,'body_before':b,'body_after_debit':aft,'accounting':{c:{'requested':v,'paid':v,'unpaid':0.} for c,v in bill.items()}}
 m={'schema':'i3-life-manifest/v2','execution_model':'i3-funded-v2','protocol':p['schema'],'python':p['python'],'source':{'sha256':P.digest(files),'files':files,'git_head':p['engine_source_commit'],'working_tree_dirty':False},'world':u['world'],'world_sha256':u['world_sha256'],'genome':p['genome'],'life_seed':u['seed'],'horizon':8};mid=P.digest(m);e=mid;head=P.h(json.dumps([p['genome_sha256'],u['world']['name'],u['seed'],8],separators=(',',':')).encode());prev=u['world']['body'][:];position=u['origin_world'][:];origin=position[:];trace=[];obs=[];res=[];totals={c:{k:0. for k in P.FIELDS} for c in P.CHANNELS};actions={};famcount={'resource':0,'movement':0,'exploration':0,'rest':0}
 for t in range(1,9):
  before_position=position[:];action='se_deplacer' if returning and t in (1,2,3,4) else 'attendre';param='E' if action=='se_deplacer' and t in (1,2) else 'W' if action=='se_deplacer' else None;target=returning and t==3 and (u['phase']=='wet-then-dry' if force_target is None else force_target);option=C.TARGET if target else ('move:'+param if param else 'attendre');position=[position[0]+(1 if param=='E' else -1 if param=='W' else 0),position[1]];actions[action]=actions.get(action,0)+1
  w1={'cycles':3,'simulated_steps':9,'memory_items':31,'replays':0};w2={'cycles':2,'simulated_steps':16,'memory_items':1,'replays':0};d=phase(prev,w1);l=phase(d['body_after_debit'][:],w2);a={c:{k:d['accounting'][c][k]+l['accounting'][c][k] for k in P.FIELDS} for c in P.CHANNELS};w={k:w1[k]+w2[k] for k in P.WORK}
  for c in P.CHANNELS:
   for k in P.FIELDS:totals[c][k]+=a[c][k]
  fam={'resource':int(target),'movement':int(action=='se_deplacer' and not target),'exploration':0,'rest':int(action=='attendre')};famcount={k:famcount[k]+fam[k] for k in fam};score=[{'option':option,'base_return':1.,'curiosity_bonus_applied':0.,'risk_penalty_applied':0.,'curiosity_bonus_computed':0.,'risk_penalty_computed':0.,'total_score':1.,'uncertainty':1.}];comp={'scored_order':[option],'winner_before_control':option,'control_order':[option],'control_attempts':[{'option':option,'admitted':True}],'paid_competition_cycles':0,'status':'ACTION_ADMITTED','final_admitted_option':option,'final_admitted_action':action,'tie_candidates':[option],'selection_mechanism':'raw_score_fallback'}
  diag={'decision_outcome':'action_admitted','offered_options':1,'scored_options':1,'rejected_controls':0,'offered_families':fam,'scored_families':fam,'pre_body':prev,'score_witness':score,'competition_witness':comp,'admitted_action':action}
  obs.append({'step_observation':'POST_DECISION_PRE_PHYSICS','body_before_decision':prev,'funding':'FUNDED','decision_outcome':'action_admitted','offered_options':1,'scored_options':1,'offered_families':fam,'scored_families':fam,'paid_option_scores':score,'competition':comp,'chosen_option':option,'physical_action':action,'physical_param':param,'paid_decision_work':w1,'inventory_before_decision':[]})
  base={'t':t,'action':action,'param':param,'option':option,'body':l['body_after_debit'],'pos':position[:],'dead':[]};phases={'decision':d,'learning':l};r={**base,'cognitive_work':w,'cognitive_accounting':a,'funding_phases':phases,'info':{'funding':'FUNDED','option':option,'observer':diag}};trace.append(r);head=P.h((head+json.dumps(base,separators=(',',':'),sort_keys=True)).encode());e=P.digest({'previous':e,'record':base,'work':w,'accounting':a,'funding_phases':phases})
  water=C.stock(t-1,u['phase']) if before_position==origin else False
  ev={'step':t,'body_before_decision':prev,'personal_position':[v-o for v,o in zip(before_position,origin)],'new_personally_mapped_cells':int(t==1),'total_personally_mapped_cells':1,'capture_here_water':water,'capture_here_food_tokens':[],'capture_neighbor_water_cells':0,'capture_neighbor_food_cells':0,'capture_inventory':[],'capture_food':prev[1],'capture_water':prev[2],'decision_funding':'FUNDED','decision_outcome':'action_admitted','resource_options_offered':int(target),'resource_options_scored':int(target),'paid_resource_scores':[{'option':option,'base_return':1.,'curiosity_applied':0.,'risk_applied':0.,'curiosity_computed':0.,'risk_computed':0.,'total_score':1.,'uncertainty':1.}] if target else [],'chosen_option':option,'action':action,'param':param,'physical_resource_attempt':False,'physical_resource_contact':False,'inventory_token_change':None,'collected_inventory':False,'consumed_inventory':False,'water_uptake_above_decay':None,'food_uptake_above_decay':None,'positive_water_uptake':False,'positive_food_uptake':False,'eating_integrity_delta':None,'body_after_physics':l['body_before'],'body_after_paid_learning':r['body'],'world_position_observer_only':position[:],'death_causes':[],'phase_payment':{k:{'work':phases[k]['work'],'accounting':phases[k]['accounting']} for k in phases},'paid_decision_work':w1,'paid_learning_work':w2}
  for k,ph in phases.items():
   for ch in ('energy','vigilance'):ev[f'paid_{k}_{ch}']=ph['accounting'][ch]['paid']
  res.append(ev);prev=r['body']
 acct={'schema':'i3-cognitive-funding/v2','status':'SETTLED_FOR_DECLARED_WORK','learning_updates':8,'replays_executed':0,'inactive_steps':0,'shortfall_steps':0,'pending_replays':0,'pending_energy':0.,'pending_vigilance':0.,'totals':totals};agg={**{k:8*int(k=='action_admitted') for k in CATEGORIES.values()},'offered_options':8,'scored_options':8,'rejected_controls':0,'offered_families':famcount,'scored_families':famcount};summary={'lived_steps':8,'resource_options_offered':famcount['resource'],'resource_options_scored':famcount['resource'],'physical_resource_commands':{},'physical_resource_contacts':0,'collected_inventory':0,'consumed_inventory':0,'positive_water_uptakes':0,'positive_food_uptakes':0,'new_personally_mapped_cells':1}
 return {'manifest':m,'manifest_id':mid,'genome':p['genome_sha256'],'world':u['world']['name'],'life_seed':u['seed'],'horizon':8,'trace':trace,'steps_lived':8,'terminal':'censored','death_causes':[],'final_body':[round(x,6) for x in prev],'actions':dict(sorted(actions.items())),'drinks':0,'meals':0,'first_drink_step':None,'trace_head':head,'evidence_head':P.digest({'previous':e,'terminal':'censored','accounting':acct}),'cognitive_accounting':acct,'observer_decision_diagnostics':agg,'observer_full_competition':{'schema':'i3-p5e-full-paid-competition/v1','status':'DEVELOPMENT_ONLY_EXTERNAL_WITNESS','steps':obs},'observer_resource_acquisition':{'schema':'i3-p5d-resource-acquisition-observer/v1','status':'EXTERNAL_READ_ONLY_NOT_SCIENTIFIC_VALIDATION','steps':res,'summary':summary},'effect_readout':'full','score_addend_mode':'normal'}
class HistoryCold(unittest.TestCase):
 def test_exact_design_and_prior(self):
  self.assertEqual(PLAN_PATH.read_bytes(),R.canonical(Pmod.design())+b'\n');coords=lambda p:{r[k] for r in p['units'] for k in ('index','seed')};old=set()
  for path in PREV.values():
   x=coords(json.loads(path.read_bytes()));self.assertFalse(old&x);old|=x
  self.assertEqual(len(old),256);self.assertEqual(len(coords(PLAN)),64);self.assertFalse(old&coords(PLAN));self.assertEqual({n.bit_length() for n in coords(PLAN)},{256});self.assertEqual(PLAN['maximum_motor_ticks'],1024)
 def test_paid_history_and_never_wet_control(self):
  p,files=synthetic_plan()
  for u in p['units']:
   o=fixture(p,files,u,True);r=C.check(p,u,o)['history_score'];wet=u['phase']=='wet-then-dry';self.assertEqual(r['label'],'HISTORY_SUPPORTED_PAID_TARGET_SCORE' if wet else 'CONTROL_EXPOSED_NO_TARGET_SCORE');self.assertEqual(r['first_nonvisible_paid_tick'],3);self.assertEqual(r['departure_tick'],1);self.assertEqual(r['return_motor_tick'],4);self.assertEqual(r['index_water'],wet);self.assertEqual(r['prefix_nonvisible_target_scores'],int(wet));self.assertEqual(r['first_nonvisible_target_score']['tick'] if wet else r['first_nonvisible_target_score'],3 if wet else None)
 def test_no_exposure_is_not_a_control_negative_and_adverse_is_retained(self):
  p,files=synthetic_plan();dry=p['units'][0];wet=p['units'][4]
  self.assertEqual(C.check(p,dry,fixture(p,files,dry,False))['history_score']['label'],'NO_DEPARTURE')
  self.assertEqual(C.check(p,wet,fixture(p,files,wet,True,False))['history_score']['label'],'NONVISIBLE_PAID_NO_TARGET_SCORE')
  adverse=C.check(p,dry,fixture(p,files,dry,True,True))['history_score'];self.assertEqual(adverse['label'],'CONTROL_TARGET_SCORE_ADVERSE');self.assertEqual(adverse['all_target_scores'],1)
 def test_prefix_and_visible_or_unfunded_cannot_qualify(self):
  def row(t,pre,post,paid=True,water=False,score=False,admitted=False,scoring=None):return {'tick':t,'pre':pre,'post':post,'paid':paid,'water':water,'target_score':score,'score_count':int(paid if scoring is None else scoring),'target_admitted':admitted,'decision_work':{'simulated_steps':1 if paid else 0}}
  r=[row(1,[0,0],[1,0],water=True),row(2,[1,0],[0,0],score=True),row(3,[0,0],[1,0]),row(4,[1,0],[2,0]),row(5,[2,0],[1,0],score=True)]
  q=C.classify(r,'censored','wet-then-dry');self.assertEqual(q['label'],'NO_NONVISIBLE_PAID_EXPOSURE');self.assertEqual(q['all_target_scores'],2);self.assertIsNone(q['first_nonvisible_target_score'])
  self.assertEqual(C.classify(r,'censored','never-wet')['label'],'CONTROL_TARGET_SCORE_ADVERSE')
  r=[row(1,[0,0],[1,0],water=True),row(2,[1,0],[2,0]),row(3,[2,0],[1,0],False,score=True)]
  self.assertRaises(ValueError,C.classify,r,'censored','wet-then-dry')
  r[2]=row(3,[2,0],[1,0],False);self.assertEqual(C.classify(r,'dead','wet-then-dry')['label'],'NO_NONVISIBLE_PAID_EXPOSURE')
  r[2]=row(3,[2,0],[1,0],True,score=True,admitted=False);self.assertEqual(C.classify(r,'censored','wet-then-dry')['label'],'HISTORY_SUPPORTED_PAID_TARGET_SCORE');self.assertFalse(C.classify(r,'censored','wet-then-dry')['first_nonvisible_target_score']['target_admitted'])
  r[2]=row(3,[2,0],[1,0],True,scoring=False);q=C.classify(r,'censored','never-wet');self.assertEqual(q['label'],'CONTROL_NO_FUNDED_SCORE_EXPOSURE');self.assertEqual(q['first_nonvisible_paid_tick'],3);self.assertIsNone(q['first_nonvisible_funded_score_tick'])
 def test_control_adverse_anywhere_blocks_every_root(self):
  p,files=synthetic_plan();rows=[]
  for u in p['units']:
   force=True if u['unit']=='primary/rect7/never-wet/r0' else None
   r=C.check(p,u,fixture(p,files,u,True,force));rows.append(r|{'block':u['block']})
  blocks,cells,covered=C.summarize(rows,16);self.assertEqual(covered,[]);self.assertEqual(blocks[0]['labels']['CONTROL_TARGET_SCORE_ADVERSE'],1);self.assertTrue(any(c['wet_score_and_control_exposure'] for c in cells))
 def test_no_fabricated_world_schedule_or_target_payment(self):
  p,files=synthetic_plan();u=copy.deepcopy(p['units'][4]);o=fixture(p,files,u,True)
  for modify in (lambda w:w['changes'].append([2,'water_stock',u['origin_world'],1]),lambda w:next(v for k,v in w['water'] if k==u['origin_world']).update(restock_every=1)):
   bad=copy.deepcopy(u);modify(bad['world']);self.assertRaises(ValueError,C.witness,bad,o)
  o=fixture(p,files,u,True);o['observer_resource_acquisition']['steps'][2]['paid_resource_scores']=[];self.assertRaises(ValueError,C.check,p,u,o)
 def test_observer_falsifiers(self):
  p,files=synthetic_plan();u=p['units'][0]
  for mutate in (lambda s:s.update(capture_here_water=not s['capture_here_water']),lambda s:s.update(personal_position=[99,99]),lambda s:s.update(world_position_observer_only=[99,99]),lambda s:s.update(paid_decision_energy=99.),lambda s:s.update(physical_resource_contact=True),lambda s:s.update(step=2)):
   o=fixture(p,files,u,True);mutate(o['observer_resource_acquisition']['steps'][0]);self.assertRaises((ValueError,KeyError),C.check,p,u,o)
 def test_complete_cold_report_and_same_root_insufficient(self):
  for both in (True,False):
   with self.subTest(both=both),TemporaryDirectory() as d:
    root=pathlib.Path(d);p,files=synthetic_plan();pr=R.canonical(p)+b'\n';assigned=R.roster(p);delta={'assigned':assigned,'status':'NO_CONFLICT_IN_REVIEWED_SCOPE','global_freshness':'NOT_ESTABLISHED','prior_completed_studies':p['prior_completed_studies']};dr=R.canonical(delta)+b'\n';bind={'manifest_sha256':R.h(pr),'exclusion_delta_sha256':R.h(dr),'transport_pins':{}};br=R.canonical(bind)+b'\n';marker={'assigned':assigned,'manifest_sha256':R.h(pr),'binding_sha256':R.h(br),'source_commit':p['engine_source_commit'],'transport_pins':{},'status':'CONSUMED_BEFORE_EXPOSURE_NO_RETRY'}
    for name,b in (('PLAN.json',pr),('BINDING.json',br),('EXCLUSION_DELTA.json',dr),('REMOTE_MARKER.json',R.canonical(marker)+b'\n'),('REMOTE_COMMIT.txt',b'a'*40+b'\n')):R.write(root/name,b)
    rows=[]
    for i,u in enumerate(p['units']):
     returning=both or (u['root']=='rect6' and u['block']=='primary') or (u['root']=='rect7' and u['block']=='technical-repeat');o=fixture(p,files,u,returning);raw=R.canonical(o)+b'\n';gz=gzip.compress(raw,mtime=0);receipt=C.check(p,u,json.loads(raw));receipt.update(raw_sha256=R.h(raw),gzip_sha256=R.h(gz),raw_bytes=len(raw),gzip_bytes=len(gz));folder=root/(f'unit-{i:02d}');folder.mkdir();R.write(folder/'ATTEMPT_ENTERED.json',R.canonical(u)+b'\n');R.write(folder/'ORIGINAL.json.gz',gz);R.write(folder/'RECEIPT.json',R.canonical(receipt)+b'\n');rows.append({'unit':u['unit'],'status':'SEALED_NATIVE_DEV'})
    R.write(root/'DISPOSITIONS.json',R.canonical(rows)+b'\n');r=V.verify(root);self.assertEqual(r['status'],'DEV_HISTORY_SCORE_COVERAGE_PASS' if both else 'DEV_INSUFFICIENT_COVERAGE');self.assertEqual(r['sealed'],32);self.assertEqual(r['motor_ticks'],256);self.assertEqual(len(r['covered_roots']),2 if both else 0);(root/'unit-03/ORIGINAL.json.gz').write_bytes(b'corrupt');self.assertRaises((ValueError,PermissionError,gzip.BadGzipFile),V.verify,root)

class Admission(unittest.TestCase):
 def setUp(self):
    self.rootctx=TemporaryDirectory()
    self.addCleanup(self.rootctx.cleanup)
    self.base=pathlib.Path(self.rootctx.name)
    self.root=self.base/"work"
    self.manifest=R.canonical_read(PLAN_PATH.read_bytes());self.raw=PLAN_PATH.read_bytes()
    self.pins=R.pin_files();self.commit="a"*40;self.prereg="b"*40;self.cihead="c"*40;self.tree="d"*40
    self.delta={"schema":"i3-history-score-exclusions/v1","status":"NO_CONFLICT_IN_REVIEWED_SCOPE",
      "assigned":R.roster(self.manifest),"global_freshness":"NOT_ESTABLISHED","unresolved_operational_claims":[],"matching_blob_ids":[],
      "live_claim_ref_absent":True,"live_originals_ref_absent":True,"live_ref_snapshot_sha256":"e"*64,"history_scan_sha256":R.h((ROOT/R.HISTORY_PATH).read_bytes()),"prior_completed_studies":self.manifest["prior_completed_studies"]}
    self.deltaraw=R.canonical(self.delta)+b"\n"
    self.binding={"schema":"i3-history-score-binding/v1","prereg_commit":self.prereg,"ci_head":self.cihead,"ci_run":234,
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
    self.assertEqual(self.manifest["maximum_motor_ticks"],1024)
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
