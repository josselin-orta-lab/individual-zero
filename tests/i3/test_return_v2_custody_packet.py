"""Isolated Return V2 custody controls; no native or network writes."""
import unittest
import json,tempfile,sys
from pathlib import Path
from tools.i3_return_v2_custody_packet import *
from tools.i3_return_v2_custody_packet import _strict
from tools import i3_return_v2_operational_manifest as f
from test_return_v2_launch import frozen_allocation_fixture as allocation_bytes

class CustodyTests(unittest.TestCase):
    def test_isolated_controls(self):
        m=f.MANIFEST.read_bytes();allocation=allocation_bytes()
        inputs=external_inputs(m,allocation)
        assert _strict(inputs["INPUT_SHA256.json"])["bundle_status"]=="NOT_RECEIVED"
        run=999
        head="a"*64;unit=LABELS[0];other=LABELS[1]
        def fixture():
            receipt=canonical({"native_head":head,"fixture":True})
            a={"unit":unit,"run_id":run,"receipt_sha256":H(receipt),"native_head":head}
            raw=canonical(a)
            rows=[{"unit":u,"status":"NOT_STARTED"} for u in LABELS]
            rows[0].update(status="NATIVE_TERMINAL",anchor=a,custody="ANCHOR_ACKNOWLEDGED",acknowledgment={"artifact_id":3,"run_id":run,"unit":unit,"downloaded_anchor_sha256":H(raw)})
            return {f"units/{unit}/RECEIPT.json":receipt,"anchors/"+unit+".json":raw,"DISPOSITIONS.json":canonical(rows)}
        c=fixture();rows=anchor_summary(c,run);assert len(rows)==16 and rows[0]["status"]=="ACK_REPORTED_NOT_REMOTE_VERIFIED"
        print("POS frozen exact manifest/allocation plus 16 detailed labels with only one reported ACK")
        def denied(fn,label):
            try:fn()
            except PermissionError:print("DENIED",label)
            else:raise AssertionError(label)
        denied(lambda:external_inputs(m+b" ",allocation),"wrong manifest")
        denied(lambda:external_inputs(m,allocation+b" "),"wrong allocation")
        denied(lambda:external_inputs(m,allocation,b"not the bundle"),"wrong evidence bundle")
        for change in ["foreign_run","foreign_unit","wrong_hash","missing_receipt","malformed_ack","duplicate_roster"]:
            c=fixture()
            if change=="missing_receipt":del c[f"units/{unit}/RECEIPT.json"]
            else:
                d=json.loads(c["DISPOSITIONS.json"])
                if change=="foreign_run":d[0]["acknowledgment"]["run_id"]=1
                if change=="foreign_unit":d[0]["acknowledgment"]["unit"]=other
                if change=="wrong_hash":d[0]["acknowledgment"]["downloaded_anchor_sha256"]="b"*64
                if change=="malformed_ack":d[0]["acknowledgment"]["artifact_id"]=True
                if change=="duplicate_roster":d[1]["unit"]=unit
                c["DISPOSITIONS.json"]=canonical(d)
            row=anchor_summary(c,run)[0]
            assert row["status"]!="ACK_REPORTED_NOT_REMOTE_VERIFIED"
            print("NO ACK",change)
        c=fixture();assert anchor_summary(c,None)[0]["status"]!="ACK_REPORTED_NOT_REMOTE_VERIFIED"
        print("NO ACK absent run identity")
        d=json.loads(c["DISPOSITIONS.json"]);receipt=canonical({"native_head":head,"fixture":True})
        a={"unit":other,"run_id":run,"receipt_sha256":H(receipt),"native_head":head};raw=canonical(a)
        c[f"units/{other}/RECEIPT.json"]=receipt;c["anchors/"+other+".json"]=raw
        d[1].update(status="NATIVE_TERMINAL",anchor=a,custody="ANCHOR_ACKNOWLEDGED",acknowledgment={"artifact_id":3,"run_id":run,"unit":other,"downloaded_anchor_sha256":H(raw)})
        c["DISPOSITIONS.json"]=canonical(d)
        result=anchor_summary(c,run)
        assert result[0]["status"]==result[1]["status"]=="ARTIFACT_ID_REUSED_INVALID"
        print("NO ACK repeated artifact id")
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);root=p/"run";root.mkdir()
            for rel,raw in fixture().items():
                target=root/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
            result=snapshot(root,p/"raw",writer_stopped=True,external=inputs,run_id=run)
            assert result["status"]=="LOCAL_SNAPSHOT_READBACK_ONLY" and result["publication_authority"]=="NONE"
            a=json.loads((p/"raw"/"ANCHORS.json").read_bytes());assert len(a)==16 and a[0]["status"]=="ACK_REPORTED_NOT_REMOTE_VERIFIED"
            with tarfile.open(p/"raw"/"ORIGINALS.tar.gz","r:gz") as t:
                for n,b in inputs.items():assert t.extractfile(n).read()==b
                assert t.extractfile("ANCHORS.json").read()==canonical(a)
            assert not (root/"ALLOCATION_V2.json").exists()
            print("POS full local packet contains actual pinned manifest/allocation without changing work root")
        print("PASS 2 positive, 11 negatives; no engine or publication")
