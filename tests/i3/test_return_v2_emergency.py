"""Synthetic stopped-copy emergency retention, never native or external upload."""
import pathlib,tarfile,json,unittest,io,zipfile
from hashlib import sha256
from tools.i3_return_v2_custody_http import download_actions_zip
from tools import i3_return_v2_custody_packet as P
from tempfile import TemporaryDirectory
from unittest.mock import patch,MagicMock
from tools import i3_return_v2_emergency as E
from tools import i3_return_v2_launch as L
class Emergency(unittest.TestCase):
 def setUp(self):
    t=TemporaryDirectory();self.addCleanup(t.cleanup);self.base=pathlib.Path(t.name);self.env={'GITHUB_ACTIONS':'true','GITHUB_REPOSITORY':L.REPO,'GITHUB_EVENT_NAME':'workflow_dispatch','GITHUB_REF':'refs/heads/main','GITHUB_RUN_ATTEMPT':'1','GITHUB_WORKFLOW_REF':L.REPO+'/'+L.WORKFLOW+'@refs/heads/main','GITHUB_RUN_ID':'22','GITHUB_SHA':'a'*40,'RUNNER_TEMP':str(self.base)};self.paths=E.paths(self.env)
 def test_no_live_or_foreign_copy(self):
    with self.assertRaises(PermissionError):E.prepare_after_stop(self.env,MagicMock(),MagicMock(),writer_step_terminal=False)
    with self.assertRaises(PermissionError):E.prepare_after_stop(self.env|{'GITHUB_EVENT_NAME':'pull_request'},MagicMock(),MagicMock(),writer_step_terminal=True)
    self.assertFalse(self.paths['emergency'].exists())
 def test_missing_root_is_explicit_not_reconstructed(self):
    r=E.prepare_after_stop(self.env,MagicMock(),MagicMock(),writer_step_terminal=True);self.assertTrue(r['upload_emergency']);self.assertEqual(r['publication_authority'],'NONE')
    with tarfile.open(self.paths['emergency']/'fallback.tar.gz','r:gz') as t:
      self.assertEqual(t.getnames(),['FALLBACK_INDEX.json']);inv=json.loads(t.extractfile('FALLBACK_INDEX.json').read());self.assertTrue(inv['source_absent']);self.assertEqual(inv['publication_authority'],'NONE');self.assertEqual(len(inv['all_assigned']),16)
    with self.assertRaises(PermissionError):E.prepare_after_stop(self.env,MagicMock(),MagicMock(),writer_step_terminal=True)
 def test_stopped_root_exact_allowlist_and_never_repeat_confirmed(self):
    self.paths['root'].mkdir(parents=True);(self.paths['root']/'REMOTE_PENDING.json').write_bytes(b'fictional pending');(self.paths['root']/'unclassified').write_bytes(b'not exported')
    with patch.object(E,'raw_confirmed',return_value=True),patch.object(E,'fallback_confirmed') as verify:
      result=E.prepare_after_stop(self.env,MagicMock(),MagicMock(),writer_step_terminal=True);self.assertFalse(result['upload_emergency']);verify.assert_not_called();self.assertFalse(self.paths['emergency'].exists())
    with patch.object(E,'raw_confirmed',side_effect=PermissionError('fixture')),patch.object(E,'fallback_confirmed',return_value=True):
      result=E.prepare_after_stop(self.env,MagicMock(),MagicMock(),writer_step_terminal=True);self.assertFalse(result['upload_emergency']);self.assertFalse(self.paths['emergency'].exists())
    result=E.prepare_after_stop(self.env,MagicMock(),MagicMock(),writer_step_terminal=True);self.assertTrue(result['upload_emergency']);self.assertEqual(result['artifact_name'],'i3-return-v2-22-attempt1-emergency-stopped-copy')
    with tarfile.open(self.paths['emergency']/'fallback.tar.gz','r:gz') as t:
      self.assertEqual(set(t.getnames()),{'REMOTE_PENDING.json','FALLBACK_INDEX.json'});self.assertEqual(t.extractfile('REMOTE_PENDING.json').read(),b'fictional pending');inv=json.loads(t.extractfile('FALLBACK_INDEX.json').read());self.assertEqual(inv['unclassified_count'],1)
 def test_actual_download_adapter_revalidates_exact_fallback(self):
    # No external network or SDK call: the real HTTP adapter consumes a bounded
    # response fixture, not a bypassing test double for the destination contract.
    raw=b'fictional stopped-copy archive';z=io.BytesIO()
    with zipfile.ZipFile(z,'w',compression=zipfile.ZIP_DEFLATED) as f:f.writestr('fallback.tar.gz',raw)
    archive=z.getvalue();digest=sha256(archive).hexdigest();expiry='2027-03-30T12:00:00Z';record={'status':'ACTIONS_FALLBACK_READBACK_ONLY','artifact_id':93,'artifact_zip_sha256':digest,'expires_at':expiry,'archive':{'sha256':sha256(raw).hexdigest(),'bytes':len(raw),'index_sha256':'b'*64},'publication_authority':'NONE'};self.paths['fallback'].mkdir();receipt=self.paths['fallback']/'FALLBACK_RECEIPT.json';receipt.write_bytes(P.canonical(record))
    meta={'id':93,'name':'i3-return-v2-22-attempt1-fallback-raw','expired':False,'size_in_bytes':len(archive),'digest':'sha256:'+digest,'expires_at':expiry,'created_at':'2026-12-30T12:00:00Z','workflow_run':{'id':22,'head_sha':'a'*40,'repository_id':E.REPO_ID,'head_repository_id':E.REPO_ID,'head_branch':'main'}}
    api=MagicMock();api.get.return_value=meta
    class Response(io.BytesIO):
      status=200
      def __init__(self,url):super().__init__(archive);self.url=url
      def geturl(self):return self.url
    class Opener:
      def open(self,request,timeout):
       if request.full_url!='https://api.github.com/repos/'+L.REPO+'/actions/artifacts/93/zip':raise AssertionError(request.full_url)
       return Response(request.full_url)
    download=lambda aid,path,size,d:download_actions_zip('fixture-token',aid,path,size,d,Opener())
    with patch.object(E,'raw_confirmed',side_effect=FileNotFoundError):
      result=E.prepare_after_stop(self.env,api,download,writer_step_terminal=True)
    self.assertEqual(result['status'],'FALLBACK_REMOTE_READBACK_CONFIRMED');self.assertFalse(result['upload_emergency']);self.assertFalse(self.paths['emergency'].exists())
    # Exact metadata can never override an incorrect inner digest.
    record['archive']['sha256']='0'*64;receipt.write_bytes(P.canonical(record))
    with self.assertRaises(PermissionError):E.fallback_confirmed(api,download,self.paths)
    record['archive']['sha256']=sha256(raw).hexdigest();receipt.write_bytes(P.canonical(record));meta['workflow_run']['head_branch']='foreign'
    with self.assertRaises(PermissionError):E.fallback_confirmed(api,download,self.paths)
    meta['workflow_run']['head_branch']='main';meta['created_at']='2027-04-01T12:00:00Z'
    with self.assertRaises(PermissionError):E.fallback_confirmed(api,download,self.paths)
if __name__=='__main__':unittest.main()
