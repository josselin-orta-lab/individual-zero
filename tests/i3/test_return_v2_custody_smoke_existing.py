"""Re-read preserved exact two tiny synthetic smoke ZIP fixtures; no network."""
import pathlib,unittest,hashlib
from tempfile import TemporaryDirectory
from tools import i3_return_v2_custody_smoke_existing as S
FIXTURE=pathlib.Path(__file__).with_name("fixtures")/"custody_smoke_existing"
class ExistingSmoke(unittest.TestCase):
    def case(self,temp,mode):
        env={"GITHUB_RUN_ID":"99","GITHUB_SHA":"a"*40,"GITHUB_EVENT_NAME":"push","GITHUB_REF":"refs/heads/main",
             "GITHUB_RUN_ATTEMPT":"1","GITHUB_ACTIONS":"true","GITHUB_REPOSITORY":"josselin-orta-lab/individual-zero","RUNNER_TEMP":temp}
        if mode=="attempt":env["GITHUB_RUN_ATTEMPT"]="2"
        if mode=="old_run":env["GITHUB_RUN_ID"]=str(S.RUN)
        calls=[]
        class Reader:
            def get(self,path):
                aid=int(path.split("/")[-1]);kind,_,size,sha,*unused=next(x for x in S.EXACT if x[1]==aid)
                return {"id":aid,"name":f"i3-custody-smoke-{S.RUN}-attempt1-{kind}","expired":False,"size_in_bytes":size,
                     "digest":"sha256:"+sha,"expires_at":S.EXPIRY if mode!="expiry" else "2027-01-01T00:00:00Z",
                     "workflow_run":{"id":S.RUN+1 if mode=="wrong_run" else S.RUN,"head_sha":S.HEAD,"head_branch":"main",
                                     "repository_id":S.REPO_ID,"head_repository_id":S.REPO_ID}}
        def download(aid,p,size,sha):
            calls.append(aid)
            raw=(FIXTURE/(str(aid)+".zip")).read_bytes()
            p.write_bytes(raw+b"x" if mode=="corrupt" else raw)
        return env,Reader(),download,calls
    def test_exact_recovered_real_smoke_bytes(self):
        with TemporaryDirectory() as d:
            env,reader,download,calls=self.case(d,"ok")
            result=S.check(env,reader,download)
            self.assertEqual(result["status"],"ACTIONS_EXISTING_SYNTHETIC_READBACK_ONLY")
            self.assertEqual(result["native"],"NOT_RUN")
            self.assertEqual(result["publication_authority"],"NONE")
            self.assertEqual(calls,[x[1] for x in S.EXACT])
            self.assertTrue((pathlib.Path(d)/"i3-custody-existing-readback-99/READBACK_RECEIPT.json").is_file())
            with self.assertRaises((PermissionError,FileExistsError)):S.check(env,reader,download)
            self.assertEqual(len(calls),2)
    def test_refusals(self):
        for mode in ("attempt","old_run","expiry","wrong_run","corrupt"):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                env,reader,download,calls=self.case(d,mode)
                with self.assertRaises(PermissionError):S.check(env,reader,download)
                self.assertFalse((pathlib.Path(d)/"i3-custody-existing-readback-99/READBACK_RECEIPT.json").exists())
                self.assertEqual(len(calls),1 if mode=="corrupt" else 0)

if __name__=="__main__":unittest.main()
