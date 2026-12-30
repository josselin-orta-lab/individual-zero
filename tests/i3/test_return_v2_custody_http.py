"""Isolated Return V2 custody controls; no native or network writes."""
import unittest
from tools.i3_return_v2_custody_release import *
from tools.i3_return_v2_custody_http import *
from io import BytesIO
from email.message import Message

class CustodyTests(unittest.TestCase):
    def test_isolated_controls(self):
        target="a"*40
        payload={"tag_name":TAG,"target_commitish":target,"name":TAG,"draft":True,"prerelease":True,"make_latest":"false","generate_release_notes":False}
        class Response(BytesIO):
            def __init__(self,url,raw,status):super().__init__(raw);self.url=url;self.status=status
            def geturl(self):return self.url
        class Fake:
            def __init__(self,mode="ok"):self.mode=mode;self.calls=[];self.next=100
            def open(self,request,timeout):
                self.calls.append(request);url=request.full_url;method=request.get_method()
                if self.mode=="redirect_write" and method!="GET":
                    hdr=Message();hdr["Location"]="https://example.invalid";raise HTTPError(url,302,"redirect",hdr,BytesIO())
                if method=="POST" and url==API+"/releases":
                    return Response(url,canonical({**payload,"id":1,"upload_url":f"{UPLOAD}/releases/1/assets{{?name,label}}"}),201)
                if method=="POST":
                    self.next+=1;name=url.split("name=",1)[1]
                    return Response(url,canonical({"id":self.next,"name":name,"state":"uploaded","size":len(request.data),"digest":"sha256:"+h(request.data)}),201)
                if method=="PATCH":
                    assert read_json(request.data)=={"draft":False,"make_latest":"false"}
                    return Response(url,canonical({**payload,"id":1,"draft":False,"immutable":True}),200)
                if method=="GET" and url.startswith(API):
                    hdr=Message();hdr["Location"]="https://example.invalid/object" if self.mode=="foreign" else "https://release-assets.githubusercontent.com/object?fiction=fake"
                    raise HTTPError(url,302,"redirect",hdr,BytesIO())
                assert request.get_header("Authorization") is None
                return Response(url,b"bad" if self.mode=="corrupt" else b"fixture",200)
        def denied(fn,label):
            try:fn()
            except PermissionError:print("DENIED",label)
            else:raise AssertionError(label)
        f=Fake();w=NarrowRawWriter("fictional",target,f);w.create_draft(payload)
        for n in sorted(ASSETS):w.upload_asset(1,n,b"fixture")
        w.publish_draft_once(1);assert [x.get_method() for x in f.calls]==["POST"]*6+["PATCH"]
        print("POSITIVE narrow exact five writes and one publish")
        denied(lambda:w.publish_draft_once(1),"repeat publish")
        f=Fake();w=NarrowRawWriter("fictional",target,f);w.create_draft(payload)
        denied(lambda:w.publish_draft_once(1),"partial assets")
        f=Fake();w=NarrowRawWriter("fictional",target,f);w.create_draft(payload)
        denied(lambda:w.upload_asset(1,"SECRET.json",b"x"),"foreign asset")
        assert len(f.calls)==1
        f=Fake("redirect_write");w=NarrowRawWriter("fictional",target,f)
        denied(lambda:w.create_draft(payload),"write redirect")
        denied(lambda:w.create_draft(payload),"repeat after ambiguous write")
        assert len(f.calls)==1
        f=Fake();assert readback_asset("fictional",123,7,h(b"fixture"),f)["bytes"]==7
        assert len(f.calls)==2 and f.calls[0].get_header("Authorization")=="Bearer fictional" and f.calls[1].get_header("Authorization") is None
        assert f.calls[0].get_header("Accept")=="application/octet-stream"
        print("POSITIVE streamed readback and no token to storage")
        denied(lambda:readback_asset("fictional",123,7,h(b"fixture"),Fake("foreign")),"foreign download origin")
        denied(lambda:readback_asset("fictional",123,7,h(b"fixture"),Fake("corrupt")),"wrong bytes")
        denied(lambda:readback_asset("fictional",123,3,h(b"fixture"),Fake()),"read exceeds size")
        from tempfile import TemporaryDirectory
        from pathlib import Path
        with TemporaryDirectory() as d:
            base=Path(d);f=Fake();dest=base/"retrieved.zip"
            assert download_actions_zip("fictional",123,dest,7,h(b"fixture"),f)["bytes"]==7
            assert dest.read_bytes()==b"fixture" and f.calls[0].full_url.endswith("/actions/artifacts/123/zip")
            assert f.calls[0].get_header("Authorization")=="Bearer fictional" and f.calls[1].get_header("Authorization") is None
            assert f.calls[0].get_header("Accept")=="application/vnd.github+json" and f.calls[1].get_header("Accept") is None
            denied(lambda:download_actions_zip("fictional",123,dest,7,h(b"fixture"),Fake()),"duplicate ZIP path")
            for mode in ("foreign","corrupt"):
                folder=base/mode;folder.mkdir()
                denied(lambda:download_actions_zip("fictional",123,folder/"retrieved.zip",7,h(b"fixture"),Fake(mode)),mode+" ZIP")
            folder=base/"oversized";folder.mkdir()
            denied(lambda:download_actions_zip("fictional",123,folder/"retrieved.zip",3,h(b"fixture"),Fake()),"oversized ZIP")
        print("PASS 3 positive 12 negative, HTTP fake only")

