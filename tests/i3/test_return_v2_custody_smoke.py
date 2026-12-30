"""Static and synthetic checks only for the separate Actions smoke."""
import io,json,hashlib,tarfile,zipfile,unittest,shutil,subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from tools import i3_return_v2_custody_smoke_readback as S
from scripts.check_engine_repository import unexpected_workflows

ROOT=Path(__file__).resolve().parents[2]

class SmokeTests(unittest.TestCase):
    def test_exact_workflow_only_no_scientific_trigger(self):
        name="i3-return-v2-custody-smoke-20261230.yml"
        self.assertEqual(unexpected_workflows([Path(name)],active_ci="i1-current.yml"),[])
        self.assertEqual(unexpected_workflows([Path("i3-return-v2-custody-smoke-other.yml")],active_ci="i1-current.yml"),["i3-return-v2-custody-smoke-other.yml"])
        archive=ROOT/"archive/i3/workflows/i3-return-v2-custody-smoke-20261230-original.yml"
        raw=archive.read_bytes()
        self.assertEqual(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),"87e209a6e9eeee9268018b97a198fbbfaf94cbd3")
        text=raw.decode()
        header=text.split("\njobs:\n")[0]
        self.assertIn("  push:\n    branches: [main]\n    paths:\n      - '.github/workflows/"+name+"'",header)
        self.assertIn("  contents: read\n  actions: read",header)
        for marker in ("pull_request","workflow_dispatch","secrets.","contents: write","actions: write","GITHUB_ENV","run_life","launch_once","consume_once","reservation"):
            # Comment text may state reservations are not used; code never invokes them.
            uncommented="\n".join(line for line in text.splitlines() if not line.lstrip().startswith("#"))
            self.assertNotIn(marker,uncommented)
        self.assertIn("github.event_name == 'push' && github.ref == 'refs/heads/main' && github.run_attempt == 1",text)
        self.assertIn("npm ci --ignore-scripts --no-audit --fund=false",text)
        self.assertIn("uses: ./tools/i3_return_v2_sdk",text)
        self.assertIn("CUSTODY_READ_TOKEN: ${{ github.token }}",text)
        self.assertEqual(text.count("CUSTODY_READ_TOKEN:"),1)
        self.assertIn("persist-credentials: false",text)
        action=(ROOT/"tools/i3_return_v2_sdk/action.yml").read_text()
        self.assertIn("  using: node24\n  main: smoke_action.mjs",action)
        self.assertIn("native:\"NOT_RUN\"",(ROOT/"tools/i3_return_v2_sdk/smoke_action.mjs").read_text())
    def test_readonly_diagnostic_scope(self):
        text=(ROOT/".github/workflows/i3-return-v2-custody-smoke-20261230.yml").read_text()
        header=text.split("\njobs:\n")[0]
        self.assertIn("  push:\n    branches: [main]\n    paths:\n      - '.github/workflows/i3-return-v2-custody-smoke-20261230.yml'",header)
        self.assertIn("  contents: read\n  actions: read",header)
        active="\n".join(line for line in text.splitlines() if not line.lstrip().startswith("#"))
        self.assertIn("github.event_name == 'push' && github.ref == 'refs/heads/main' && github.run_attempt == 1",active)
        self.assertIn("tools.i3_return_v2_custody_smoke_existing",active)
        self.assertIn("CUSTODY_READ_TOKEN: ${{ github.token }}",active)
        self.assertNotIn("uses: ./tools/i3_return_v2_sdk",active)
        for marker in ("pull_request","workflow_dispatch","secrets.","contents: write","actions: write","GITHUB_ENV","run_life","launch_once","consume_once","reservation","npm ci"):
            self.assertNotIn(marker,active)
    def test_disjoint_names(self):
        if shutil.which("node") is None:self.skipTest("Node runtime unavailable")
        subprocess.run(["node",str(Path(__file__).with_name("return_v2_sdk_smoke.test.mjs"))],check=True,timeout=30)
    def test_readback_and_refusals(self):
        run="123";head="a"*40
        def fixture(d,mode):
            root=Path(d)/("i3-custody-smoke-"+run);root.mkdir()
            env={"GITHUB_RUN_ID":run,"GITHUB_SHA":head,"GITHUB_EVENT_NAME":"push","GITHUB_REF":"refs/heads/main",
                 "GITHUB_RUN_ATTEMPT":"1","GITHUB_ACTIONS":"true","GITHUB_REPOSITORY":"josselin-orta-lab/individual-zero","RUNNER_TEMP":d}
            expected=(json.dumps({"schema":"i3-custody-smoke/v1","run_id":run,"head":head,"authority":"NONE","native":"NOT_RUN"},separators=(",",":"))+"\n").encode()
            raw=io.BytesIO()
            with tarfile.open(fileobj=raw,mode="w:gz") as f:
                x=tarfile.TarInfo("SMOKE.json");x.size=len(expected);f.addfile(x,io.BytesIO(expected))
                if mode=="extra_tar":
                    x=tarfile.TarInfo("OTHER.json");x.size=0;f.addfile(x,io.BytesIO())
            data={}
            for i,(kind,filename,body) in enumerate([("anchor","anchor.json",expected),("archive","fallback.tar.gz",raw.getvalue())],42):
                folder=root/kind;folder.mkdir();(folder/filename).write_bytes(body)
                z=io.BytesIO()
                with zipfile.ZipFile(z,"w") as f:
                    f.writestr(filename,body)
                    if mode=="extra_zip":f.writestr("other",b"fixture")
                z=z.getvalue();digest=hashlib.sha256(z).hexdigest()
                data[i]=(z,{"id":i,"name":f"i3-custody-smoke-{run}-attempt1-{kind}","expired":False,"size_in_bytes":len(z),
                     "digest":"sha256:"+digest,"created_at":"2026-12-30T14:00:00Z",
                     "expires_at":"2027-03-30T14:00:00Z" if mode!="expiry" else "2026-12-29T14:00:00Z",
                     "workflow_run":{"id":int(run) if mode!="foreign" else 999,"head_sha":head,"head_branch":"main",
                                     "repository_id":S.REPO_ID,"head_repository_id":S.REPO_ID}})
                (folder/"sdk-receipt.json").write_text(json.dumps({"id":i,"size":len(z),"digest":digest}))
            class Reader:
                def get(self,path):return data[int(path.split("/")[-1])][1]
            def download(aid,p,size,h):p.write_bytes(data[aid][0]+(b"x" if mode=="corrupt" else b""))
            if mode=="attempt":env["GITHUB_RUN_ATTEMPT"]="2"
            return root,env,Reader(),download
        with TemporaryDirectory() as d:
            root,env,reader,download=fixture(d,"normal")
            r=S.check(env,reader,download)
            self.assertEqual(r["status"],"ACTIONS_SMOKE_READBACK_ONLY")
            self.assertEqual(r["native"],"NOT_RUN")
            self.assertEqual(r["publication_authority"],"NONE")
            self.assertEqual(len(r["artifacts"]),2)
            self.assertTrue((root/"SMOKE_RECEIPT.json").is_file())
            with self.assertRaises((PermissionError,FileExistsError)):
                S.check(env,reader,download)
        for mode in ("foreign","expiry","extra_tar","extra_zip","corrupt","attempt"):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                root,env,reader,download=fixture(d,mode)
                with self.assertRaises(PermissionError):S.check(env,reader,download)
                self.assertFalse((root/"SMOKE_RECEIPT.json").exists())
