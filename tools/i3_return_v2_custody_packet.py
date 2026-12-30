"""Candidate raw stopped-store snapshot. No native/runtime import or recovery."""
import gzip, hashlib, io, json, os, re, stat, tarfile
from pathlib import Path
from itertools import product

LABELS=tuple(f"{r}/{g}/b{b}/p{p}" for r,g,b,p in product(("primary","technical-repeat"),("corridor","rectangle"),(3,5),(0,1)))
ROOT_FILES={"RUN_BINDING.json","PREFLIGHT.json","REMOTE_PENDING.json","STOP_NO_RETRY.json","REMOTE_RECEIPT.json","DISPOSITIONS.json","ALLOCATION_V2.json","OPERATIONAL_MANIFEST_V1.json","INPUT_SHA256.json"}
UNIT_FILES={"native.jsonl.gz","RECEIPT.json"}
DBS={"native":{"i3_birth_reservations.sqlite3","i3_engineering_steps.sqlite3"},"witness":{"i3_engineering_witness.sqlite3"}}
DB_SUFFIXES=("", "-wal","-shm","-journal")
LIMIT_FILE=64*1024*1024
LIMIT_TOTAL=1024*1024*1024
LIMIT_MEMBERS=512
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()+b"\n"
def H(x):return hashlib.sha256(x).hexdigest()
def require(ok,msg):
    if not ok:raise PermissionError(msg)
def allowed(rel):
    if rel in ROOT_FILES:return True
    if rel in {"batch/i3_dev_batch_reservations.sqlite3"+s for s in DB_SUFFIXES}:return True
    for unit in LABELS:
        if rel=="anchors/"+unit+".json":return True
        prefix="units/"+unit+"/"
        if rel.startswith(prefix):
            rest=rel[len(prefix):]
            return rest in UNIT_FILES or any(rest==d+"/"+db+s for d,dbs in DBS.items() for db in dbs for s in DB_SUFFIXES)
    return False
def key(s):return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode,s.st_nlink)
def stat_file(p):
    s=p.lstat()
    require(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and 0<=s.st_size<=LIMIT_FILE,"nonregular, linked or oversized original")
    return s
def collect(root):
    found={};bad=[]
    if not root.exists():return found,["ROOT_ABSENT"]
    require(root.is_dir() and not root.is_symlink() and root.resolve()==root,"source root invalid")
    def onerror(exc):raise PermissionError("source tree unavailable") from exc
    for base,dirs,files in os.walk(root,followlinks=False,onerror=onerror):
        for d in list(dirs):
            p=Path(base)/d
            if p.is_symlink():
                bad.append((p.relative_to(root).as_posix(),"SYMLINK_DIRECTORY"));dirs.remove(d)
        for f in files:
            p=Path(base)/f;rel=p.relative_to(root).as_posix()
            if not allowed(rel):bad.append((rel,"UNCLASSIFIED_PATH"));continue
            try:found[rel]=key(stat_file(p))
            except (OSError,PermissionError):bad.append((rel,"UNSAFE_OR_UNAVAILABLE"))
    require(len(found)<=LIMIT_MEMBERS and sum(s[2] for s in found.values())<=LIMIT_TOTAL,"snapshot bound")
    return found,sorted(bad)
def read_exact(p,expected):
    require(key(stat_file(p))==expected,"source changed before open")
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    with os.fdopen(fd,"rb") as f:
        require(key(os.fstat(f.fileno()))==expected,"source replaced")
        raw=f.read(LIMIT_FILE+1)
        require(len(raw)==expected[2] and key(os.fstat(f.fileno()))==expected,"source changed in read")
    require(key(stat_file(p))==expected,"source changed after read")
    return raw
def tar_put(tf,name,raw):
    entry=tarfile.TarInfo(name);entry.size=len(raw);entry.mtime=0;entry.uid=0;entry.gid=0;entry.mode=0o600
    tf.addfile(entry,io.BytesIO(raw))