class ArtifactDiagnosticTests(unittest.TestCase):
    def test_fixed_codes_no_signed_urls_or_tokens(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from io import BytesIO
        from email.message import Message
        from urllib.error import HTTPError,URLError
        class Response(BytesIO):
            def __init__(self,url,raw,status):super().__init__(raw);self.url=url;self.status=status
            def geturl(self):return self.url
        class Fake:
            def __init__(self,mode):self.mode=mode;self.calls=[]
            def open(self,request,timeout):
                self.calls.append(request);url=request.full_url
                if len(self.calls)==1:
                    assert request.get_header("Accept")=="application/vnd.github+json"
                    if self.mode=="api403":raise HTTPError(url,403,"fictional secret",Message(),BytesIO())
                    if self.mode=="network":raise URLError("fictional private URL")
                    hdr=Message()
                    hdr["Location"]="https://example.invalid/path?secret=synthetic" if self.mode=="foreign" else "https://test.blob.core.windows.net/object?secret=synthetic"
                    raise HTTPError(url,302,"redirect",hdr,BytesIO())
                assert request.get_header("Authorization") is None
                if self.mode=="storage403":raise HTTPError(url,403,"fictional secret",Message(),BytesIO())
                return Response("https://example.invalid/?secret=synthetic" if self.mode=="wrongurl" else url,
                                b"x" if self.mode=="short" else b"incorrect" if self.mode=="oversize" else b"badbyte" if self.mode=="digest" else b"fixture",200)
        for mode,code in (("api403","API_HTTP_403"),("network","API_NETWORK"),("foreign","API_REDIRECT_REFUSED_UNRECOGNIZED_HOST"),("storage403","STORAGE_HTTP_403"),("wrongurl","STORAGE_URL_MISMATCH"),("short","STREAM_SIZE_MISMATCH"),("oversize","STREAM_OVERSIZED"),("digest","STREAM_DIGEST_MISMATCH")):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                f=Fake(mode)
                with self.assertRaises(ArtifactReadbackError) as ctx:download_actions_zip("PRIVATE_BEARER",123,Path(d)/"retrieved.zip",7,h(b"fixture"),f)
                self.assertEqual(ctx.exception.code,code)
                for secret in ("PRIVATE_BEARER","fictional","?secret","example.invalid","blob.core.windows.net"):
                    self.assertNotIn(secret,str(ctx.exception))
                self.assertEqual(len(f.calls),1 if mode in ("api403","network","foreign") else 2)
