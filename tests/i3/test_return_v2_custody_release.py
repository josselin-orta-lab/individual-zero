"""Isolated Return V2 custody controls; no native or network writes."""
import unittest
from tools.i3_return_v2_custody_release import *
from copy import deepcopy

class CustodyTests(unittest.TestCase):
    def test_isolated_controls(self):
        target="a"*40
        expected={"manifest_sha256":"b"*64,"allocation_sha256":"c"*64,"batch_sha256":"d"*64,"source_commit":"e"*40}
        binding={**{k:expected[k] for k in ("manifest_sha256","source_commit")},"run_id":42,"run_attempt":1,"launcher_commit":"f"*40}
        claim={**expected,"runtime_binding_sha256":h(canonical(binding)),"run_id":42,"run_attempt":1,"launcher_commit":binding["launcher_commit"]}
        marker=canonical(claim)
        receipt={"claim":claim,"marker_sha256":h(marker),"marker_blob":hashlib.sha1(b"blob "+str(len(marker)).encode()+b"\0"+marker).hexdigest(),"commit":target,"ref":REF}
        data={"ORIGINALS.tar.gz":b"fictional bytes","RUN_BINDING.json":canonical(binding),"REMOTE_RECEIPT.json":canonical(receipt),"ANCHORS.json":canonical([{"unit":u} for u in sorted(LABELS)])}
        data["RAW_SHA256.json"]=canonical({"status":"LOCAL_SNAPSHOT_READBACK_ONLY","originals_sha256":h(data["ORIGINALS.tar.gz"]),"originals_bytes":len(data["ORIGINALS.tar.gz"])})
        class Fake:
            def __init__(self,mode="ok"):self.mode=mode;self.writes=[];self.assets={};self.release=None;self.published=False
            def get(self,path,**kw):
                if path=="":return {"full_name":REPO}
                if path=="/immutable-releases":return {"enabled":self.mode!="policy"}
                if path=="/git/ref/heads/"+REF.removeprefix("refs/heads/"):return {"ref":REF,"object":{"type":"commit","sha":"9"*40 if self.mode=="foreign_ref" else target}}
                if path.startswith("/contents/"):return {"sha":receipt["marker_blob"],"encoding":"base64","content":base64.b64encode(marker).decode() if self.mode!="bad_marker" else base64.b64encode(b"wrong").decode()}
                if path=="/git/ref/tags/"+TAG:
                    if not self.published:
                        if self.mode=="tag_exists":return {"object":{"type":"commit","sha":target}}
                        raise NotFound()
                    return {"object":{"type":"commit","sha":"9"*40 if self.mode=="tag_late_wrong" else target}}
                if path=="/releases/7":return deepcopy(self.release)
                if path.startswith("/releases/assets/"):
                    iid=int(path.rsplit("/",1)[1]);raw=self.assets[iid][1]
                    return b"corrupt" if self.mode=="readback" else raw
                raise AssertionError(path)
            def verify_asset(self,iid,size,digest):
                raw=self.get(f"/releases/assets/{iid}",binary=True)
                return {"id":iid,"bytes":len(raw),"sha256":h(raw)}
            def list_all(self,path):
                if path=="/releases":return [{"tag_name":TAG,"draft":True}] if self.mode=="existing_draft" else []
                if path=="/releases/7/assets":return [deepcopy(x[0]) for x in self.assets.values()]
                raise AssertionError(path)
            def create_draft(self,p):
                self.writes.append("draft")
                if self.mode=="create_ambiguous":raise OSError("uncertain")
                self.release={**p,"id":7,"upload_url":f"https://uploads.github.com/repos/{REPO}/releases/7/assets{{?name,label}}"}
                if self.mode=="foreign_upload":self.release["upload_url"]="https://example.invalid"
                return deepcopy(self.release)
            def upload_asset(self,rid,name,raw):
                self.writes.append("upload")
                iid=len(self.assets)+100;meta={"name":name,"id":iid,"state":"uploaded","size":len(raw),"digest":"sha256:"+h(raw)}
                self.assets[iid]=(meta,raw)
                if self.mode=="upload_error":raise OSError("uncertain")
                return deepcopy(meta)
            def publish_draft_once(self,rid):
                self.writes.append("publish");self.published=True
                if self.mode=="publish_ambiguous":raise OSError("uncertain")
                self.release.update(draft=False,immutable=self.mode!="mutable")
                return deepcopy(self.release)
        def run(mode,assets=data):
            fake=Fake(mode);journal=[];fallback=[]
            pub=RawPublisher(fake,fake,journal.append,lambda a:fallback.append("retained"),expected)
            return fake,journal,fallback,pub
        f,j,fb,p=run("ok")
        r=p.run(data);assert r["status"]=="IMMUTABLE_RAW_READBACK" and f.writes==["draft"]+["upload"]*5+["publish"] and not fb
        print("POSITIVE verified draft all five byte readbacks, single publication, immutable tag/readback")
        for mode,expected_count in [("policy",0),("foreign_ref",0),("bad_marker",0),("tag_exists",0),("existing_draft",0),("create_ambiguous",1),("foreign_upload",1),("upload_error",2),("readback",6),("publish_ambiguous",7),("mutable",7),("tag_late_wrong",7)]:
            f,j,fb,p=run(mode)
            try:p.run(data)
            except (PermissionError,OSError):pass
            else:raise AssertionError(mode)
            assert len(f.writes)==expected_count and len(fb)==1
            try:p.run(data)
            except PermissionError:pass
            else:raise AssertionError("repeat")
            assert len(f.writes)==expected_count and len(fb)==1
            print("DENIED and no re-invocation",mode)
        for mode,change in [("missing receipt",lambda x:x.pop("REMOTE_RECEIPT.json")),("wrong raw bytes",lambda x:x.update({"ORIGINALS.tar.gz":b"bad"})),("missing anchor unit",lambda x:x.update({"ANCHORS.json":canonical([])}))]:
            a=dict(data);change(a);f,j,fb,p=run("ok")
            try:p.run(a)
            except (PermissionError,KeyError):pass
            else:raise AssertionError(mode)
            assert not f.writes and fb==["retained"]
            print("DENIED before draft",mode)
        print("PASS 1 positive 15 negative; API only mocked, no release/World")
