"""Synthetic nonperiodic paired custody/terminal tests; no native life or replay."""
import base64,copy,gzip,json,pathlib,unittest
from unittest.mock import patch,MagicMock
from tempfile import TemporaryDirectory
from tools.i3_history_nonperiodic_support_dev import plan as P,roster as R,cold as C,verify as V,runner as Run
from tools.i3_history_nonperiodic_support_dev.phase_contract import canon,h,digest
from test_native_history_score_dev import fixture
ROOT=pathlib.Path(__file__).resolve().parents[2];PLAN_PATH=ROOT/Run.PLAN_PATH;PLAN=json.loads(PLAN_PATH.read_text())

def synthetic_plan():
 p=copy.deepcopy(PLAN);p['schema']='FICTITIOUS_RETURN_SUPPORT_PAIRED_HISTORY';p['horizon']=8;files={'fixture.py':'1'*64};p['engine_source_sha256']=digest(files);p['engine_files']=1
 for u in p['units']:
  u['world']['changes']=u['world']['changes'][:8];u['world']['width']=4;u['world_sha256']=h(canon(u['world'])) # fictitious width for E,E,W,W transport fixture
 return p,files

def native_fixture(p,files,u,timing):
 x=fixture(p,files,u,True,force_target=u['phase']=='initial-wet')
 from tools.i3_history_nonperiodic_support_dev.history_contract import stock
 for res in x['observer_resource_acquisition']['steps']:
  if res['personal_position']==[0,0]:res['capture_here_water']=stock(res['step']-1,u['block'],u['root'],u['family'],u['phase'])
 x.update(mean_step_ms=timing,run_elapsed_ms=timing*8,learning_intervention='normal',retained_outcome_learning_updates=x['cognitive_accounting']['learning_updates'],shadow_discarded_outcome_updates=0,outcome_model_sha256='1'*64,spatial_beliefs_sha256='2'*64,observer_internal_position=[0,0]);return x

def profile_fixture(x,u):
 from tools.i3_history_nonperiodic_support_dev.history_contract import stock
 rows=[];prev=None;seen=None;rate=x['manifest']['genome']['genes']['belief_rate']
 for res,native in zip(x['observer_resource_acquisition']['steps'],x['trace']):
  t=res['step'];pos=res['personal_position'];before={'personal_position':pos,'map_known':False,'map_water':None,'hist_count':0,'hist_water_belief':None,'target_visible':False} if prev is None else prev|{'personal_position':pos};vis=sum(abs(v) for v in pos)<=1;oldseen=seen;after=before|{'target_visible':vis}
  if vis:
   wet=stock(t-1,u['block'],u['root'],u['family'],u['phase']);value=1. if wet else 0.;bel=value if not before['hist_count'] else before['hist_water_belief']+rate*(value-before['hist_water_belief']);after.update(map_known=True,map_water=wet,hist_count=before['hist_count']+1,hist_water_belief=bel);seen=t
  scores=[s for s in native['info']['observer']['score_witness'] if s['option']=='goto-boire:0,0'];reads=[];offer=None;branches=[];score=None;bill=res['paid_decision_work']
  if scores:
   p=after['hist_water_belief'];offer={'probability':p,'travel':['se_deplacer','se_deplacer']};reads=[{'caller':'options','value':p,'source':'NONVISIBLE_HISTORY_BELIEF'}];prior={k:0 for k in bill};prior.update(cycles=3,memory_items=31)
   for idx,kind in enumerate(('success','failure')):
    nxt=prior|{'simulated_steps':prior['simulated_steps']+1};branches.append({'branch':kind,'plan':offer['travel']+(['boire'] if idx==0 else []),'work_before':prior,'work_after':nxt,'work_delta':{k:nxt[k]-prior[k] for k in bill},'complete':True,'probability':p,'return_value':1.,'returned_steps':1,'uncertainty':1.});prior=nxt
   score={k:scores[0][k] for k in ('base_return','total_score','curiosity_bonus_applied','risk_penalty_applied','uncertainty')};score['actual_mixed_return']=p*1.+(1.-p)*1.
  rows.append({'tick':t,'before_refresh':before,'last_paid_observation_before':oldseen,'refresh':after,'presence_reads':reads,'branches':branches,'after_decision':after,'last_paid_observation_after':seen,'previous_observation_age_ticks':None if oldseen is None else t-oldseen,'decision_work':bill,'funding':res['decision_funding'],'offer':offer,'score':score,'chosen_option':native['option'],'action':native['action'],'param':native['param'],'target_admitted':native['option']=='goto-boire:0,0','scope':'DETACHED_PROFILE_READBACK_NOT_NATIVE_EVIDENCE_HEAD'});prev=after
 return rows

