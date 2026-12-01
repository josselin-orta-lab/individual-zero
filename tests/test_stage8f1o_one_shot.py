"""No remote write and no reserved births in this suite."""
import copy
import gzip
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools import stage8f1o_one_shot_reservation as R
from tools import stage8f1o_one_shot_evidence as E
from tools import stage8f1o_independent_scientific_cold as C


class TestOneShot(unittest.TestCase):
    def test_exact_pins_and_history(self):
        self.assertGreater(len(R.source_blobs()),30)

    def test_context_rejects_pr_and_retry(self):
        with patch.dict(os.environ,{"GITHUB_EVENT_NAME":"pull_request"},clear=True):
            with self.assertRaises(R.ReservationError): R.context()
        with patch.dict(os.environ,{"GITHUB_RUN_ATTEMPT":"2"},clear=True):
            with self.assertRaises(R.ReservationError): R.context()

    def test_absence_only_404(self):
        for status in ("403","429","500"):
            with patch.object(R,"api",side_effect=R.ReservationError("HTTP "+status)):
                with self.assertRaises(R.ReservationError): R.absent("/git/ref/heads/test")
        with patch.object(R,"api",side_effect=R.ReservationError("HTTP 404")):
            R.absent("/git/ref/heads/test")
        with patch.object(R,"api",return_value={"object":{"sha":"a"*40}}):
            with self.assertRaises(R.ReservationError): R.absent("/git/ref/heads/test")

    def test_exact_ruleset(self):
        rule={"id":1,"source_type":"Repository","target":"branch","enforcement":"active",
              "conditions":{"ref_name":{"include":[R.REF],"exclude":[]}},
              "bypass_actors":[],"rules":[{"type":k} for k in ("update","deletion","non_fast_forward")]}
        def api(method,path,**kwargs):
            self.assertEqual(method,"GET")
            if path.startswith("/rulesets?"): return [rule]
            if path=="/rulesets/1":
                self.assertTrue(kwargs["admin"])
                return rule
            self.assertTrue(kwargs["admin"])
            return {"enabled":True}
        with patch.object(R,"api",side_effect=api):
            self.assertEqual(R.protection()["id"],1)
            for k,v in (("bypass_actors",[{"id":2}]),("conditions",{"ref_name":{"include":["~ALL"],"exclude":[]}}),
                        ("rules",rule["rules"]+[{"type":"creation"}])):
                old=rule[k];rule[k]=v
                with self.assertRaises(R.ReservationError): R.protection()
                rule[k]=old
            del rule["bypass_actors"]
            with self.assertRaises(R.ReservationError): R.protection()

    def test_atomic_claim_ambiguous_never_retries(self):
        ctx={"head_sha":"a"*40,"run_id":"99","rehearsal_ids":["1","2"]}
        proof={"tree":"b"*40}
        writes=[]
        def api(method,path,payload=None):
            writes.append((method,path))
            if path=="/git/blobs":
                return {"sha":R.F.blob(payload["content"].encode())}
            if path=="/git/trees": return {"sha":"c"*40}
            if path=="/git/commits": return {"sha":"d"*40}
            raise R.ReservationError("ambiguous create")
        with TemporaryDirectory() as d:
            p=Path(d)/"receipt.json"
            with patch.object(R,"context",return_value=ctx),patch.object(R,"preflight",return_value=proof),patch.object(R,"api",side_effect=api):
                with self.assertRaises(R.ReservationError): R.reserve(p)
            self.assertFalse(p.exists())
            self.assertTrue(p.with_suffix(".PENDING.json").exists())
            self.assertEqual(writes.count(("POST","/git/refs")),1)
            self.assertTrue(all(m=="POST" for m,_ in writes))

    def test_archive_roundtrip_partial_and_corruption(self):
        with TemporaryDirectory() as d:
            d=Path(d);src=d/"src";src.mkdir()
            (src/"DEV-test.json.gz").write_bytes(gzip.compress(b'{"a":1}',mtime=0))
            (src/"checkpoint-01.json").write_bytes(b"{}")
            receipt={"synthetic":True}
            m=E.pack(src,d/"bundle",receipt=receipt)
            self.assertEqual(m["original_gzip_count"],1)
            E.unpack(d/"bundle",d/"out",receipt=receipt)
            self.assertEqual((d/"out/DEV-test.json.gz").read_bytes(),(src/"DEV-test.json.gz").read_bytes())
            with self.assertRaises(ValueError): E.unpack(d/"bundle",d/"wrong",receipt={})
            p=d/"bundle"/E.ARCHIVE;p.write_bytes(p.read_bytes()+b"x")
            with self.assertRaises(ValueError): E.unpack(d/"bundle",d/"tampered",receipt=receipt)

    def test_writer_refuses_wrong_order_and_reserved_factory(self):
        from tools import stage8f1o_scientific_native as N
        with self.assertRaises(R.ReservationError): N._world({}, {}, None)
        with TemporaryDirectory() as d:
            w=E.Writer(d,{"tree":"a"*40})
            with self.assertRaises(ValueError):
                w.part({"id":"O02","seed":R.SEEDS[1]},R.ORDERS[0],{})
            self.assertEqual(list(Path(d).iterdir()),[])

    def test_cold_rejects_incomplete_native_index(self):
        with TemporaryDirectory() as d:
            p=Path(d)/"index.json"
            p.write_text(json.dumps({"phase":"F1O_HELDOUT_RELEASE","cohort":"SCIENCE","source_tree":"a",
                "entries":[],"failures":1,"science_verdict":None,"frozen_grid":R.F.GRID_BLOB,
                "frozen_protocol":R.F.PROTOCOL_BLOB,"producer_status":"INCOMPLETE_NATIVE_NO_RETRY","no_retry":True}))
            with self.assertRaises(ValueError):
                list(E.verified_entries(d,{"origins":[]},{"tree":"a"}))

    def test_descriptives_no_adaptation(self):
        rows=[{"pairs":[{"masked":[1]*5,"corrected":[2]*5,"target":[0]*5,
                         "action":"dormir","matched":True,"clipped":{"masked":0,"corrected":0}}]}]
        self.assertEqual(C.describe(rows)["all"]["gain_channels"],[-1.]*5)


if __name__=="__main__":
    unittest.main()
