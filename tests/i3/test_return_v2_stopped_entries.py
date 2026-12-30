"""Synthetic trusted stopped entry contexts, no native or external write."""
import pathlib,unittest,os,json
from tempfile import TemporaryDirectory
from unittest.mock import patch,MagicMock
from tools import i3_return_v2_cold_entry as C
from tools import i3_return_v2_emergency_entry as E
from tools import i3_return_v2_launch as L
from tools import i3_return_v2_dispatch as D
from tools import i3_return_v2_cold_publish as Pub
from tools import i3_return_v2_custody_release as R
from tools import i3_return_v2_custody_packet as P
class StoppedEntries(unittest.TestCase):
 def setUp(self):
  t=TemporaryDirectory();self.addCleanup(t.cleanup);self.base=pathlib.Path(t.name);self.workspace=self.base/'repo';self.temp=self.base/'runner';self.workspace.mkdir();self.temp.mkdir();self.ref=L.REPO+'/'+L.WORKFLOW+'@refs/heads/main';self.head='a'*40;self.env={'GITHUB_ACTIONS':'true','GITHUB_REPOSITORY':L.REPO,'GITHUB_EVENT_NAME':'workflow_dispatch','GITHUB_REF':'refs/heads/main','GITHUB_RUN_ATTEMPT':'1','GITHUB_WORKFLOW_REF':self.ref,'GITHUB_RUN_ID':'99','GITHUB_SHA':self.head,'GITHUB_WORKSPACE':str(self.workspace),'RUNNER_TEMP':str(self.temp),'GITHUB_TOKEN':'fake-writer','F1L_PROTECTION_AUDIT_TOKEN':'fake-audit','I3_CONFIRMATION':D.CONFIRM};self.ctx={'run_id':99,'launcher_commit':self.head,'run_attempt':1,'event':'workflow_dispatch','repository':L.REPO,'workflow_ref':self.ref,'python_version':'3.12.16'}
 def test_cold_context_and_writer_stopped(self):
  with patch.object(D.F,'ROOT',self.workspace):
   self.assertEqual(C.check_context(self.env,self.ctx),self.temp/'i3-return-v2-cold-99')
   for k,v in (('GITHUB_EVENT_NAME','pull_request'),('GITHUB_RUN_ATTEMPT','2'),('I3_CONFIRMATION','yes'),('F1L_PROTECTION_AUDIT_TOKEN','fake-writer')):
    with self.assertRaises(PermissionError):C.check_context(self.env|{k:v},self.ctx)
  api=MagicMock();api.get.return_value={'id':99,'head_sha':self.head,'path':L.WORKFLOW,'event':'workflow_dispatch','run_attempt':1,'repository':{'full_name':L.REPO}}
  with patch.object(L,'all_pages',return_value=[{'name':'execute-native','status':'in_progress','conclusion':None}]):
   with self.assertRaises(PermissionError):C.verify_same_original_run(api,self.ctx)
 def test_cold_same_original_run_only(self):
  api=MagicMock();target='b'*40;claim={'commit':target,'claim':{'run_id':99,'run_attempt':1,'launcher_commit':self.head}};b=P.canonical(claim);raw={'id':4,'target_commitish':target,'tag_name':R.TAG,'draft':False,'immutable':True};assets=[{'id':i,'name':name,'size':len(b),'digest':'sha256:'+Pub.h(b)} for i,name in enumerate(sorted(R.ASSETS),1)]
  def get(path,**kw):
   if path.startswith('/actions/runs/'):return {'id':99,'head_sha':self.head,'path':L.WORKFLOW,'event':'workflow_dispatch','run_attempt':1,'repository':{'full_name':L.REPO}}
   if path.startswith('/releases/tags/'):return raw
   if path.startswith('/releases/assets/'):return b
   raise AssertionError(path)
  api.get.side_effect=get
  with patch.object(L,'all_pages',side_effect=lambda a,path,*args:[{'name':'execute-native','status':'completed','conclusion':'success'}] if path.startswith('/actions/') else assets),patch.object(R,'verify_consumption') as verify:
   self.assertEqual(C.verify_same_original_run(api,self.ctx),target);verify.assert_called_once()
 def test_emergency_fixed_path_output_and_no_arbitrary_env(self):
  out=self.temp/'github_output';out.write_text('');env=self.env|{'GITHUB_OUTPUT':str(out),'I3_WRITER_STEP_OUTCOME':'failure'};reader=MagicMock();reader.get.return_value={'id':99,'head_sha':self.head,'path':L.WORKFLOW,'event':'workflow_dispatch','run_attempt':1,'repository':{'full_name':L.REPO}}
  with patch.dict(os.environ,env,clear=True),patch.object(L,'GitHubRead',return_value=reader),patch.object(E.E,'prepare_after_stop',return_value={'status':'EMERGENCY_STOPPED_COPY_READY_NO_PUBLICATION','upload_emergency':True,'artifact_name':'i3-return-v2-99-attempt1-emergency-stopped-copy'}) as prep:
   self.assertEqual(E.main(),0);self.assertEqual(out.read_text(),'ready=true\nartifact_name=i3-return-v2-99-attempt1-emergency-stopped-copy\narchive='+str(self.temp/'i3-return-v2-emergency-99/fallback.tar.gz')+'\n');self.assertTrue(prep.call_args.kwargs['writer_step_terminal']);self.assertNotIn('GITHUB_TOKEN',os.environ)
if __name__=='__main__':unittest.main()