def seal(p,files,u,timing,change=False):
 x=native_fixture(p,files,u,timing)
 if change:x['outcome_model_sha256']='3'*64
 raw=canon(x)+b'\n';gz=gzip.compress(raw,mtime=0);env=C.envelope(u,x,h(raw),h(gz),profile_fixture(x,u) if u['observer_enabled'] else None);receipt=C.check(p,u,x,env,h(raw),h(gz));receipt.update(raw_sha256=h(raw),gzip_sha256=h(gz),raw_bytes=len(raw),gzip_bytes=len(gz));return x,gz,env,receipt
class Pair(unittest.TestCase):
 def test_exact_plan_pair_roster_prior_exclusion(self):
  self.assertEqual(PLAN_PATH.read_bytes(),P.canonical(P.design())+b'\n');coords=R.check_plan_pairs(PLAN);self.assertEqual(len(coords),48);self.assertEqual(len(PLAN['units']),32);self.assertEqual(len({u['seed'] for u in PLAN['units']}),16);old=set()
  for s in P.PRIOR:
   path=ROOT/Run.PRIOR_STUDIES[s['schema']][2].replace('/originals/','/');p=json.loads(path.read_bytes());c={r[k] for r in p['units'] for k in ('index','seed')};self.assertFalse(old&c);old|=c
  self.assertEqual(len(old),416);self.assertFalse(old&coords)
 def test_pair_roster_falsifiers(self):
  for modify in (lambda p:p['units'][1].update(seed=1<<255),lambda p:p['units'][2].update(seed=p['units'][0]['seed']),lambda p:p['units'][1].update(index=p['units'][0]['index']),lambda p:p['units'][1].update(arm=p['units'][0]['arm']),lambda p:p['units'][1].update(observer_enabled=p['units'][0]['observer_enabled']),lambda p:p['units'][1]['world'].update(width=99),lambda p:p['units'][1].update(index=p['units'][0]['seed'])):
   q=copy.deepcopy(PLAN);modify(q);self.assertRaises(ValueError,R.check_plan_pairs,q)
 def test_both_arms_stock_mutation_cannot_pass_pair_identity(self):
  q=copy.deepcopy(PLAN)
  for u in q['units'][:2]:u['world']['changes'][0][-1]=1-u['world']['changes'][0][-1];u['world_sha256']=h(canon(u['world']))
  self.assertRaises(ValueError,R.check_plan_pairs,q)
 def test_exact_pair_parity_not_timing_and_profile_bound(self):
  p,files=synthetic_plan();a,ga,ea,ra=seal(p,files,p['units'][0],1.);b,gb,eb,rb=seal(p,files,p['units'][1],4.);self.assertNotEqual(ga,gb);self.assertEqual(C.pair_check(a,b,ra,rb)['status'],'NATIVE_NORMALIZED_BYTE_EQUAL');self.assertEqual(C.pair_check(a,b,ra,rb)['profile_counts']['nonvisible_paid_score_rows'],1)
  b,gb,eb,rb=seal(p,files,p['units'][1],4.,True);q=C.pair_check(a,b,ra,rb);self.assertEqual(q['status'],'NATIVE_NORMALIZED_DIVERGENCE');self.assertIn('outcome_model_sha256',q['different_top_level_keys'])
  b,gb,eb,rb=seal(p,files,p['units'][1],4.);eb['native_raw_sha256']='0'*64;self.assertRaises(ValueError,C.check,p,p['units'][1],b,eb,rb['raw_sha256'],rb['gzip_sha256'])
  a,ga,ea,ra=seal(p,files,p['units'][0],1.);ea['rows']=[];self.assertRaises(ValueError,C.check,p,p['units'][0],a,ea,ra['raw_sha256'],ra['gzip_sha256'])
 def test_complete_and_divergence_stop_cold(self):
  for divergence in (False,True):
   with self.subTest(divergence=divergence),TemporaryDirectory() as d:
    root=pathlib.Path(d);p,files=synthetic_plan();pr=canon(p)+b'\n';assigned=R.assigned(p['units']);delta={'schema':'i3-history-nonperiodic-support-exclusions/v1','assigned':assigned,'status':'NO_CONFLICT_IN_REVIEWED_SCOPE','global_freshness':'NOT_ESTABLISHED','prior_completed_studies':p['prior_completed_studies']};dr=canon(delta)+b'\n';binding={'schema':'i3-history-nonperiodic-support-binding/v1','manifest_sha256':h(pr),'exclusion_delta_sha256':h(dr),'transport_pins':{}};br=canon(binding)+b'\n';marker={'schema':'i3-history-nonperiodic-support-consumed/v1','ref':p['custody']['claim_ref'],'assigned':assigned,'manifest_sha256':h(pr),'binding_sha256':h(br),'source_commit':p['engine_source_commit'],'transport_pins':{},'status':'CONSUMED_BEFORE_EXPOSURE_NO_RETRY'}
    for name,b in (('PLAN.json',pr),('BINDING.json',br),('EXCLUSION_DELTA.json',dr),('REMOTE_MARKER.json',canon(marker)+b'\n'),('REMOTE_COMMIT.txt',b'a'*40+b'\n')):Run.write(root/name,b)
    dispositions=[]
    for i,u in enumerate(p['units']):
     if divergence and i>1:dispositions.append({'unit':u['unit'],'status':'NOT_STARTED'});continue
     x,gz,env,receipt=seal(p,files,u,float(i+1),divergence and i==1);folder=root/(f'unit-{i:02}');folder.mkdir();Run.write(folder/'ATTEMPT_ENTERED.json',canon(u)+b'\n');Run.write(folder/'ORIGINAL.json.gz',gz);Run.write(folder/'PROFILE.json',canon(env)+b'\n');Run.write(folder/'RECEIPT.json',canon(receipt)+b'\n');dispositions.append({'unit':u['unit'],'status':'SEALED_NATIVE_DEV'})
    if divergence:Run.write(root/'STOP.json',canon({'status':'STOP_NO_RETRY','exception_type':'PermissionError','units':dispositions})+b'\n')
    Run.write(root/'DISPOSITIONS.json',canon(dispositions)+b'\n');r=V.verify(root);self.assertEqual(r['status'],'DEV_PAIRED_PROFILE_DIVERGENCE_STOP' if divergence else 'DEV_PAIRED_PROFILE_PARITY_PASS');self.assertEqual(r['sealed'],2 if divergence else 32);self.assertEqual(r['motor_ticks'],16 if divergence else 256);self.assertEqual(r['return_support_coverage']['status'],'DEV_NONPERIODIC_MIXED_RETURN_CONTRAST_INSUFFICIENT_COVERAGE')
