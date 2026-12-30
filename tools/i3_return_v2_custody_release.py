"""Candidate raw release boundary: abstract transport, no production authority."""
import base64, hashlib, json, re
from collections.abc import Mapping
REPO="josselin-orta-lab/individual-zero"
REF="refs/heads/i3-dev-return-v2-consumed-once"
TAG="i3-dev-return-v2-raw-once"
MARKER="docs/research/studies/i3-return-geometry-dev-v2/CONSUMED_BEFORE_EXPOSURE.json"
ASSETS={"ORIGINALS.tar.gz","RAW_SHA256.json","RUN_BINDING.json","REMOTE_RECEIPT.json","ANCHORS.json"}
SHA1=re.compile(r"[0-9a-f]{40}\Z");SHA256=re.compile(r"[0-9a-f]{64}\Z")
LABELS={f"{r}/{g}/b{b}/p{p}" for r in ("primary","technical-repeat") for g in ("corridor","rectangle") for b in (3,5) for p in (0,1)}
def h(x):return hashlib.sha256(x).hexdigest()
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()+b"\n"
def need(ok,msg):
    if not ok:raise PermissionError(msg)
def pos(x):return type(x) is int and x>0
def read_json(raw):
    def pairs(xs):
        d={}
        for k,v in xs:
            need(k not in d,"duplicate JSON key");d[k]=v
        return d
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(PermissionError("nonfinite JSON")))
def bound_packet(assets,m):
    need(type(assets) is dict and set(assets)==ASSETS and all(type(b) is bytes and b for b in assets.values()),"raw asset membership")
    raw=read_json(assets["RAW_SHA256.json"])
    need(raw.get("status")=="LOCAL_SNAPSHOT_READBACK_ONLY" and raw.get("originals_sha256")==h(assets["ORIGINALS.tar.gz"])
         and raw.get("originals_bytes")==len(assets["ORIGINALS.tar.gz"]),"raw snapshot not eligible")
    rows=read_json(assets["ANCHORS.json"])
    need(type(rows) is list and len(rows)==16 and {r["unit"] for r in rows}==LABELS,"anchor roster incomplete")
    b=read_json(assets["RUN_BINDING.json"]);r=read_json(assets["REMOTE_RECEIPT.json"]);claim=r["claim"]
    need(assets["RUN_BINDING.json"]==canonical(b) and assets["REMOTE_RECEIPT.json"]==canonical(r),"binding not canonical")
    need(type(r["commit"]) is str and SHA1.fullmatch(r["commit"]) and r["ref"]==REF,"claim ref or commit differs")
    marker=canonical(claim)
    need(r["marker_sha256"]==h(marker) and r["marker_blob"]==hashlib.sha1(b"blob "+str(len(marker)).encode()+b"\0"+marker).hexdigest(),"marker bytes differ")
    need(claim["manifest_sha256"]==m["manifest_sha256"] and claim["allocation_sha256"]==m["allocation_sha256"]
         and claim["batch_sha256"]==m["batch_sha256"] and claim["source_commit"]==m["source_commit"]
         and claim["runtime_binding_sha256"]==h(assets["RUN_BINDING.json"])
         and b["manifest_sha256"]==m["manifest_sha256"] and b["source_commit"]==m["source_commit"]
         and b["run_id"]==claim["run_id"] and pos(b["run_id"])
         and type(b["run_attempt"]) is int and b["run_attempt"]==1 and claim["run_attempt"]==1
         and b["launcher_commit"]==claim["launcher_commit"],"runtime or frozen identity differs")
    return r,marker
def verify_consumption(api,r,marker):
    x=api.get("/git/ref/heads/"+REF.removeprefix("refs/heads/"))
    need(x.get("ref")==REF and x.get("object",{}).get("type")=="commit" and x["object"].get("sha")==r["commit"],"consumption ref differs")
    x=api.get("/contents/"+MARKER+"?ref="+r["commit"])
    need(x.get("sha")==r["marker_blob"] and x.get("encoding")=="base64" and base64.b64decode(x["content"].replace("\n",""),validate=True)==marker,"remote marker differs")
