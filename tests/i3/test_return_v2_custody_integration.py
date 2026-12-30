"""Actual launcher + custody software boundary with fully fictitious transport."""
import base64
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch,Mock
from tools import i3_return_v2_launch as L
from tools import i3_return_v2_custody as C
from tools import i3_return_v2_custody_packet as P
from tools import i3_return_v2_custody_release as R
from test_return_v2_launch import Writer,ctx,delta,preflight,manifest,frozen_allocation_fixture

class ReleaseFixture:
    def __init__(self,claim_writer):
        self.claim_writer=claim_writer;self.release=None;self.assets={};self.published=False;self.calls=[]
    def get(self,path,**kwargs):
        if path=='':return {'full_name':L.REPO}
        if path=='/immutable-releases':return {'enabled':True}
        if path.startswith('/git/ref/heads/'):return {'ref':L.REF,'object':{'type':'commit','sha':'c'*40}}
        if path.startswith('/contents/'):return {'sha':self.claim_writer.blob,'encoding':'base64','content':base64.b64encode(self.claim_writer.raw).decode()}
        if path=='/git/ref/tags/'+R.TAG:
            if not self.published:raise R.NotFound()
            return {'object':{'type':'commit','sha':'c'*40}}
        if path=='/releases/77':return deepcopy(self.release)
        raise AssertionError(path)
    def list_all(self,path):
        if path=='/releases':return []
        if path=='/releases/77/assets':return [i[0] for i in self.assets.values()]
        raise AssertionError(path)
    def verify_asset(self,iid,size,digest):
        b=self.assets[iid][1]
        return {'id':iid,'bytes':len(b),'sha256':R.h(b)}
    def create_draft(self,p):
        self.calls.append('draft')
        self.release={**p,'id':77,'upload_url':f'https://uploads.github.com/repos/{L.REPO}/releases/77/assets{{?name,label}}'}
        return deepcopy(self.release)
    def upload_asset(self,rid,name,raw):
        self.calls.append(name);i=len(self.assets)+100
        x={'id':i,'name':name,'state':'uploaded','size':len(raw),'digest':'sha256:'+R.h(raw)}
        self.assets[i]=(x,raw);return x
    def publish_draft_once(self,rid):
        self.calls.append('publish');self.published=True
        self.release.update(draft=False,immutable=True)
        return deepcopy(self.release)