class Snapshot(unittest.TestCase):
 def test_exact_snapshot_prior_ref_drift_and_claim(self):
  ref='refs/heads/i3-old-consumed';prior={ref:'b'*40};refs={ref:'b'*40,'refs/heads/main':'c'*40,Run.REF:'a'*40}
  def raw():return ''.join(sha+'\t'+name+'\n' for name,sha in sorted(refs.items())).encode()
  with patch.object(Run.subprocess,'check_output',side_effect=lambda *a,**k:raw()):
   self.assertEqual(Run.verified_ref_snapshot('a'*40,prior),h(canon({k:v for k,v in refs.items() if k!=Run.REF})))
   refs[ref]='d'*40;self.assertRaises(PermissionError,Run.verified_ref_snapshot,'a'*40,prior)
   refs[ref]='b'*40;refs[Run.ORIGINALS_REF]='d'*40;self.assertRaises(PermissionError,Run.verified_ref_snapshot,'a'*40,prior)
class Admission(unittest.TestCase):
 def setUp(self):
  t=TemporaryDirectory();self.addCleanup(t.cleanup);self.base=pathlib.Path(t.name);self.root=self.base/'work';self.m,self.files=synthetic_plan();self.prior_cold=b'fictional eleventh receipt';self.prior_shadow=b'fictional prior return support';self.m['prior_eleventh_cold_sha256']=h(self.prior_cold);self.m['prior_eleven_ledger_sha256']=h(self.prior_shadow);self.raw=canon(self.m)+b'\n';self.planpath=self.base/'PLAN.json';self.planpath.write_bytes(self.raw);scan={'matching_blob_ids':[],'candidate_numbers':48,'candidate_numbers_sha256':h(canon(sorted(R.check_plan_pairs(self.m)))),'plan_sha256':h(self.raw)};self.history=canon(scan)+b'\n';self.payload=canon({'status':'NO_MATCH_IN_EXACT_RESTORED_PREVIOUS_ELEVEN','candidate_plan_sha256':h(self.raw),'candidate_numbers_sha256':scan['candidate_numbers_sha256'],'candidate_numbers':48,'prior_numeric_coordinates':416,'decoded_originals':224,'stored_files':824,'stored_bytes':13361217,'decoded_original_bytes':79040260,'global_freshness':'NOT_ESTABLISHED','matches':[]})+b'\n';self.pins=Run.pin_files();self.commit='a'*40;self.prereg='b'*40;self.cihead='c'*40;self.tree='d'*40;self.mode='ok'
  self.delta={'schema':'i3-history-nonperiodic-support-exclusions/v1','status':'NO_CONFLICT_IN_REVIEWED_SCOPE','assigned':R.assigned(self.m['units']),'global_freshness':'NOT_ESTABLISHED','unresolved_operational_claims':[],'matching_blob_ids':[],'live_claim_ref_absent':True,'live_originals_ref_absent':True,'live_ref_snapshot_sha256':'e'*64,'history_scan_sha256':h(self.history),'restored_payload_scan_sha256':h(self.payload),'prior_completed_studies':self.m['prior_completed_studies']};self.dr=canon(self.delta)+b'\n';self.b={'schema':'i3-history-nonperiodic-support-binding/v1','prereg_commit':self.prereg,'ci_head':self.cihead,'ci_run':22,'source_commit':self.m['engine_source_commit'],'manifest_sha256':h(self.raw),'transport_pins':self.pins,'exclusion_delta_sha256':h(self.dr),'run_attempt':1,'work_root_sha256':h(str(self.root).encode()),'scope':'INTERNAL_DEV_ONLY'};self.br=canon(self.b)+b'\n';self.mr=canon(Run.marker_payload(self.m,self.raw,self.br,self.pins,self.root))+b'\n';self.args=(self.planpath,self.base/'binding.json',self.base/'delta.json',self.base/'marker.json',self.commit,self.root)
  for name,raw in (('binding.json',self.br),('delta.json',self.dr),('marker.json',self.mr)):(self.base/name).write_bytes(raw)
  self.addCleanup(patch.stopall);patch.object(Run,'verified_ref_snapshot',side_effect=self.snapshot).start()
 def snapshot(self,commit,prior_refs):
  expected={ref:s[key] for s in self.m['prior_completed_studies'] for ref,key in zip(Run.PRIOR_STUDIES[s['schema']][:2],('consumed_commit','original_commit'))};self.assertEqual(prior_refs,expected);self.assertEqual(commit,self.commit)
  if self.mode=='prior-drift':raise PermissionError('prior consumed/original ref changed')
  return self.delta['live_ref_snapshot_sha256']
 def get(self,path):
  for s in self.m['prior_completed_studies']:
   a,b,_=Run.PRIOR_STUDIES[s['schema']]
   if path=='/git/ref/heads/'+a.removeprefix('refs/heads/'):return {'ref':a,'object':{'type':'commit','sha':s['consumed_commit']}}
   if path=='/git/ref/heads/'+b.removeprefix('refs/heads/'):return {'ref':b,'object':{'type':'commit','sha':s['original_commit'] if self.mode!='prior-drift' else '0'*40}}
  if path.startswith('/git/ref/'):return {'ref':Run.REF,'object':{'sha':self.commit if self.mode!='foreign-ref' else '0'*40,'type':'commit','url':'https://api.github.com/repos/'+Run.REPO+'/git/commits/'+self.commit}}
  if path.endswith('/jobs?per_page=100'):return {'total_count':2,'jobs':[{'name':'I3 software (Python '+v+')','status':'completed','conclusion':'success'} for v in ('3.11','3.12')]}
  if path.startswith('/actions/runs/'):return {'id':22,'head_sha':self.cihead,'event':'pull_request','name':'I3 proposal software checks','run_attempt':1,'status':'completed','conclusion':'success' if self.mode!='failed-ci' else 'failure','repository':{'full_name':Run.REPO}}
  if path.startswith('/git/commits/'):
   sha=path.rsplit('/',1)[1];return {'sha':sha,'tree':{'sha':self.tree if self.mode!='foreign-tree' or sha==self.prereg else '0'*40}}
  p=path.removeprefix('/contents/').split('?ref=')[0]
  if p==Run.MARKER:b=self.mr if self.mode!='changed-marker' else b'forged'
  elif p==Run.PLAN_PATH:b=self.raw
  elif p==Run.HISTORY_PATH:b=self.history if self.mode!='changed-history' else b'forged'
  elif p==Run.PAYLOAD_PATH:b=self.payload if self.mode!='changed-payload' else b'forged'
  elif p.endswith('/i3-native-history-mixed-support-dev-20261230/originals/COLD_REPORT.json'):b=self.prior_cold if self.mode!='changed-prior-cold' else b'forged'
  elif p==Run.SHADOW_PATH:b=self.prior_shadow if self.mode!='changed-prior-shadow' else b'forged'
  elif p in {v[2] for v in Run.PRIOR_STUDIES.values()}:b=(ROOT/p.replace('/originals/','/')).read_bytes() if self.mode!='prior-bytes' else b'forged'
  elif p in Run.PIN_FILES:b=(ROOT/p).read_bytes() if self.mode!='changed-transport' else b'forged'
  else:raise AssertionError(path)
  return {'encoding':'base64','path':p,'content':base64.b64encode(b).decode()}
 def verify(self):return Run.marker_check(self.mr,self.commit,self.m,self.raw,self.br,self.dr,self.pins,self.root)
 def test_binding_and_falsifiers(self):
  with patch.object(Run,'get',side_effect=self.get):
   self.assertEqual(self.verify()['prereg_commit'],self.prereg)
   for mode in ('foreign-ref','changed-marker','failed-ci','foreign-tree','changed-transport','prior-drift','prior-bytes','changed-history','changed-payload','changed-prior-cold','changed-prior-shadow'):
    self.mode=mode
    with self.subTest(mode=mode),self.assertRaises(PermissionError):self.verify()
   self.mode='ok'
   with patch.object(Run,'verified_ref_snapshot',return_value='0'*64),self.assertRaises(PermissionError):self.verify()
  self.assertFalse(self.root.exists())
 def test_no_retry_after_native_error(self):
  with patch.object(Run,'plan',return_value=self.m),patch.object(Run,'get',side_effect=self.get),patch('i3.runtime.life.run_life',side_effect=RuntimeError('fixture')) as native:
   self.mode='foreign-ref'
   with self.assertRaises(PermissionError):Run.execute(*self.args)
   native.assert_not_called();self.assertFalse(self.root.exists());self.mode='ok'
   with self.assertRaises(RuntimeError):Run.execute(*self.args)
   with self.assertRaises(PermissionError):Run.execute(*self.args)
   self.assertEqual(native.call_count,1)
  self.assertEqual(V.verify(self.root)['status'],'DEV_PAIRED_PROFILE_INCOMPLETE_NO_RETRY')
 def test_actual_runner_stops_on_first_paired_divergence_with_mocked_native(self):
  a=native_fixture(self.m,self.files,self.m['units'][0],1.);b=native_fixture(self.m,self.files,self.m['units'][1],4.);b['outcome_model_sha256']='3'*64;prof=MagicMock();prof.__enter__.return_value=prof;prof.rows.return_value=profile_fixture(b,self.m['units'][1])
  with patch.object(Run,'plan',return_value=self.m),patch.object(Run,'get',side_effect=self.get),patch('i3.runtime.life.run_life',side_effect=[a,b]) as native,patch('tools.i3_history_representation_probe.HistoryRepresentationProbe',return_value=prof):
   with self.assertRaisesRegex(PermissionError,'PAIR_DIVERGENCE'):Run.execute(*self.args)
   self.assertEqual(native.call_count,2);self.assertEqual(native.call_args_list[0].args[2],native.call_args_list[1].args[2]);self.assertEqual(native.call_args_list[0].args[1].name,native.call_args_list[1].args[1].name)
  q=V.verify(self.root);self.assertEqual(q['status'],'DEV_PAIRED_PROFILE_DIVERGENCE_STOP');self.assertEqual(q['sealed'],2);self.assertFalse((self.root/'unit-02').exists())

if __name__=='__main__':unittest.main()