def policy(api):
    need(api.get("/immutable-releases",admin=True).get("enabled") is True,"immutable policy unverified")
def eligible_release(x,rid,target,draft):
    need(x.get("id")==rid and x.get("tag_name")==TAG and x.get("target_commitish")==target and x.get("draft") is draft,"release identity differs")
    if not draft:need(x.get("immutable") is True,"published release not immutable")
def check_assets(api,rid,assets,ids):
    listed=api.list_all(f"/releases/{rid}/assets")
    need(len(listed)==len(assets) and {a["name"] for a in listed}==set(assets),"release asset membership differs")
    for x in listed:
        name=x["name"];iid=ids[name];raw=assets[name]
        need(x["id"]==iid and x.get("state")=="uploaded" and x.get("digest")=="sha256:"+h(raw) and x.get("size")==len(raw),"asset metadata differs")
        need(api.verify_asset(iid,len(raw),h(raw))=={"id":iid,"bytes":len(raw),"sha256":h(raw)},"downloaded asset bytes differ")
def absence(api,path):
    try:api.get(path)
    except NotFound:return
    raise PermissionError("already exists")
class NotFound(Exception):pass
class RawPublisher:
    def __init__(self,api,writer,journal,fallback,expected):
        self.api,self.writer,self.journal,self.fallback,self.expected=api,writer,journal,fallback,expected
        self.invoked=False
    def run(self,assets):
        need(not self.invoked,"release publication already attempted")
        self.invoked=True
        api=self.api;writer=self.writer
        try:
            r,marker=bound_packet(assets,self.expected);target=r["commit"]
            need(api.get("").get("full_name")==REPO,"repository differs")
            verify_consumption(api,r,marker);policy(api)
            # Listing with release-writer access must include existing drafts, not only published releases.
            need(all(x.get("tag_name")!=TAG for x in api.list_all("/releases")),"prior release/draft exists")
            absence(api,"/git/ref/tags/"+TAG)
            self.journal({"operation":"CREATE_DRAFT","tag":TAG,"target":target})
            release=writer.create_draft({"tag_name":TAG,"target_commitish":target,"name":TAG,"draft":True,"prerelease":True,"make_latest":"false","generate_release_notes":False})
            rid=release["id"];need(pos(rid),"invalid release ID")
            eligible_release(release,rid,target,True)
            need(release.get("upload_url")==f"https://uploads.github.com/repos/{REPO}/releases/{rid}/assets{{?name,label}}","unexpected upload endpoint")
            ids={}
            for name in sorted(assets):
                raw=assets[name];self.journal({"operation":"UPLOAD_ASSET","release_id":rid,"name":name,"sha256":h(raw)})
                x=writer.upload_asset(rid,name,raw)
                need(x.get("name")==name and pos(x.get("id")) and x["id"] not in ids.values() and x.get("state")=="uploaded" and x.get("size")==len(raw) and x.get("digest")=="sha256:"+h(raw),"asset upload acknowledgment differs")
                ids[name]=x["id"]
            check_assets(api,rid,assets,ids)
            eligible_release(api.get(f"/releases/{rid}"),rid,target,True)
            verify_consumption(api,r,marker);policy(api)
            self.journal({"operation":"PUBLISH_DRAFT_ONCE","release_id":rid,"target":target})
            x=writer.publish_draft_once(rid)
            eligible_release(x,rid,target,False)
            eligible_release(api.get(f"/releases/{rid}"),rid,target,False)
            ref=api.get("/git/ref/tags/"+TAG)["object"]
            if ref.get("type")=="tag":ref=api.get("/git/tags/"+ref["sha"])["object"]
            need(ref.get("type")=="commit" and ref.get("sha")==target,"published tag target differs")
            check_assets(api,rid,assets,ids)
            outcome={"status":"IMMUTABLE_RAW_READBACK","release_id":rid,"target":target,"assets":ids}
            self.journal(outcome);return outcome
        except BaseException:
            # One separate local/Actions fallback; do not unlock or retry a release.
            self.fallback(assets)
            raise
