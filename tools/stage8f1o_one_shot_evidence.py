"""F1O one-shot byte custody. Standard library only, no native imports.
Shared DEV archive packing/verification exercises the exact same byte path.
"""
from __future__ import annotations

import argparse
import gzip
from hashlib import sha256
import io
import json
from pathlib import Path
import tarfile

from tools import stage8f1o_one_shot_reservation as R

ARCHIVE="F1O_ORIGINALS.tar.gz"
MANIFEST="F1O_CUSTODY_MANIFEST.json"
RESERVATION="F1O_RESERVATION.json"
START="F1O_RESERVATION.NATIVE_START_LOCK"


def digest(data):
    return sha256(data).hexdigest()


def check(ok,why):
    if not ok:
        raise ValueError("F1O custody: "+why)


def start_marker(receipt):
    c=receipt["claim"]
    return {"schema":"i3-f1o-first-native-start/v1","run_id":c["run_id"],
            "head_sha":c["head_sha"],"tree":c["tree"],"root_ids":c["root_ids"],
            "reservation_commit":receipt["reservation_commit"],"no_retry":True}


def expected_name(root,order):
    return root+"-"+order[0]+".json.gz"


def entry(path,root,order,raw,zipped):
    return {"path":path,"root":root,"order":list(order),"raw_sha256":digest(raw),
            "gzip_sha256":digest(zipped),"raw_bytes":len(raw),"gzip_bytes":len(zipped)}


