"""Return V2 fallback artifact: separate stopped-copy, never a reserve or release."""
from hashlib import sha256
from pathlib import Path
import gzip, io, json, os, re, stat, tarfile, zipfile
from datetime import datetime
from tools import i3_return_v2_custody_packet as P
from tools.i3_return_v2_custody_anchor import REPO_ID
REASONS={"NO_CONFIRMED_RAW_PERMIT","RAW_PUBLICATION_STOPPED","RAW_PRESERVATION_STOPPED"}
MAX_ZIP=P.LIMIT_TOTAL+64*1024*1024
def need(ok,msg):
    if not ok:raise PermissionError(msg)
def prepare_fallback(root,dir,run_id,reason):
    root,dir=Path(root),Path(dir)
    need(type(run_id) is int and run_id>0 and reason in REASONS,"fallback context")
    need(root.is_absolute() and dir.is_absolute() and root not in dir.parents and dir.parent.resolve()==dir.parent and not dir.exists(),"fallback path")
    dir.mkdir(exist_ok=False)
    found,bad=P.collect(root)
    manifest={};dispositions=None
    path=dir/"fallback.tar.gz"
    with path.open("xb") as file:
        with gzip.GzipFile(fileobj=file,mode="wb",filename="",mtime=0) as gz:
            with tarfile.open(fileobj=gz,mode="w|",format=tarfile.PAX_FORMAT) as tar:
                for rel,s in sorted(found.items()):
                    raw=P.read_exact(root/rel,s);manifest[rel]={"bytes":len(raw),"sha256":P.H(raw)}
                    if rel=="DISPOSITIONS.json":dispositions=raw
                    P.tar_put(tar,rel,raw)
                rows,scope=P.dispositions(dispositions,found)
                # Unknown names/content are not exported. The count proves only an unresolved boundary.
                summary={"schema":"i3-return-v2-fallback/v1","run_id":run_id,"attempt":1,"reason":reason,
                         "source_absent":not root.exists(),"unclassified_count":len(bad),"files":manifest,
                         "all_assigned":rows,"dispositions":scope,"publication_authority":"NONE"}
                index=P.canonical(summary);P.tar_put(tar,"FALLBACK_INDEX.json",index)
        file.flush();os.fsync(file.fileno())
    need(P.collect(root)==(found,bad),"fallback source changed")
    for rel,s in found.items():need(P.H(P.read_exact(root/rel,s))==manifest[rel]["sha256"],"fallback source bytes changed")
    expected={**manifest,"FALLBACK_INDEX.json":{"bytes":len(index),"sha256":P.H(index)}}
    with tarfile.open(path,"r:gz") as t:
        seen=set()
        for member in t:
            name=member.name
            need(member.isfile() and name in expected and name not in seen and member.size==expected[name]["bytes"],"fallback member differs")
            seen.add(name);need(P.H(t.extractfile(member).read())==expected[name]["sha256"],"fallback bytes differ")
        need(seen==set(expected),"fallback member missing")
    need(0<path.stat().st_size<=P.LIMIT_TOTAL+8*1024*1024,"fallback archive exceeds SDK source bound")
    return path,{"sha256":P.sha_stream(path),"bytes":path.stat().st_size,"index_sha256":P.H(index)}
class FallbackPublisher:
    def __init__(self,*,run_id,head,folder,api,upload,download):
        need(type(run_id) is int and run_id>0 and type(head) is str and re.fullmatch(r"[a-f0-9]{40}",head),"fallback run")
        self.run_id,self.head,self.folder=run_id,head,Path(folder)
        need(callable(upload) and callable(download),"invalid fallback adapter")
        self.api,self.upload,self.download=api,upload,download
        self.called=False
    def __call__(self,root,primary_output,reason):
        need(not self.called,"fallback already attempted");self.called=True
        need(self.folder!=Path(primary_output) and Path(primary_output) not in self.folder.parents
             and self.folder not in Path(primary_output).parents,"fallback must be separate from primary")
        path,expected=prepare_fallback(root,self.folder,self.run_id,reason)
        name=f"i3-return-v2-{self.run_id}-attempt1-fallback-raw"
        result=self.upload(name,path)
        need(type(result) is dict and set(result)=={"id","size","digest"},"fallback SDK receipt shape")
        aid,size,digest=(result[k] for k in ("id","size","digest"))
        need(type(aid) is int and 0<aid<2**53 and type(size) is int and 0<size<=MAX_ZIP and type(digest) is str and re.fullmatch(r"[a-f0-9]{64}",digest),"fallback upload receipt invalid")
        meta=self.api.get(f"/actions/artifacts/{aid}");run=meta.get("workflow_run") or {}
        need(meta.get("id")==aid and meta.get("name")==name and meta.get("expired") is False
             and meta.get("size_in_bytes")==size and meta.get("digest")=="sha256:"+digest
             and run.get("id")==self.run_id and run.get("repository_id")==REPO_ID and run.get("head_repository_id")==REPO_ID
             and run.get("head_sha")==self.head and run.get("head_branch")=="main","fallback artifact metadata differs")
        expiry=datetime.fromisoformat(meta["expires_at"].replace("Z","+00:00"))
        created=datetime.fromisoformat(meta["created_at"].replace("Z","+00:00"))
        need(expiry.tzinfo is not None and created.tzinfo is not None and expiry>created,"fallback retention unknown")
        zpath=self.folder/"retrieved.zip"
        self.download(aid,zpath,size,digest)
        need(zpath.is_file() and not zpath.is_symlink() and zpath.stat().st_size==size and P.sha_stream(zpath)==digest,"fallback outer ZIP mismatch")
        with zipfile.ZipFile(zpath) as z:
            items=z.infolist()
            need(len(items)==1 and items[0].filename=="fallback.tar.gz" and not items[0].is_dir()
                and not stat.S_ISLNK(items[0].external_attr>>16) and items[0].file_size==expected["bytes"] and not(items[0].flag_bits&1),"fallback member mismatch")
            n=0;h=sha256()
            with z.open(items[0]) as f:
                for chunk in iter(lambda:f.read(1024*1024),b""):
                    n+=len(chunk);need(n<=expected["bytes"],"fallback size exceeded");h.update(chunk)
            need(n==expected["bytes"] and h.hexdigest()==expected["sha256"],"fallback bytes mismatch")
        need(P.sha_stream(path)==expected["sha256"],"local fallback changed")
        receipt={"status":"ACTIONS_FALLBACK_READBACK_ONLY","artifact_id":aid,"artifact_zip_sha256":digest,"expires_at":meta["expires_at"],
                 "archive":expected,"publication_authority":"NONE"}
        P.write_once(self.folder/"FALLBACK_RECEIPT.json",P.canonical(receipt))
        return receipt