def sha_stream(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    return h.hexdigest()
def write_once(path,raw):
    with path.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
def dispositions(data,seen):
    # Statements are retained, never promoted to actual execution evidence.
    unknown={u:{"unit":u,"reported_status":"UNKNOWN_NO_DISPOSITION","observed_files":[n for n in seen if n.startswith("units/"+u+"/")]} for u in LABELS}
    if data is None:return list(unknown.values()),"MISSING"
    try:
        records=json.loads(data)
        require(type(records) is list and len(records)==len(LABELS),"roster length")
        by={r["unit"]:r for r in records}
        require(len(by)==len(records) and set(by)==set(LABELS),"roster membership")
        require(all(type(r) is dict and type(r.get("status")) is str and r["status"] in {"NOT_STARTED","ATTEMPT_ENTERED","NATIVE_TERMINAL","NATIVE_INTERRUPTED"} for r in by.values()),"invalid disposition")
        for u,r in by.items():
            unknown[u]["reported_status"]=r["status"]
            if "custody" in r:unknown[u]["reported_custody"]=r["custody"]
        return list(unknown.values()),"REPORTED_NOT_VERIFIED"
    except (ValueError,TypeError,KeyError,OSError,PermissionError):
        return list(unknown.values()),"INVALID"
def _strict(raw):
    def pairs(xs):
        d={}
        for k,v in xs:
            if k in d:raise PermissionError("duplicate key")
            d[k]=v
        return d
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(PermissionError("nonfinite")))
def external_inputs(manifest,allocation,evidence=None):
    require(H(manifest)=="5d0ba3605ed6c3e801cbcf3dadfcac181793eaf465fa46ed2b5f93cc02b02085","manifest changed")
    m=_strict(manifest);require(H(allocation)==m["allocation"]["sha256"],"allocation changed")
    rows=_strict(allocation)["units"]
    require([[r["unit"],r["claim"]["birth_index"],r["claim"]["life_seed"]] for r in rows]==m["allocation"]["units"],"roster differs")
    expected=m["custody"]["input_bundle_sha256"];size=m["custody"]["input_bundle_bytes"]
    if evidence is not None:require(type(evidence) is bytes and len(evidence)==size and H(evidence)==expected,"input bundle differs")
    receipt={"manifest_sha256":H(manifest),"allocation_sha256":H(allocation),"expected_input_bundle_sha256":expected,"expected_input_bundle_bytes":size,
        "bundle_status":"EXACT_BYTES_ONLY_RECHECK_REQUIRED" if evidence is not None else "NOT_RECEIVED"}
    return {"OPERATIONAL_MANIFEST_V1.json":manifest,"ALLOCATION_V2.json":allocation,"INPUT_SHA256.json":canonical(receipt)}
def anchor_summary(captured,run_id):
    dispositions={}
    try:
        records=_strict(captured["DISPOSITIONS.json"])
        require(type(records) is list and len(records)==16,"disposition roster")
        d={r["unit"]:r for r in records}
        require(len(d)==16 and set(d)==set(LABELS),"dispositions duplicate/missing")
        dispositions=d
    except (ValueError,TypeError,KeyError,PermissionError):pass
    rows=[]
    for unit in LABELS:
        row={"unit":unit,"status":"ANCHOR_MISSING"}
        raw=captured.get("anchors/"+unit+".json")
        if raw is not None:
            row["anchor_sha256"]=H(raw)
            row["status"]="ANCHOR_PRESENT_NOT_VERIFIED"
            try:
                a=_strict(raw);receipt=captured[f"units/{unit}/RECEIPT.json"];r=_strict(receipt)
                require(type(a) is dict and set(a)=={"unit","run_id","receipt_sha256","native_head"} and raw==canonical(a)
                    and type(run_id) is int and run_id>0 and type(a["run_id"]) is int and a["unit"]==unit and a["run_id"]==run_id and a["receipt_sha256"]==H(receipt)
                    and a["native_head"]==r["native_head"] and type(a["native_head"]) is str and re.fullmatch(r"[a-f0-9]{64}",a["native_head"]),"anchor/receipt differs")
                row["status"]="LOCAL_ANCHOR_RECEIPT_MATCH_NO_ACK"
                disp=dispositions.get(unit,{})
                ack=disp.get("acknowledgment")
                if ack is not None:
                    require(disp.get("custody")=="ANCHOR_ACKNOWLEDGED" and disp.get("anchor")==a and type(ack) is dict and type(ack.get("artifact_id")) is int and ack["artifact_id"]>0
                        and ack.get("run_id")==run_id and ack.get("unit")==unit and ack.get("downloaded_anchor_sha256")==H(raw),"ACK binding differs")
                    row.update(status="ACK_REPORTED_NOT_REMOTE_VERIFIED",artifact_id=ack["artifact_id"])
            except (ValueError,TypeError,KeyError,PermissionError):row["status"]="ANCHOR_OR_ACK_INVALID"
        rows.append(row)
    ids=[r["artifact_id"] for r in rows if r["status"]=="ACK_REPORTED_NOT_REMOTE_VERIFIED"]
    repeated={aid for aid in ids if ids.count(aid)>1}
    for r in rows:
        if r.get("artifact_id") in repeated:r["status"]="ARTIFACT_ID_REUSED_INVALID"
    return rows


