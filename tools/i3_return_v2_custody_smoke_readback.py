"""Re-read two no-native dummy Actions artifacts only, never reserve or publish."""
import hashlib,io,json,os,re,stat,tarfile,zipfile
from datetime import datetime
from pathlib import Path
from tools.i3_return_v2_custody_anchor import REPO_ID
from tools.i3_return_v2_custody_http import download_actions_zip
from tools.i3_return_v2_launch import GitHubRead
from tools.i3_return_v2_custody_packet import write_once
from tools.i3_return_v2_custody_sdk_bridge import _read_receipt

def need(ok,msg):
    if not ok:raise PermissionError(msg)

def check(env,reader,download):
    run=env["GITHUB_RUN_ID"];head=env["GITHUB_SHA"]
    need(re.fullmatch(r"[1-9][0-9]*",run) and re.fullmatch(r"[a-f0-9]{40}",head)
         and all(env.get(k)==v for k,v in {"GITHUB_EVENT_NAME":"push","GITHUB_REF":"refs/heads/main","GITHUB_RUN_ATTEMPT":"1",
              "GITHUB_ACTIONS":"true","GITHUB_REPOSITORY":"josselin-orta-lab/individual-zero"}.items()),"foreign smoke context")
    root=Path(env["RUNNER_TEMP"])/("i3-custody-smoke-"+run)
    need(root.is_dir() and root.resolve()==root,"invalid smoke folder")
    expected=(json.dumps({"schema":"i3-custody-smoke/v1","run_id":run,"head":head,"authority":"NONE","native":"NOT_RUN"},
                         separators=(",",":"))+"\n").encode()
    records=[]
    for kind,file in (("anchor","anchor.json"),("archive","fallback.tar.gz")):
        folder=root/kind;source=folder/file
        need(source.is_file() and not source.is_symlink() and 0<source.stat().st_size<=16384,"invalid source")
        raw=source.read_bytes()
        if kind=="anchor":need(raw==expected,"smoke anchor body differs")
        else:
            with tarfile.open(fileobj=io.BytesIO(raw),mode="r:gz") as t:
                members=t.getmembers()
                need(len(members)==1 and members[0].name=="SMOKE.json" and members[0].isfile()
                     and members[0].size==len(expected) and t.extractfile(members[0]).read()==expected,"smoke tar differs")
        ack=_read_receipt(folder/"sdk-receipt.json",131072);aid,size,sha=ack["id"],ack["size"],ack["digest"]
        need(aid not in {r["id"] for r in records},"duplicate artifact")
        meta=reader.get(f"/actions/artifacts/{aid}");r=meta.get("workflow_run") or {}
        need(meta.get("id")==aid and meta.get("name")==f"i3-custody-smoke-{run}-attempt1-{kind}"
             and meta.get("expired") is False and meta.get("size_in_bytes")==size and meta.get("digest")=="sha256:"+sha
             and r.get("id")==int(run) and r.get("head_sha")==head and r.get("head_branch")=="main"
             and r.get("repository_id")==REPO_ID and r.get("head_repository_id")==REPO_ID,"smoke metadata differs")
        created=datetime.fromisoformat(meta["created_at"].replace("Z","+00:00"))
        expiry=datetime.fromisoformat(meta["expires_at"].replace("Z","+00:00"))
        need(created.tzinfo is not None and expiry.tzinfo is not None and expiry>created,"smoke artifact expiry invalid")
        zpath=folder/"retrieved.zip";download(aid,zpath,size,sha)
        need(zpath.is_file() and not zpath.is_symlink() and zpath.stat().st_size==size
             and hashlib.sha256(zpath.read_bytes()).hexdigest()==sha,"smoke ZIP differs")
        with zipfile.ZipFile(zpath) as z:
            members=z.infolist()
            need(len(members)==1 and members[0].filename==file and not members[0].is_dir()
                 and not stat.S_ISLNK(members[0].external_attr>>16) and not(members[0].flag_bits&1)
                 and members[0].file_size==len(raw) and z.read(members[0])==raw,"smoke ZIP member differs")
        need(source.read_bytes()==raw,"smoke source changed")
        records.append({"kind":kind,"id":aid,"size":size,"zip_sha256":sha,
                        "source_sha256":hashlib.sha256(raw).hexdigest(),"expires_at":meta["expires_at"]})
    receipt={"status":"ACTIONS_SMOKE_READBACK_ONLY","run_id":int(run),"head":head,"artifacts":records,"publication_authority":"NONE","native":"NOT_RUN"}
    write_once(root/"SMOKE_RECEIPT.json",(json.dumps(receipt,sort_keys=True,separators=(",",":"))+"\n").encode())
    return receipt
if __name__=="__main__":
    token=os.environ["CUSTODY_READ_TOKEN"]
    need(token and token!=os.environ.get("ACTIONS_RUNTIME_TOKEN"),"read credential missing or conflated")
    receipt=check(os.environ,GitHubRead(token,None),lambda aid,p,size,h:download_actions_zip(token,aid,p,size,h))
    print(json.dumps(receipt,sort_keys=True))
