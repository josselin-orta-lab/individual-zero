"""Candidate Return V2 per-unit anchor transport; no admission/dispatch."""
from hashlib import sha256
from pathlib import Path
import io, json, re, stat, tempfile, zipfile

HEX=re.compile(r"[a-f0-9]{64}\Z")
SHA1=re.compile(r"[a-f0-9]{40}\Z")
UNIT=re.compile(r"(primary|technical-repeat)/(corridor|rectangle)/b[35]/p[01]\Z")
REPO_ID=1409259608
MAX_ANCHOR=16384
MAX_ZIP=131072

def require(ok, message):
    if not ok:
        raise PermissionError(message)

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()+b"\n"

def exact_anchor(path, anchor):
    require(type(anchor) is dict and set(anchor)=={"unit","run_id","receipt_sha256","native_head"}, "anchor shape")
    require(type(anchor["unit"]) is str and UNIT.fullmatch(anchor["unit"]) is not None, "unit label")
    require(type(anchor["run_id"]) is int and anchor["run_id"]>0, "run ID")
    require(all(type(anchor[k]) is str and HEX.fullmatch(anchor[k]) for k in ("receipt_sha256","native_head")), "anchor digests")
    path=Path(path)
    require(path.is_file() and not path.is_symlink() and path.stat().st_size<=MAX_ANCHOR, "anchor file")
    raw=path.read_bytes()
    require(raw==canonical(anchor), "anchor bytes differ")
    return raw

def artifact_name(run_id, unit):
    return f"i3-return-v2-{run_id}-attempt1-anchor-{unit.replace('/','-')}"

def verify_uploaded(api, *, name, run_id, head, uploaded, expected, download=None):
    require(type(uploaded) is dict and set(uploaded)=={"id","size","digest"}, "upload acknowledgment shape")
    aid,size,digest=(uploaded[k] for k in ("id","size","digest"))
    require(type(aid) is int and 0<aid<2**53 and type(size) is int and 0<size<=MAX_ZIP and type(digest) is str and HEX.fullmatch(digest), "upload receipt invalid")
    meta=api.get(f"/actions/artifacts/{aid}")
    run=meta.get("workflow_run") or {}
    require(meta.get("id")==aid and meta.get("name")==name and meta.get("expired") is False
       and meta.get("size_in_bytes")==size and meta.get("digest")=="sha256:"+digest
       and run.get("id")==run_id and run.get("repository_id")==REPO_ID and run.get("head_repository_id")==REPO_ID
       and run.get("head_sha")==head and run.get("head_branch")=="main", "foreign or mismatched artifact metadata")
    if download is None:
        raw=api.get(f"/actions/artifacts/{aid}/zip",binary=True)
    else:
        with tempfile.TemporaryDirectory(prefix="i3-anchor-readback-") as directory:
            retrieved=Path(directory)/"retrieved.zip"
            download(aid,retrieved,size,digest)
            require(retrieved.is_file() and not retrieved.is_symlink() and retrieved.stat().st_size==size,"anchor ZIP absent or wrong size")
            raw=retrieved.read_bytes()
    require(type(raw) is bytes and len(raw)==size and sha256(raw).hexdigest()==digest, "artifact archive bytes differ")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        items=z.infolist()
        require(len(items)==1 and items[0].filename=="anchor.json" and not items[0].is_dir()
           and not stat.S_ISLNK(items[0].external_attr>>16) and items[0].file_size==len(expected)
           and items[0].file_size<=MAX_ANCHOR and not(items[0].flag_bits&1), "artifact member differs")
        body=z.read(items[0])
        require(body==expected, "downloaded anchor differs")
    return aid,sha256(body).hexdigest(),digest

class AnchorPublisher:
    def __init__(self, api, uploader, *, run_id, attempt, head, download=None):
        require(type(run_id) is int and run_id>0 and type(attempt) is int and attempt==1
           and type(head) is str and SHA1.fullmatch(head) and callable(uploader), "invalid execution binding")
        self.api,self.uploader,self.run_id,self.head=api,uploader,run_id,head
        self.attempted=set(); self.artifact_ids=set(); self.stopped=False
        require(download is None or callable(download),"invalid download adapter")
        self.download=download
    def __call__(self, path, anchor):
        require(not self.stopped,"publisher stopped")
        try:
            raw=exact_anchor(path,anchor)
            unit=anchor["unit"]
            require(anchor["run_id"]==self.run_id and unit not in self.attempted,"wrong run or repeated unit")
            self.attempted.add(unit)
            name=artifact_name(self.run_id,unit)
            # Detached staging of exact bytes; no upload of arbitrary paths or additional files.
            with tempfile.TemporaryDirectory(prefix="i3-anchor-") as directory:
                staged=Path(directory)/"anchor.json"
                with staged.open("xb") as f:f.write(raw)
                uploaded=self.uploader(name,staged)
                aid,digest,zip_digest=verify_uploaded(self.api,name=name,run_id=self.run_id,head=self.head,uploaded=uploaded,expected=raw,download=self.download)
                require(aid not in self.artifact_ids and staged.read_bytes()==raw and exact_anchor(path,anchor)==raw,"reused artifact or mutation")
                self.artifact_ids.add(aid)
            return {"artifact_id":aid,"run_id":self.run_id,"run_attempt":1,"unit":unit,
                    "downloaded_anchor_sha256":digest,"artifact_zip_sha256":zip_digest}
        except BaseException:
            self.stopped=True
            raise