class CustodyIntegrationTests(unittest.TestCase):
    def setUp(self):
        from i3.lab import perception_return_dev_allocation as allocation_module
        substitution=patch.object(allocation_module,'allocation_bytes',side_effect=frozen_allocation_fixture)
        substitution.start()
        self.addCleanup(substitution.stop)
    def make_fixture(self,d,claim_writer):
        from i3.lab.perception_return_dev_allocation import allocation_bytes
        root=Path(d)/'run';out=Path(d)/'raw';bundle=Path(d)/'fixture.zip';bundle.write_bytes(b'NOT REAL INPUT')
        external=P.external_inputs(L.frozen.MANIFEST.read_bytes(),allocation_bytes())
        input_receipt=P._strict(external['INPUT_SHA256.json'])
        input_receipt['bundle_status']='EXACT_BYTES_ONLY_RECHECK_REQUIRED'  # fixture, not a real bundle
        external['INPUT_SHA256.json']=P.canonical(input_receipt)
        fake_api=ReleaseFixture(claim_writer);fallback=Mock();journal=Mock()
        # Explicit fixture only. Real frozen input verification must not pass without exact ZIP.
        with patch.object(L.frozen,'verify',return_value={'input_evidence':'BYTES_RECHECKED','launch_authority':'NONE'}),              patch.object(P,'external_inputs',return_value=external):
            c=C.ReturnCustody(root=root, output=out,evidence_bundle=bundle,run_id=321,launcher_commit='a'*40,
                              release_api=fake_api,writer_factory=lambda target:fake_api,fallback=fallback,journal=journal)
        return root,out,c,fake_api,fallback
    def test_missing_original_bundle_blocks_real_callback_construction(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/'run';out=Path(d)/'raw'
            self.assertRaises((OSError,ValueError,PermissionError), C.ReturnCustody,
                root=root,output=out,evidence_bundle=Path(d)/'missing.zip',run_id=321,launcher_commit='a'*40,
                release_api=Mock(),writer_factory=Mock(),fallback=Mock(),journal=Mock())
            self.assertFalse(root.exists())
    def test_confirmed_claim_and_native_fixture_failure_reaches_verified_raw_path(self):
        writer=Writer()
        with tempfile.TemporaryDirectory() as d:
            root,out,c,api,fallback=self.make_fixture(d,writer)
            with patch.object(L,'context',return_value=ctx()),patch.object(L,'audit_live',return_value=preflight()),                  patch.object(L,'run_bound_units',side_effect=ValueError('fixture native interruption')) as run:
                with self.assertRaisesRegex(ValueError,'fixture native interruption'):
                    L.launch_once(writer,root,ci_run=123,delta=delta(),publish_anchor=Mock(),preserve_raw=c)
            run.assert_called_once();fallback.assert_not_called()
            self.assertTrue(api.published);self.assertEqual(set(api.calls[1:-1]),R.ASSETS)
            self.assertEqual(api.calls[0],'draft');self.assertEqual(api.calls[-1],'publish')
            self.assertFalse(list(root.rglob('*.sqlite3')))
            self.assertTrue((out/'ORIGINALS.tar.gz').exists())
            with self.assertRaises(PermissionError):c(root,None,manifest()['custody'])
    def test_ambiguous_claim_only_fallback(self):
        writer=Writer('ambiguous')
        with tempfile.TemporaryDirectory() as d:
            root,out,c,api,fallback=self.make_fixture(d,writer)
            with patch.object(L,'context',return_value=ctx()),patch.object(L,'audit_live',return_value=preflight()),                  patch.object(L,'run_bound_units') as run:
                with self.assertRaises(L.RemoteError):
                    L.launch_once(writer,root,ci_run=123,delta=delta(),publish_anchor=Mock(),preserve_raw=c)
            run.assert_not_called();fallback.assert_called_once_with(root,out,'NO_CONFIRMED_RAW_PERMIT')
            self.assertEqual(api.calls,[])
            self.assertFalse(list(root.rglob('*.sqlite3')))
    def test_unknown_file_after_confirmed_claim_goes_to_fallback(self):
        writer=Writer()
        with tempfile.TemporaryDirectory() as d:
            root,out,c,api,fallback=self.make_fixture(d,writer)
            def run(*a,**kw):
                (root/'UNKNOWN_PRIVATE.txt').write_text('fictional unrelated')
                return []
            with patch.object(L,'context',return_value=ctx()),patch.object(L,'audit_live',return_value=preflight()),                  patch.object(L,'run_bound_units',side_effect=run):
                with self.assertRaisesRegex(PermissionError,'unclassified'):
                    L.launch_once(writer,root,ci_run=123,delta=delta(),publish_anchor=Mock(),preserve_raw=c)
            fallback.assert_called_once_with(root,out,'RAW_PRESERVATION_STOPPED')
            self.assertEqual(api.calls,[])
    def test_actions_factory_binds_distinct_bridges_and_fallback(self):
        import shutil,os,zipfile
        from hashlib import sha256
        from tools.i3_return_v2_custody_anchor import REPO_ID
        from i3.lab.perception_return_dev_allocation import allocation_bytes
        if shutil.which("node") is None:self.skipTest("Node runtime unavailable")
        with tempfile.TemporaryDirectory() as d:
            base=Path(d);root=base/"run";out=base/"raw";fallback=base/"fallback"
            bundle=base/"fixture.zip";bundle.write_bytes(b"NOT REAL INPUT")
            helper=base/"helper.mjs";helper.write_text("// fixture only")
            lock=base/"package-lock.json";lock.write_text("{}")
            head="a"*40;run_id=321
            env={"GITHUB_ACTIONS":"true","GITHUB_REPOSITORY":L.REPO,"GITHUB_REF":"refs/heads/main",
                 "GITHUB_RUN_ATTEMPT":"1","GITHUB_RUN_ID":str(run_id),"GITHUB_SHA":head,
                 "RUNNER_TEMP":d,"ACTIONS_RUNTIME_TOKEN":"fictional-runtime",
                 "ACTIONS_RESULTS_URL":"https://results-receiver.actions.githubusercontent.com/"}
            external=P.external_inputs(L.frozen.MANIFEST.read_bytes(),allocation_bytes())
            input_receipt=P._strict(external["INPUT_SHA256.json"])
            input_receipt["bundle_status"]="EXACT_BYTES_ONLY_RECHECK_REQUIRED"
            external["INPUT_SHA256.json"]=P.canonical(input_receipt)
            api=Mock();kwargs=dict(root=root,output=out,fallback_output=fallback,evidence_bundle=bundle,
                 run_id=run_id,launcher_commit=head,reader=api,asset_token="fictional-read",
                 writer_factory=Mock(),journal=Mock(),node=Path(shutil.which("node")).resolve(),
                 helper=helper,helper_sha=sha256(helper.read_bytes()).hexdigest(),
                 lock_sha=sha256(lock.read_bytes()).hexdigest(),env=env)
            with self.assertRaises((ValueError,PermissionError,OSError)):
                C.actions_custody(**kwargs) # real frozen verification cannot be replaced by fixture
            with patch.object(L.frozen,"verify",return_value={"input_evidence":"BYTES_RECHECKED","launch_authority":"NONE"}),patch.object(P,"external_inputs",return_value=external):
                anchor,c=C.actions_custody(**kwargs)
                with self.assertRaises(PermissionError):C.actions_custody(**{**kwargs,"fallback_output":out})
            self.assertIsNot(anchor.uploader,c.fallback.upload)
            self.assertEqual(anchor.uploader.phase,"anchor")
            self.assertEqual(c.fallback.upload.phase,"fallback")
            self.assertEqual(c.fallback.upload.env["ACTIONS_RUNTIME_TOKEN"],"fictional-runtime")
            self.assertNotIn("fictional-read",c.fallback.upload.env.values())
            # Simulated SDK creates exactly the actual stopped-copy bytes; mocked HTTP readback.
            source_zip=base/"stub.zip"
            def upload(name,path):
                with zipfile.ZipFile(source_zip,"x") as z:z.write(path,"fallback.tar.gz")
                raw=source_zip.read_bytes();digest=P.H(raw)
                api.get.return_value={"id":42,"name":name,"expired":False,"size_in_bytes":len(raw),"digest":"sha256:"+digest,
                    "created_at":"2026-12-30T14:00:00Z","expires_at":"2027-03-30T14:00:00Z",
                    "workflow_run":{"id":run_id,"head_sha":head,"head_branch":"main","repository_id":REPO_ID,"head_repository_id":REPO_ID}}
                return {"id":42,"size":len(raw),"digest":digest}
            def download(aid,p,size,digest):p.write_bytes(source_zip.read_bytes())
            c.fallback.upload=upload;c.fallback.download=download
            writer=Writer("ambiguous")
            with patch.object(L,"context",return_value=ctx()),patch.object(L,"audit_live",return_value=preflight()),patch.object(L,"run_bound_units") as run:
                with self.assertRaises(L.RemoteError):
                    L.launch_once(writer,root,ci_run=123,delta=delta(),publish_anchor=anchor,preserve_raw=c)
            run.assert_not_called();kwargs["writer_factory"].assert_not_called()
            self.assertTrue((fallback/"FALLBACK_RECEIPT.json").is_file())
            self.assertEqual(P._strict((fallback/"FALLBACK_RECEIPT.json").read_bytes())["publication_authority"],"NONE")
            self.assertFalse(list(root.rglob("*.sqlite3")))
