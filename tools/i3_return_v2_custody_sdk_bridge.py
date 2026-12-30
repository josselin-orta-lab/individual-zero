"""Candidate bounded bridge to source-pinned Actions SDK helper."""
import json, os, re, subprocess, stat, hashlib
from pathlib import Path
from urllib.parse import urlparse
from tempfile import TemporaryDirectory
from tools.i3_return_v2_custody_anchor import require, HEX, SHA1

RUNTIME_ENV=("ACTIONS_RUNTIME_TOKEN","ACTIONS_RESULTS_URL","GITHUB_RETENTION_DAYS",
             "GITHUB_SERVER_URL","GITHUB_WORKSPACE","GITHUB_ACTIONS","GITHUB_REPOSITORY",
             "GITHUB_REF","GITHUB_RUN_ATTEMPT","GITHUB_RUN_ID","GITHUB_SHA","RUNNER_TEMP")

def _read_receipt(p,zip_limit):
    require(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=512,"SDK ACK absent or oversized")
    def pairs(xs):
        d={}
        for k,v in xs:
            if k in d:raise PermissionError("duplicate SDK ACK field")
            d[k]=v
        return d
    try:
        r=json.loads(p.read_bytes(),object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(PermissionError("nonfinite SDK ACK")))
    except (ValueError,TypeError) as exc:raise PermissionError("invalid SDK ACK") from exc
    require(type(r) is dict and set(r)=={"id","size","digest"} and type(r["id"]) is int and 0<r["id"]<2**53
        and type(r["size"]) is int and 0<r["size"]<=zip_limit and type(r["digest"]) is str and HEX.fullmatch(r["digest"]),"invalid SDK ACK shape")
    return r

def _file_id(path,limit):
    s=path.lstat()
    require(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and 0<s.st_size<=limit,"invalid staging source")
    return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)

def _stream(source,limit,output=None):
    before=_file_id(source,limit);digest=hashlib.sha256();n=0
    with os.fdopen(os.open(source,os.O_RDONLY|os.O_NOFOLLOW),"rb") as f:
        s=os.fstat(f.fileno())
        require((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==before,"source replaced")
        for b in iter(lambda:f.read(1024*1024),b""):
            n+=len(b);require(n<=limit,"source exceeds bound");digest.update(b)
            if output is not None:output.write(b)
    require(n==before[2] and _file_id(source,limit)==before,"source changed")
    return before,digest.hexdigest()

class SDKBridge:
    def __init__(self,node,helper,helper_sha,lock_sha,env,*,run_id,head,timeout=90,phase="anchor"):
        self.node=Path(node).resolve()
        self.helper=Path(helper)
        require(self.node.is_file() and self.node.is_absolute() and os.access(self.node,os.X_OK),"node executable absent")
        require(self.helper.is_absolute() and self.helper.is_file() and not self.helper.is_symlink(),"helper path")
        require(type(helper_sha) is str and HEX.fullmatch(helper_sha) and type(lock_sha) is str and HEX.fullmatch(lock_sha),"pin syntax")
        self.helper_sha=helper_sha;self.lock_sha=lock_sha
        self.lock=self.helper.parent/"package-lock.json"
        self._pins()
        require(type(run_id) is int and run_id>0 and type(head) is str and SHA1.fullmatch(head),"binding")
        require(type(timeout) is int and 1<=timeout<=180,"timeout bound")
        self.timeout=timeout;self.run_id=run_id;self.head=head
        require(phase in ("anchor","fallback"),"invalid SDK phase")
        self.phase=phase
        self.filename="anchor.json" if phase=="anchor" else "fallback.tar.gz"
        self.limit=16384 if phase=="anchor" else 1024**3+8*1024**2
        self.zip_limit=131072 if phase=="anchor" else 1024**3+64*1024**2
        checks={"GITHUB_ACTIONS":"true","GITHUB_REPOSITORY":"josselin-orta-lab/individual-zero","GITHUB_REF":"refs/heads/main",
                "GITHUB_RUN_ATTEMPT":"1","GITHUB_RUN_ID":str(run_id),"GITHUB_SHA":head}
        require(all(env.get(k)==v for k,v in checks.items()),"runtime context differs")
        require(type(env.get("ACTIONS_RUNTIME_TOKEN")) is str and bool(env["ACTIONS_RUNTIME_TOKEN"]),"runtime token not supplied by Actions")
        u=urlparse(env.get("ACTIONS_RESULTS_URL",""))
        require(u.scheme=="https" and u.hostname=="results-receiver.actions.githubusercontent.com" and u.port in (None,443) and not u.username and not u.password and not u.fragment and not u.query,"runtime endpoint invalid")
        self.runner_temp=Path(env.get("RUNNER_TEMP","")).resolve(strict=True)
        require(self.runner_temp.is_dir() and str(self.runner_temp)==env.get("RUNNER_TEMP"),"runner temp not exact")
        self.env={k:env[k] for k in RUNTIME_ENV if k in env}
        self.env.update(ACTIONS_ARTIFACT_UPLOAD_CONCURRENCY="1",ACTIONS_ARTIFACT_UPLOAD_TIMEOUT_MS="30000")
        self.attempted=set();self.stopped=False
    def _pins(self):
        require(self.helper.is_file() and not self.helper.is_symlink() and self.lock.is_file() and not self.lock.is_symlink(),"pinned helper or lock missing")
        require(hashlib.sha256(self.helper.read_bytes()).hexdigest()==self.helper_sha and hashlib.sha256(self.lock.read_bytes()).hexdigest()==self.lock_sha,"SDK helper/lock changed")
    def __call__(self,name,source):
        require(not self.stopped,"SDK bridge stopped")
        try:
            self._pins();source=Path(source)
            require(source.is_absolute() and source.name==self.filename,"invalid staging source")
            prefix=f"i3-return-v2-{self.run_id}-attempt1-"
            expected=(re.fullmatch(re.escape(prefix)+r"anchor-(primary|technical-repeat)-(corridor|rectangle)-b[35]-p[01]",name)
                      if self.phase=="anchor" else name==prefix+"fallback-raw")
            require(expected and name not in self.attempted,"repeated/foreign SDK upload")
            self.attempted.add(name)
            # Copy exact bytes to private runner temp, not arbitrary job paths.
            with TemporaryDirectory(prefix="i3-sdk-",dir=self.runner_temp) as d:
                stage=Path(d)/self.filename;ack=Path(d)/"sdk-receipt.json"
                with stage.open("xb") as f:
                    source_id,raw_digest=_stream(source,self.limit,f)
                    f.flush();os.fsync(f.fileno())
                stage_id,stage_digest=_stream(stage,self.limit)
                require(stage_digest==raw_digest,"staging copy differs")
                try:
                    subprocess.run([str(self.node),str(self.helper),name,str(stage),str(ack),str(self.run_id),self.head],
                        cwd=self.helper.parent,env=self.env,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                        check=True,timeout=self.timeout)
                except (subprocess.SubprocessError,OSError) as exc:
                    raise PermissionError("SDK upload unacknowledged, no re-invocation") from None
                r=_read_receipt(ack,self.zip_limit);self._pins()
                require(_stream(stage,self.limit)==(stage_id,raw_digest) and _stream(source,self.limit)==(source_id,raw_digest),"staging source changed")
                return r
        except BaseException:
            self.stopped=True
            raise