class Writer:
    def __init__(self,directory,claim):
        self.base=Path(directory)
        self.claim=claim
        self.entries=[]
        self.failures=0

    def part(self,origin,order,obj):
        i=len(self.entries)
        check(i<96 and origin["id"]==R.ROOT_IDS[i//2]
              and origin["seed"]==R.SEEDS[i//2] and list(order)==R.ORDERS[i%2],
              "original allocation/order mismatch")
        raw=R.canonical(obj)
        zipped=gzip.compress(raw,compresslevel=6,mtime=0)
        name=expected_name(origin["id"],order)
        R.write_once(self.base/name,zipped)
        self.entries.append(entry(name,origin["id"],order,raw,zipped))
        self.failures+=obj["failure"] is not None
        R.write_once(self.base/f"checkpoint-{i+1:02d}.json",
                     R.canonical({"source_tree":self.claim["tree"],"entries":self.entries}))

    def finish(self,status):
        check(status in ("COMPLETE_NATIVE_UNAUDITED","INCOMPLETE_NATIVE_NO_RETRY")
              and (status=="COMPLETE_NATIVE_UNAUDITED")==(
                  len(self.entries)==96 and self.failures==0),"wrong producer status")
        index={"phase":"F1O_HELDOUT_RELEASE","cohort":"SCIENCE","source_tree":self.claim["tree"],
               "entries":self.entries,"failures":self.failures,"science_verdict":None,
               "frozen_grid":R.F.GRID_BLOB,"frozen_protocol":R.F.PROTOCOL_BLOB,
               "producer_status":status,"no_retry":True}
        R.write_once(self.base/"index.json",R.canonical(index))


def pack(source,dest,*,receipt=None):
    """Preserve every existing file, including partial originals after errors."""
    source=Path(source);dest=Path(dest)
    dest.mkdir(parents=True,exist_ok=False)
    files=sorted(source.iterdir()) if source.exists() else []
    check(all(p.is_file() and not p.is_symlink() and
              (p.name=="index.json" or p.name.endswith(".json.gz")
               or (p.name.startswith("checkpoint-") and p.name.endswith(".json")))
              for p in files),"unexpected native output member")
    records=[]
    buf=io.BytesIO()
    with gzip.GzipFile(fileobj=buf,mode="wb",filename="",mtime=0) as gz:
        with tarfile.open(fileobj=gz,mode="w|") as tar:
            for p in files:
                data=p.read_bytes()
                record={"name":p.name,"size":len(data),"sha256":digest(data)}
                # If an interrupted write is invalid gzip, preserve the actual
                # bytes anyway, with an explicit unverified raw digest.
                if p.name.endswith(".json.gz"):
                    try:
                        raw=gzip.decompress(data)
                        record.update(raw_sha256=digest(raw),raw_bytes=len(raw))
                    except (OSError,EOFError):
                        record.update(raw_sha256=None,raw_bytes=None)
                records.append(record)
                info=tarfile.TarInfo(p.name)
                info.size=len(data);info.mtime=0;info.mode=0o644
                tar.addfile(info,io.BytesIO(data))
    archive=buf.getvalue()
    R.write_once(dest/ARCHIVE,archive)
    m={"schema":"i3-f1o-byte-custody/v1","archive_sha256":digest(archive),
       "archive_bytes":len(archive),"members":records,
       "original_gzip_count":sum(p.name.endswith(".json.gz") for p in files),
       "reservation_sha256":digest(R.canonical(receipt)+b"\n") if receipt else None,
       "no_retry":True}
    R.write_once(dest/MANIFEST,R.canonical(m)+b"\n")
    return m


def unpack(bundle,dest,*,receipt=None):
    """Never extract untrusted tar paths; verify exact byte members first."""
    bundle=Path(bundle);dest=Path(dest)
    m=json.loads((bundle/MANIFEST).read_bytes())
    data=(bundle/ARCHIVE).read_bytes()
    check(m["schema"]=="i3-f1o-byte-custody/v1" and m["no_retry"] is True
          and m["reservation_sha256"]==(digest(R.canonical(receipt)+b"\n") if receipt else None)
          and digest(data)==m["archive_sha256"] and len(data)==m["archive_bytes"],
          "archive digest or reservation mismatch")
    records=m["members"]
    expected={x["name"]:x for x in records}
    check(len(expected)==len(records) and len(records)<=193
          and m["original_gzip_count"]==sum(n.endswith(".json.gz") for n in expected),
          "duplicate or impossible member count")
    dest.mkdir(parents=True,exist_ok=False)
    seen=set()
    with tarfile.open(fileobj=io.BytesIO(data),mode="r:gz") as tar:
        for member in tar:
            name=member.name
            check(member.isfile() and name==Path(name).name and name not in seen
                  and name in expected,"unsafe, duplicate or unlisted archive member")
            rec=expected[name]
            payload=tar.extractfile(member).read()
            check(member.size==rec["size"]==len(payload) and digest(payload)==rec["sha256"],
                  "archive member digest mismatch: "+name)
            if name.endswith(".json.gz"):
                try:
                    raw=gzip.decompress(payload)
                    raw_sha,raw_size=digest(raw),len(raw)
                except (OSError,EOFError):
                    raw_sha=raw_size=None
                check(raw_sha==rec["raw_sha256"] and raw_size==rec["raw_bytes"],
                      "decompressed bytes mismatch: "+name)
            R.write_once(dest/name,payload)
            seen.add(name)
    check(seen==set(expected),"missing archive members")
    return m


def verified_entries(directory,grid,claim):
    """Completeness, exact prereg order, checkpoints and all gzip/raw receipts.
    Called only by cold after RAW release verification.
    """
    base=Path(directory)
    index=json.loads((base/"index.json").read_bytes())
    entries=index["entries"]
    check(index["phase"]=="F1O_HELDOUT_RELEASE" and index["cohort"]=="SCIENCE"
          and index["source_tree"]==claim["tree"] and index["frozen_grid"]==R.F.GRID_BLOB
          and index["frozen_protocol"]==R.F.PROTOCOL_BLOB and index["science_verdict"] is None
          and index["no_retry"] is True and index["failures"]==0 and len(entries)==96
          and index["producer_status"]=="COMPLETE_NATIVE_UNAUDITED","incomplete native corpus")
    expected={"index.json"}
    for i,(origin,order) in enumerate((o,a) for o in grid["origins"] for a in R.ORDERS):
        name=expected_name(origin["id"],order)
        checkpoint=f"checkpoint-{i+1:02d}.json"
        expected.update((name,checkpoint))
        check(json.loads((base/checkpoint).read_bytes())==
              {"source_tree":claim["tree"],"entries":entries[:i+1]},"checkpoint chain mismatch")
        zipped=(base/name).read_bytes();raw=gzip.decompress(zipped)
        check(entries[i]==entry(name,origin["id"],order,raw,zipped),"original identity/bytes differ")
        obj=json.loads(raw)
        check(R.canonical(obj)==raw,"noncanonical original")
        yield origin,order,obj
    check({p.name for p in base.iterdir()}==expected,"missing or unexpected original/checkpoint")


def main():
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(dest="cmd",required=True)
    for name in ("pack-dev","pack-science"):
        a=sub.add_parser(name);a.add_argument("source");a.add_argument("bundle")
        if name=="pack-science": a.add_argument("reservation")
    a=sub.add_parser("verify-dev")
    a.add_argument("bundle");a.add_argument("original");a.add_argument("output")
    a=p.parse_args()
    if a.cmd=="pack-dev":
        pack(a.source,a.bundle)
    elif a.cmd=="pack-science":
        receipt=json.loads(Path(a.reservation).read_bytes())
        pack(a.source,a.bundle,receipt=receipt)
    else:
        m=unpack(a.bundle,a.output)
        source=Path(a.original);dest=Path(a.output)
        check(m["original_gzip_count"]==16 and
              {p.name for p in source.iterdir()}=={p.name for p in dest.iterdir()} and
              all(p.read_bytes()==(dest/p.name).read_bytes() for p in source.iterdir()),
              "DEV roundtrip not byte-identical")
        print("F1O_DEV_16_GZIP_RAW_CUSTODY_ROUNDTRIP_PASS")


if __name__=="__main__":
    main()
