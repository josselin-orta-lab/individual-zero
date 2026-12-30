"""Read-only diagnostic of the two already uploaded no-native smoke artifacts."""
import hashlib,io,json,os,re,stat,tarfile,zipfile
from pathlib import Path
from tools.i3_return_v2_custody_anchor import REPO_ID
from tools.i3_return_v2_custody_http import download_actions_zip
from tools.i3_return_v2_launch import GitHubRead
from tools.i3_return_v2_custody_packet import write_once
RUN=52775266321
HEAD="fff665465eeba34993efc37c0cc3b706acb48d9d"
EXACT=(
    ("anchor",18251660495,280,"bb443147edf066a392dd8de21efa14f2f415bbfbfdf79e8d54b842112492b789","anchor.json",144,"4b005903bfe4d4ba53b965f6ea59e713b529a021ee2edbcc0e6f69ea0b876002"),
    ("archive",18250772410,2215,"9726d7bba2d1d4bd1fa25e5e046b1d65fd57a2fd32e41080fe75f7bcf0260ea7","fallback.tar.gz",2071,"ad70b410cc168d0030af6660ddceb10ace8fbc2dd5b9d969af0edb98f88228bf"),
)
EXPIRY="2027-03-30T14:57:32Z"
def need(ok,msg):
    if not ok:raise PermissionError(msg)
def check(env,reader,download):
    run=env["GITHUB_RUN_ID"];head=env["GITHUB_SHA"]
    need(re.fullmatch(r"[1-9][0-9]*",run) and int(run)!=RUN and re.fullmatch(r"[a-f0-9]{40}",head)
         and all(env.get(k)==v for k,v in {"GITHUB_EVENT_NAME":"push","GITHUB_REF":"refs/heads/main","GITHUB_RUN_ATTEMPT":"1",
              "GITHUB_ACTIONS":"true","GITHUB_REPOSITORY":"josselin-orta-lab/individual-zero"}.items()),"foreign diagnostic context")
    base=Path(env["RUNNER_TEMP"]);need(base.is_absolute() and base.resolve()==base and base.is_dir(),"runner temp differs")
    root=base/("i3-custody-existing-readback-"+run);root.mkdir(mode=0o700,exist_ok=False)
    expected=(json.dumps({"schema":"i3-custody-smoke/v1","run_id":str(RUN),"head":HEAD,"authority":"NONE","native":"NOT_RUN"},
                         separators=(",",":"))+"\n").encode()
    records=[]
    for kind,aid,size,sha,file,inner_size,inner_sha in EXACT:
        meta=reader.get(f"/actions/artifacts/{aid}");r=meta.get("workflow_run") or {}
        need(meta.get("id")==aid and meta.get("name")==f"i3-custody-smoke-{RUN}-attempt1-{kind}"
             and meta.get("expired") is False and meta.get("size_in_bytes")==size and meta.get("digest")=="sha256:"+sha
             and meta.get("expires_at")==EXPIRY and r.get("id")==RUN and r.get("head_sha")==HEAD and r.get("head_branch")=="main"
             and r.get("repository_id")==REPO_ID and r.get("head_repository_id")==REPO_ID,"existing smoke metadata differs")
        folder=root/kind;folder.mkdir(mode=0o700)
        zpath=folder/"retrieved.zip";download(aid,zpath,size,sha)
        need(zpath.is_file() and not zpath.is_symlink() and zpath.stat().st_size==size
             and hashlib.sha256(zpath.read_bytes()).hexdigest()==sha,"existing ZIP differs")
        with zipfile.ZipFile(zpath) as z:
            members=z.infolist()
            need(len(members)==1 and members[0].filename==file and not members[0].is_dir()
                 and not stat.S_ISLNK(members[0].external_attr>>16) and not(members[0].flag_bits&1)
                 and members[0].file_size==inner_size,"existing ZIP member differs")
            raw=z.read(members[0])
        need(hashlib.sha256(raw).hexdigest()==inner_sha,"inner original differs")
        if kind=="anchor":need(raw==expected,"anchor body differs")
        else:
            with tarfile.open(fileobj=io.BytesIO(raw),mode="r:gz") as t:
                members=t.getmembers()
                need(len(members)==1 and members[0].name=="SMOKE.json" and members[0].isfile()
                     and members[0].size==len(expected) and t.extractfile(members[0]).read()==expected,"existing tar differs")
        records.append({"kind":kind,"id":aid,"size":size,"zip_sha256":sha,"source_sha256":inner_sha,"expires_at":EXPIRY})
    receipt={"status":"ACTIONS_EXISTING_SYNTHETIC_READBACK_ONLY","original_run":RUN,"original_head":HEAD,"diagnostic_run":int(run),
             "diagnostic_head":head,"artifacts":records,"publication_authority":"NONE","native":"NOT_RUN"}
    write_once(root/"READBACK_RECEIPT.json",(json.dumps(receipt,sort_keys=True,separators=(",",":"))+"\n").encode())
    return receipt
if __name__=="__main__":
    token=os.environ["CUSTODY_READ_TOKEN"]
    need(token and token!=os.environ.get("ACTIONS_RUNTIME_TOKEN"),"read credential missing or conflated")
    receipt=check(os.environ,GitHubRead(token,None),lambda aid,p,size,h:download_actions_zip(token,aid,p,size,h))
    print(json.dumps(receipt,sort_keys=True))
