"""Candidate narrow HTTP transport for Return V2 raw release only."""
import hashlib, json, re
from urllib.request import build_opener, Request, HTTPRedirectHandler
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse, urlencode
from tools.i3_return_v2_custody_release import REPO,TAG,ASSETS,SHA1,SHA256,need,pos,h,canonical,read_json
API="https://api.github.com/repos/"+REPO
UPLOAD="https://uploads.github.com/repos/"+REPO
MAX_ASSET=1024**3
MAX_JSON=2_000_000
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
def headers(token,accept="application/vnd.github+json"):
    return {"Authorization":"Bearer "+token,"Accept":accept,"X-GitHub-Api-Version":"2026-03-10","User-Agent":"i3-return-v2-raw-custody"}
class NarrowRawWriter:
    """No generic public mutation method; caller still verifies actual permit."""
    def __init__(self,token,target,opener=None):
        need(type(token) is str and bool(token) and "\n" not in token and "\r" not in token,"writer credential absent")
        need(type(target) is str and SHA1.fullmatch(target),"invalid reservation target")
        self.token=token;self.target=target;self.opener=opener or build_opener(NoRedirect())
        self.started=False;self.stopped=False;self.rid=None;self.assets={};self.published=False
    def _mutate(self,method,url,body,content_type,expected_status):
        hh=headers(self.token);hh.update({"Content-Type":content_type,"Content-Length":str(len(body))})
        try:
            with self.opener.open(Request(url,data=body,headers=hh,method=method),timeout=120) as response:
                need(response.status==expected_status and response.geturl()==url,"wrong response status or origin")
                raw=response.read(MAX_JSON+1);need(len(raw)<=MAX_JSON,"release response oversized")
                return read_json(raw)
        except Exception:
            self.stopped=True
            raise PermissionError("release write not acknowledged; no retry") from None
    def create_draft(self,p):
        need(not self.started and not self.stopped,"draft already attempted")
        self.started=True
        expected={"tag_name":TAG,"target_commitish":self.target,"name":TAG,"draft":True,"prerelease":True,"make_latest":"false","generate_release_notes":False}
        try:
            need(p==expected,"draft payload differs")
            r=self._mutate("POST",API+"/releases",canonical(p),"application/json",201)
            rid=r.get("id")
            need(pos(rid) and r.get("tag_name")==TAG and r.get("target_commitish")==self.target and r.get("draft") is True
                and r.get("upload_url")==f"{UPLOAD}/releases/{rid}/assets{{?name,label}}","draft acknowledgment differs")
            self.rid=rid
            return r
        except BaseException:self.stopped=True;raise
    def upload_asset(self,rid,name,body):
        need(not self.stopped and not self.published,"writer stopped")
        try:
            need(pos(rid) and rid==self.rid and name in ASSETS and name not in self.assets and type(body) is bytes and 0<len(body)<=MAX_ASSET,"asset scope or budget")
            url=f"{UPLOAD}/releases/{rid}/assets?"+urlencode({"name":name})
            r=self._mutate("POST",url,body,"application/octet-stream",201)
            need(pos(r.get("id")) and r["id"] not in self.assets.values() and r.get("name")==name and r.get("state")=="uploaded" and r.get("size")==len(body) and r.get("digest")=="sha256:"+h(body),"asset acknowledgment differs")
            self.assets[name]=r["id"]
            return r
        except BaseException:self.stopped=True;raise
    def publish_draft_once(self,rid):
        need(not self.stopped and not self.published,"publish already attempted or stopped")
        try:
            need(pos(rid) and rid==self.rid and set(self.assets)==ASSETS,"complete asset set required")
            self.published=True
            r=self._mutate("PATCH",f"{API}/releases/{rid}",canonical({"draft":False,"make_latest":"false"}),"application/json",200)
            need(r.get("id")==rid and r.get("tag_name")==TAG and r.get("target_commitish")==self.target and r.get("draft") is False and r.get("immutable") is True,"publish acknowledgment differs")
            return r
        except BaseException:self.stopped=True;raise
def _storage_url(url):
    u=urlparse(url)
    return u.scheme=="https" and u.hostname is not None and not u.username and not u.password and not u.fragment and u.port in (None,443) and (u.hostname.endswith(".githubusercontent.com") or u.hostname.endswith(".blob.core.windows.net"))
def readback_asset(token,artifact_id,expected_size,expected_sha,opener=None):
    """Bounded streaming byte verification, no token sent to storage host."""
    need(type(token) is str and bool(token) and "\r" not in token and "\n" not in token,"readback credential absent")
    need(pos(artifact_id) and pos(expected_size) and expected_size<=MAX_ASSET and type(expected_sha) is str and SHA256.fullmatch(expected_sha),"readback bound")
    opener=opener or build_opener(NoRedirect())
    try:
        try:
            url=f"{API}/releases/assets/{artifact_id}"
            response=opener.open(Request(url,headers=headers(token,"application/octet-stream"),method="GET"),timeout=120)
        except HTTPError as exc:
            need(exc.code in (301,302,307),"asset GET failed")
            url=exc.headers.get("Location","");exc.close()
            need(_storage_url(url),"untrusted asset redirect")
            response=opener.open(Request(url,method="GET"),timeout=120)
        with response:
            need(response.status==200 and response.geturl()==url,"asset response differs")
            n=0;digest=hashlib.sha256()
            while True:
                b=response.read(min(1024*1024,expected_size+1-n))
                if not b:break
                n+=len(b);need(n<=expected_size,"asset exceeds expected size");digest.update(b)
            need(n==expected_size and digest.hexdigest()==expected_sha,"asset readback bytes differ")
        return {"bytes":n,"sha256":digest.hexdigest(),"id":artifact_id}
    except Exception:raise PermissionError("asset readback failed; no publication inference") from None


