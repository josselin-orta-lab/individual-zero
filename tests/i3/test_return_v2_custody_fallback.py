from tools.i3_return_v2_custody_packet import LABELS,canonical
from tools.i3_return_v2_custody_fallback import *
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import zipfile,io
run=234;head="a"*40
class Fake:
    def __init__(self,mode="ok"):self.mode=mode;self.uploads=0
    def upload(self,name,path):
        self.uploads+=1;self.name=name
        if self.mode=="failed":raise OSError("no ack")
        b=io.BytesIO()
        with zipfile.ZipFile(b,"w") as z:
            z.writestr("fallback.tar.gz",path.read_bytes())
            if self.mode=="extra":z.writestr("unexpected",b"fixture")
        self.raw=b.getvalue();self.digest=P.H(self.raw)
        return {"id":987,"size":len(self.raw),"digest":self.digest}
    def get(self,path):
        return {"id":987,"name":self.name,"expired":False,"size_in_bytes":len(self.raw),"digest":"sha256:"+self.digest,
            "created_at":"2026-12-30T14:10:00Z","expires_at":"2027-03-30T14:10:00Z" if self.mode!="bad_expiry" else "2026-12-29T14:10:00Z",
            "workflow_run":{"id":run+1 if self.mode=="foreign" else run,"repository_id":REPO_ID,"head_repository_id":REPO_ID,"head_branch":"main","head_sha":head}}
    def download(self,aid,path,size,digest):
        path.write_bytes(self.raw+b"x" if self.mode=="corrupt" else self.raw)
def deny(fn,label):
    try:fn()
    except (PermissionError,OSError):print("DENIED",label)
    else:raise AssertionError(label)
class FallbackTests(unittest.TestCase):
    def test_isolated_fallback(self):
        with TemporaryDirectory() as d:
            p=Path(d);root=p/"native";root.mkdir();(root/"REMOTE_PENDING.json").write_bytes(b"fixture pending")
            (root/"PRIVATE_NAME.txt").write_bytes(b"fixture secret")
            f=Fake();publisher=FallbackPublisher(run_id=run,head=head,folder=p/"fallback",api=f,upload=f.upload,download=f.download)
            receipt=publisher(root,p/"absent-primary","NO_CONFIRMED_RAW_PERMIT")
            assert receipt["status"]=="ACTIONS_FALLBACK_READBACK_ONLY" and receipt["publication_authority"]=="NONE"
            with tarfile.open(p/"fallback"/"fallback.tar.gz","r:gz") as tar:
                assert set(tar.getnames())=={"REMOTE_PENDING.json","FALLBACK_INDEX.json"}
                raw=tar.extractfile("FALLBACK_INDEX.json").read();assert b"PRIVATE_NAME" not in raw
                ix=json.loads(raw);assert ix["unclassified_count"]==1 and len(ix["all_assigned"])==16
            print("POS actual tar+ZIP fixture readback, unknown name excluded")
            deny(lambda:publisher(root,p/"absent-primary","NO_CONFIRMED_RAW_PERMIT"),"repeat fallback")
            for mode in ("failed","foreign","extra","bad_expiry","corrupt"):
                f=Fake(mode);publisher=FallbackPublisher(run_id=run,head=head,folder=p/mode,api=f,upload=f.upload,download=f.download)
                deny(lambda:publisher(root,p/"none","RAW_PRESERVATION_STOPPED"),mode)
                assert f.uploads==1 and not (p/mode/"FALLBACK_RECEIPT.json").exists()
                deny(lambda:publisher(root,p/"none","RAW_PRESERVATION_STOPPED"),"repeat "+mode)
            f=Fake();publisher=FallbackPublisher(run_id=run,head=head,folder=p/"missing",api=f,upload=f.upload,download=f.download)
            publisher(p/"never-created",p/"none","NO_CONFIRMED_RAW_PERMIT")
            with tarfile.open(p/"missing"/"fallback.tar.gz") as tar:
                ix=json.loads(tar.extractfile("FALLBACK_INDEX.json").read())
                assert ix["source_absent"] and len(ix["all_assigned"])==16
            print("POS absent work root explicitly logged, no invented zero execution")
            print("PASS 2 positive 11 negative, HTTP fake, no World")