def snapshot(root,out,*,writer_stopped,external=None,run_id=None):
    root=Path(root);out=Path(out)
    require(writer_stopped is True,"writer stop not declared")
    require(root.is_absolute() and out.is_absolute() and not root.is_symlink(),"absolute non-symlink root required")
    require(out.parent.resolve()==out.parent and out.parent.is_dir() and root!=out and root not in out.parents,"output must be separate")
    out.mkdir(exist_ok=False)
    found,bad=collect(root)
    manifest={};reported=None;captured={};external={} if external is None else external
    require(type(external) is dict and set(external)<={"OPERATIONAL_MANIFEST_V1.json","ALLOCATION_V2.json","INPUT_SHA256.json"} and all(type(x) is bytes for x in external.values()),"external input shape")
    partial=out/"ORIGINALS.tar.gz.part"
    with partial.open("xb") as rawfile:
        with gzip.GzipFile(fileobj=rawfile,mode="wb",filename="",mtime=0) as compressed:
            with tarfile.open(fileobj=compressed,mode="w|",format=tarfile.PAX_FORMAT) as tar:
                for rel,s in sorted(found.items()):
                    data=read_exact(root/rel,s);manifest[rel]={"bytes":len(data),"sha256":H(data)}
                    if rel=="DISPOSITIONS.json":reported=data;captured[rel]=data
                    if rel.startswith("anchors/") or rel.endswith("/RECEIPT.json"):captured[rel]=data
                    if rel in external:require(data==external[rel],"source detached input conflict")
                    tar_put(tar,rel,data)
                for name,body in sorted(external.items()):
                    if name not in manifest:
                        manifest[name]={"bytes":len(body),"sha256":H(body)}
                        tar_put(tar,name,body)
                anchors=anchor_summary(captured,run_id)
                anchors_raw=canonical(anchors);manifest["ANCHORS.json"]={"bytes":len(anchors_raw),"sha256":H(anchors_raw)}
                tar_put(tar,"ANCHORS.json",anchors_raw)
                rows,scope=dispositions(reported,found)
                summary={"schema":"i3-return-v2-local-snapshot-candidate/v1","writer_stop":"CALLER_ASSERTED_NOT_ATTESTED","data_files":manifest,"unclassified":bad,"all_assigned":rows,"dispositions":scope}
                raw_summary=canonical(summary);tar_put(tar,"SNAPSHOT_INVENTORY.json",raw_summary)
        rawfile.flush();os.fsync(rawfile.fileno())
    # Detect changed and newly added or removed files, including sidecars.
    require(collect(root)==(found,bad),"source membership or metadata changed")
    for rel,s in found.items():
        require(H(read_exact(root/rel,s))==manifest[rel]["sha256"],"source bytes changed after archive")
    # Read actual gzip/tar, no extraction or write to originals.
    expected={**manifest,"SNAPSHOT_INVENTORY.json":{"bytes":len(raw_summary),"sha256":H(raw_summary)}}
    with tarfile.open(partial,"r:gz") as tar:
        seen=set()
        for member in tar:
            require(member.isfile() and member.name in expected and member.name not in seen and member.size==expected[member.name]["bytes"],"unexpected tar member")
            seen.add(member.name);body=tar.extractfile(member).read()
            require(H(body)==expected[member.name]["sha256"],"archive readback differs")
        require(seen==set(expected),"archive member missing")
    # Final name create-only; preserve .part on failure. Never overwrite another archive.
    final=out/"ORIGINALS.tar.gz"
    os.link(partial,final);partial.unlink()
    receipt={"status":"LOCAL_SNAPSHOT_READBACK_ONLY" if not bad else "PARTIAL_UNCLASSIFIED_NO_PUBLICATION","originals_sha256":sha_stream(final),
             "originals_bytes":final.stat().st_size,"inventory_sha256":H(raw_summary),"file_count":len(found),"dispositions":scope,"publication_authority":"NONE"}
    write_once(out/"RAW_SHA256.json",canonical(receipt))
    write_once(out/"SNAPSHOT_INVENTORY.json",raw_summary)
    write_once(out/"ANCHORS.json",anchors_raw)
    return receipt
