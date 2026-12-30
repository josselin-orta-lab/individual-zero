"""Candidate dispatcher assembly boundary: fake transports, no new life."""
import hashlib,json,os,pathlib,sys,unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch,MagicMock
from tools import i3_return_v2_dispatch as D
from tools import i3_return_v2_launch as L

class DispatchBoundary(unittest.TestCase):
 def setUp(self):
    t=TemporaryDirectory();self.addCleanup(t.cleanup);self.base=pathlib.Path(t.name);self.workspace=self.base/'workspace';self.temp=self.base/'runner';self.workspace.mkdir();self.temp.mkdir();self.addCleanup(patch.stopall);patch.object(D.F,'ROOT',self.workspace).start()
    self.head='a'*40;self.ref=L.REPO+'/'+L.WORKFLOW+'@refs/heads/main';self.env={'GITHUB_ACTIONS':'true','GITHUB_REPOSITORY':L.REPO,'GITHUB_EVENT_NAME':'workflow_dispatch','GITHUB_REF':'refs/heads/main','GITHUB_RUN_ATTEMPT':'1','GITHUB_WORKFLOW_REF':self.ref,'GITHUB_SHA':self.head,'GITHUB_RUN_ID':'321','GITHUB_WORKSPACE':str(self.workspace),'RUNNER_TEMP':str(self.temp),'GITHUB_TOKEN':'fake-writer','F1L_PROTECTION_AUDIT_TOKEN':'fake-audit','ACTIONS_RUNTIME_TOKEN':'fake-runtime','ACTIONS_RESULTS_URL':'https://results-receiver.actions.githubusercontent.com','OTHER_SECRET':'not-for-sdk'}
    self.ctx={'repository':L.REPO,'event':'workflow_dispatch','ref':'refs/heads/main','workflow_ref':self.ref,'run_id':321,'run_attempt':1,'launcher_commit':self.head,'python_version':'3.12.16'}
    self.args={'ci_run':123,'artifact':456,'delta_sha':'d'*64,'confirmation':D.CONFIRM}
 def exact(self,env=None,ctx=None,args=None):
    return D.exact_context(self.env if env is None else env,self.ctx if ctx is None else ctx,**(self.args if args is None else args))
 def test_exact_context_and_sdk_credentials(self):
    p=self.exact();self.assertEqual(p['root'],self.temp/'i3-return-v2'/'321');self.assertFalse(any(q.exists() for q in p.values()));env=D.sdk_environment(self.env);self.assertEqual(env['ACTIONS_RUNTIME_TOKEN'],'fake-runtime');self.assertNotIn('GITHUB_TOKEN',env);self.assertNotIn('F1L_PROTECTION_AUDIT_TOKEN',env);self.assertNotIn('OTHER_SECRET',env)
    for key,value in (('GITHUB_EVENT_NAME','pull_request'),('GITHUB_REF','refs/heads/other'),('GITHUB_RUN_ATTEMPT','2'),('GITHUB_WORKFLOW_REF','other'),('GITHUB_SHA','b'*40),('F1L_PROTECTION_AUDIT_TOKEN','fake-writer'),('ACTIONS_RUNTIME_TOKEN',''),('GITHUB_WORKSPACE',str(self.temp))):
      with self.subTest(key=key),self.assertRaises(PermissionError):self.exact(env=self.env|{key:value})
    for change in ({'confirmation':'YES'},{'artifact':0},{'ci_run':321},{'delta_sha':'wrong'}):
      with self.assertRaises(PermissionError):self.exact(args=self.args|change)
    p['root'].parent.mkdir();p['root'].mkdir()
    with self.assertRaises(PermissionError):self.exact()
 def test_tracked_and_untracked_checkout_boundary(self):
    helper=self.workspace/'tools/i3_return_v2_sdk/helper.mjs';helper.parent.mkdir(parents=True);lock=helper.parent/'package-lock.json';helper.write_bytes(b'helper');lock.write_bytes(b'lock')
    with patch.object(D,'HELPER_SHA',D.h(b'helper')),patch.object(D,'LOCK_SHA',D.h(b'lock')):
      with patch.object(D.subprocess,'check_output',side_effect=[self.head+'\n','?? tools/i3_return_v2_sdk/node_modules/\0']):self.assertEqual(D.checkout_exact(self.ctx),helper)
      for status in (' M tools/i3_return_v2_launch.py\0','?? untrusted.py\0','?? tools/i3_return_v2_sdk/other/\0'):
        with patch.object(D.subprocess,'check_output',side_effect=[self.head+'\n',status]),self.assertRaises(PermissionError):D.checkout_exact(self.ctx)
 def test_inherited_credentials_removed_before_git(self):
    from tools.i3_return_v2_dispatch_action.entry import split_credentials
    env=dict(self.env);trusted=split_credentials(env)
    for key in ('GITHUB_TOKEN','F1L_PROTECTION_AUDIT_TOKEN','ACTIONS_RUNTIME_TOKEN'):
      self.assertEqual(trusted[key],self.env[key]);self.assertNotIn(key,env)
    self.assertEqual(env['GITHUB_SHA'],self.head)
 def prereg_fixture(self):
    raw=b'fictional exact evidence, not the frozen archive';sha=hashlib.sha256(raw).hexdigest();names=['OPERATIONAL_MANIFEST_V1.json','OPERATIONAL_MANIFEST_V1.sha256','BATCH_COMMITMENT_V1.json','OPERATIONAL_EVIDENCE.zip'];assets=[{'id':i+1,'name':n,'sha256':sha if n==names[-1] else '0'*64,'bytes':len(raw) if n==names[-1] else 5} for i,n in enumerate(names)];m={'custody':{'prereg_assets':names,'input_bundle_sha256':sha,'input_bundle_bytes':len(raw)}};report={'status':'PREFLIGHT_COMPLETE_NOT_CONSUMED','blockers':[],'binding':{'fictional':1},'checks':{'preregistration':{'status':'PASS','value':{'resolved_commit':L.PUBLICATION,'release_id':88,'assets':assets}}}};return raw,m,report
 def test_materialize_exact_only(self):
    raw,m,report=self.prereg_fixture();reader=MagicMock();reader.get.return_value=raw;path=self.temp/'OPERATIONAL_EVIDENCE.zip'
    with patch.object(D.F,'verify',return_value={'input_evidence':'BYTES_RECHECKED','launch_authority':'NONE'}) as verify:
      r=D.materialize_bundle(reader,report,m,path);self.assertEqual(r['sha256'],hashlib.sha256(raw).hexdigest());self.assertEqual(path.read_bytes(),raw);reader.get.assert_called_once_with('/releases/assets/4',binary=True);verify.assert_called_once_with(path)
      with self.assertRaises(FileExistsError):D.materialize_bundle(reader,report,m,path)
    path.unlink();reader.get.reset_mock();reader.get.return_value=b'wrong'
    with self.assertRaises(PermissionError):D.materialize_bundle(reader,report,m,path)
    self.assertFalse(path.exists())
    reader.get.reset_mock();report['checks']['preregistration']['value']['assets'][3]['id']=1
    with self.assertRaises(PermissionError):D.materialize_bundle(reader,report,m,path)
    reader.get.assert_not_called()
 def mock_setup(self):
    raw,m,report=self.prereg_fixture();patch.object(L,'context',return_value=self.ctx).start();patch.object(D,'checkout_exact',return_value=self.workspace/'helper.mjs').start();read=patch.object(L,'GitHubRead').start();patch.object(L,'remote_delta',return_value=b'fixture-delta').start();audit=patch.object(L,'audit_live',return_value=report).start();patch.object(D.F,'read_manifest',return_value=m).start();p=self.workspace/'manifest';p.write_bytes(b'fictional');patch.object(D.F,'MANIFEST',p).start();materialize=patch.object(D,'materialize_bundle',return_value={'sha256':'fixture'}).start();custody=patch.object(D,'actions_custody').start();writer=patch.object(L,'GitHubWriter').start();launch=patch.object(L,'launch_once').start();return read,audit,materialize,custody,writer,launch
 def test_blocked_preflight_never_constructs_writer(self):
    read,audit,materialize,custody,writer,launch=self.mock_setup();audit.return_value={'status':'BLOCKED','blockers':['preregistration'],'binding':None}
    with self.assertRaises(PermissionError):D.dispatch(self.env,node=pathlib.Path(sys.executable).resolve(),**self.args)
    for x in (materialize,custody,writer,launch):x.assert_not_called()
    self.assertFalse((self.temp/'i3-return-v2').exists())
 def test_adapter_wiring_and_raw_ack_required(self):
    read,audit,materialize,custody,writer,launch=self.mock_setup();anchor,preserve=MagicMock(),MagicMock();saved={}
    def build(**kw):saved.update(kw);return anchor,preserve
    custody.side_effect=build
    def result(*a,**kw):
      saved['journal']({'status':'IMMUTABLE_RAW_READBACK','release_id':9,'target':'b'*40,'assets':{}})
      return [{'custody':'ANCHOR_ACKNOWLEDGED','unit':str(i)} for i in range(16)]
    launch.side_effect=result;res=D.dispatch(self.env,node=pathlib.Path(sys.executable).resolve(),**self.args)
    self.assertEqual(res['status'],'RETURN_V2_INTERNAL_RAW_READBACK_ONLY');reader_token,audit_token=read.call_args.args;self.assertEqual((reader_token,audit_token),('fake-writer','fake-audit'));self.assertEqual(writer.call_args.args,('fake-writer','fake-audit'));self.assertEqual(saved['asset_token'],'fake-writer');self.assertEqual(saved['env']['ACTIONS_RUNTIME_TOKEN'],'fake-runtime');self.assertNotIn('GITHUB_TOKEN',saved['env']);self.assertNotIn('F1L_PROTECTION_AUDIT_TOKEN',saved['env']);self.assertEqual(launch.call_args.kwargs['publish_anchor'],anchor);self.assertEqual(launch.call_args.kwargs['preserve_raw'],preserve);self.assertEqual(launch.call_count,1)
    self.assertTrue(saved['journal'].file.closed);self.assertFalse(saved['root'].exists())
    with self.assertRaises(PermissionError):D.dispatch(self.env,node=pathlib.Path(sys.executable).resolve(),**self.args)
    self.assertEqual(launch.call_count,1)
 def test_no_raw_ack_never_reports_success(self):
    read,audit,materialize,custody,writer,launch=self.mock_setup();custody.return_value=(MagicMock(),MagicMock());launch.return_value=[{'custody':'ANCHOR_ACKNOWLEDGED'} for _ in range(16)]
    with self.assertRaises(PermissionError):D.dispatch(self.env,node=pathlib.Path(sys.executable).resolve(),**self.args)
    self.assertEqual(launch.call_count,1)

if __name__=='__main__':unittest.main()