class ReleaseRead:
    """GET-only adapter for exact release/marker readbacks; draft read uses writer scope."""
    def __init__(self,reader,asset_token):
        from tools import i3_return_v2_launch as L
        self.reader=reader
        self.asset_token=asset_token
        self.L=L
    def get(self,path,**kwargs):
        from tools.i3_return_v2_custody_release import NotFound
        try:return self.reader.get(path,**kwargs)
        except self.L.RemoteError as exc:
            if exc.status==404 and path=="/git/ref/tags/"+TAG:raise NotFound() from None
            raise
    def list_all(self,path):
        need(path=="/releases" or re.fullmatch(r"/releases/[1-9][0-9]*/assets",path),"foreign listing")
        return self.L.all_pages(self.reader,path)
    def verify_asset(self,iid,size,digest):
        return readback_asset(self.asset_token,iid,size,digest)

class ArtifactReadbackError(PermissionError):
    """Fixed diagnostic codes only; never retain signed URL, bearer or response."""
    def __init__(self,code):
        super().__init__("artifact ZIP readback failed; no custody inference: "+code)
        self.code=code

def _redirect_class(url):
    """Return a bounded public host suffix, not a signed URL or userinfo."""
    try:
        p=urlparse(url);host=p.hostname or ""
        if p.username or p.password or p.fragment:return "UNSAFE_COMPONENT"
        if p.scheme!="https" or p.port not in (None,443):return "UNSAFE_SCHEME_PORT"
        if not re.fullmatch(r"[a-z0-9.-]{1,253}",host):return "HOST_INVALID"
        # Only disclose known service categories, not arbitrary supplied text.
        if host.endswith(".githubusercontent.com"):return "GITHUBusercontent"
        if host.endswith(".blob.core.windows.net"):return "AZURE_BLOB"
        if host.endswith(".github.com"):return "GITHUB_COM"
        if host.endswith(".amazonaws.com"):return "AWS"
        if host.endswith(".actions.githubusercontent.com"):return "ACTIONS_GITHUBusercontent"
        if host.endswith(".azureedge.net"):return "AZURE_EDGE"
        return "UNRECOGNIZED_HOST"
    except (ValueError,TypeError):return "URL_INVALID"

def download_actions_zip(token,artifact_id,destination,expected_size,expected_sha,opener=None):
    """Create-only bounded ZIP readback. Never send the bearer to storage.

    Failure codes expose the stage but not a credential, signed URL or body.
    No write, redirect following beyond the original storage hop, or retry.
    """
    import os
    from pathlib import Path
    from tools.i3_return_v2_custody_fallback import MAX_ZIP
    need(type(token) is str and bool(token) and "\r" not in token and "\n" not in token,"readback credential absent")
    need(pos(artifact_id) and pos(expected_size) and expected_size<=MAX_ZIP and type(expected_sha) is str and SHA256.fullmatch(expected_sha),"readback bound")
    p=Path(destination)
    need(p.is_absolute() and p.parent.resolve()==p.parent and p.name=="retrieved.zip" and not p.exists() and not p.is_symlink(),"ZIP destination invalid")
    opener=opener or build_opener(NoRedirect())
    stage="API"
    try:
        try:
            url=f"{API}/actions/artifacts/{artifact_id}/zip"
            # GitHub Actions artifact endpoint negotiates the API redirect
            # with application/vnd.github+json (unlike release asset GET).
            # Actual readback diagnostic 52780422974 returned API_HTTP_415
            # for application/octet-stream. The storage GET remains bearerless.
            # https://docs.github.com/en/rest/actions/artifacts#download-an-artifact
            response=opener.open(Request(url,headers=headers(token,"application/vnd.github+json"),method="GET"),timeout=120)
        except HTTPError as exc:
            try:
                if exc.code not in (301,302,307):
                    raise ArtifactReadbackError("API_HTTP_"+str(exc.code))
                url=exc.headers.get("Location","")
                if not _storage_url(url):
                    raise ArtifactReadbackError("API_REDIRECT_REFUSED_"+_redirect_class(url))
            finally:exc.close()
            stage="STORAGE"
            response=opener.open(Request(url,method="GET"),timeout=120)
        with response:
            if response.status!=200:raise ArtifactReadbackError(stage+"_STATUS_NOT_200")
            if response.geturl()!=url:raise ArtifactReadbackError(stage+"_URL_MISMATCH")
            stage="STREAM"
            with p.open("xb") as out:
                n=0;digest=hashlib.sha256()
                while True:
                    b=response.read(min(1024*1024,expected_size+1-n))
                    if not b:break
                    n+=len(b)
                    if n>expected_size:raise ArtifactReadbackError("STREAM_OVERSIZED")
                    digest.update(b);out.write(b)
                out.flush();os.fsync(out.fileno())
                if n!=expected_size:raise ArtifactReadbackError("STREAM_SIZE_MISMATCH")
                if digest.hexdigest()!=expected_sha:raise ArtifactReadbackError("STREAM_DIGEST_MISMATCH")
        return {"bytes":n,"sha256":digest.hexdigest(),"id":artifact_id}
    except ArtifactReadbackError:raise
    except HTTPError as exc:
        try:code=stage+"_HTTP_"+str(exc.code)
        finally:exc.close()
        raise ArtifactReadbackError(code) from None
    except (URLError,TimeoutError):raise ArtifactReadbackError(stage+"_NETWORK") from None
    except OSError:raise ArtifactReadbackError(stage+"_IO") from None
    except Exception:raise ArtifactReadbackError(stage+"_UNEXPECTED") from None
