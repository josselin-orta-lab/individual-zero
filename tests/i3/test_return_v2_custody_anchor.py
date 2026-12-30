"""Isolated Return V2 custody controls; no native or network writes."""
import unittest
from pathlib import Path
import tempfile,io,zipfile,copy
from hashlib import sha256
from tools.i3_return_v2_custody_anchor import *

class CustodyTests(unittest.TestCase):
    def test_isolated_controls(self):
        run=9001;head="a"*40
        anchor={"unit":"primary/corridor/b3/p0","run_id":run,"receipt_sha256":"b"*64,"native_head":"c"*64}
        class Fake:
            def __init__(self,mode="ok"):self.mode=mode;self.uploads=0;self.gets=0
            def uploader(self,name,path):
                self.uploads+=1;self.name=name;body=path.read_bytes()
                if self.mode=="mutation":path.write_bytes(b"evil")
                if self.mode=="upload_error":raise OSError("no ACK")
                z=io.BytesIO()
                with zipfile.ZipFile(z,"w") as archive:
                    archive.writestr("wrong.json" if self.mode=="wrong_name" else "anchor.json",b"x"*len(body) if self.mode=="wrong_body" else body)
                    if self.mode=="extra":archive.writestr("extra",b"x")
                    if self.mode=="duplicate":archive.writestr("anchor.json",body)
                self.raw=z.getvalue(); self.digest=sha256(self.raw).hexdigest()
                return {"id":123,"size":len(self.raw),"digest":self.digest}
            def get(self,path,binary=False):
                self.gets+=1
                if binary:
                    return self.raw+b"!" if self.mode=="corrupt" else self.raw
                meta={"id":123,"name":self.name,"expired":False,"size_in_bytes":len(self.raw),"digest":"sha256:"+self.digest,
                      "workflow_run":{"id":run,"repository_id":REPO_ID,"head_repository_id":REPO_ID,"head_sha":head,"head_branch":"main"}}
                if self.mode=="foreign_run":meta["workflow_run"]["id"]=1
                if self.mode=="foreign_repo":meta["workflow_run"]["repository_id"]=1
                if self.mode=="foreign_head":meta["workflow_run"]["head_sha"]="9"*40
                if self.mode=="expired":meta["expired"]=True
                if self.mode=="bad_digest":meta["digest"]="sha256:"+"9"*64
                return meta
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"original.json";p.write_bytes(canonical(anchor))
            f=Fake(); publisher=AnchorPublisher(f,f.uploader,run_id=run,attempt=1,head=head)
            ack=publisher(p,anchor)
            assert ack["artifact_id"]==123 and ack["downloaded_anchor_sha256"]==sha256(p.read_bytes()).hexdigest() and f.uploads==1 and f.gets==2
            print("POS exact uploaded ID, ZIP SHA and bytes")
            failures=["mutation","upload_error","wrong_name","wrong_body","extra","duplicate","corrupt","foreign_run","foreign_repo","foreign_head","expired","bad_digest"]
            for mode in failures:
                f=Fake(mode);publisher=AnchorPublisher(f,f.uploader,run_id=run,attempt=1,head=head)
                try:publisher(p,anchor)
                except (PermissionError,OSError) :pass
                else:raise AssertionError(mode)
                assert publisher.stopped and f.uploads==1
                try:publisher(p,anchor)
                except PermissionError:pass
                else:raise AssertionError("retry "+mode)
                assert f.uploads==1
                print("DENIED and no re-upload",mode)
            f=Fake();publisher=AnchorPublisher(f,f.uploader,run_id=run,attempt=1,head=head);publisher(p,anchor)
            try:publisher(p,anchor)
            except PermissionError:pass
            else:raise AssertionError("repeated")
            assert f.uploads==1
            print("DENIED repeat before upload")
            try:AnchorPublisher(f,f.uploader,run_id=run,attempt=2,head=head)
            except PermissionError:pass
            else:raise AssertionError("attempt 2")
            print("DENIED attempt 2")
        print("PASS 1 positive 14 negative; all API writes simulated, no native")
