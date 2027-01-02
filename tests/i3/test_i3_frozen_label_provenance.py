"""Static controls for supplied trace binding, no engine or native run."""
import json
from pathlib import Path
import unittest
from tools import i3_frozen_label_provenance as P

ROOT=Path(__file__).resolve().parents[2]
REPORT=ROOT/"docs/research/studies/i3-dev-frozen-label-provenance-20270102/PROVENANCE_REPORT.json"

class LabelProvenanceTests(unittest.TestCase):
    def synthetic(self):
        info={"supplied":True}
        same={"native_step_head":"a","info_sha256":P.digest(info),"post_native_state_sha256":"b"}
        p={"t":4,"head":"p","capture_sha256":"c","pre_native_state_sha256":"d",**same}
        e={"primitive":{"t":4,"world_tick_before":3,"capture_sha256":"c","pre_native_state_sha256":"d"},
           "private_settlement_head":"p",**same}
        return p,e,{"t":4,"info":info}

    def test_exact_occurrence_not_merely_equal_labels(self):
        p,e,t=self.synthetic()
        P.link(p,e,t,4)
        for key in ("capture_sha256","pre_native_state_sha256","world_tick_before","t"):
            bad={**e,"primitive":{**e["primitive"],key:"wrong"}}
            with self.assertRaises(ValueError):
                P.link(p,bad,t,4)
        for key in ("private_settlement_head","native_step_head","info_sha256","post_native_state_sha256"):
            with self.assertRaises(ValueError):
                P.link(p,{**e,key:"wrong"},t,4)
        with self.assertRaises(ValueError):
            P.link(p,e,{**t,"info":{"supplied":False}},4)

    def test_chain_link_and_terminal(self):
        context={"fixture":"only"}
        head=P.digest(context)
        row={"t":1,"previous":head,"context_sha256":head}
        row["head"]=P.digest(row)
        terminal=P.digest({"previous":row["head"],"context_sha256":head,"native_terminal_head":"h",
                           "steps_lived":1,"terminal":"censored"})
        chain={"context":context,"rows":[row],"head":terminal}
        P.verify_chain(chain,"h",1,"censored")
        with self.assertRaises(ValueError):
            P.verify_chain(chain,"h",1,"dead")
        with self.assertRaises(ValueError):
            P.verify_chain({**chain,"rows":[{**row,"t":2}]},"h",1,"censored")

    def test_refuses_wrong_original_or_receipt(self):
        with self.assertRaises(ValueError):
            P.review_unit(235,b"not the original",b"not the receipt",Path("."))

    def test_frozen_two_case_scope_and_dispositions(self):
        r=json.loads(REPORT.read_bytes())
        self.assertEqual(r["source_file_sha256"],P.SOURCE_PINS)
        self.assertEqual([u["target"] for u in r["units"]],[4,22])
        self.assertEqual((r["private_rows_verified"],r["external_rows_verified"],
                         r["cross_links_verified"],r["terminal_seals_verified"]),(96,96,96,4))
        for n,u in zip(P.PINS,r["units"],strict=True):
            for key,v in P.PINS[n].items():
                self.assertEqual(u[key],v)
            self.assertEqual(u["origin_world"],[1,0])
            self.assertEqual(u["pre_world_pos"],[2,0])
            self.assertIs(u["stored_personal_bit"],False)
            self.assertIs(u["actual_external_bit"],True)
            self.assertEqual(u["source_implied_neighbor_miss_probability"],"1/100")
            self.assertFalse(u["raw_random_draw_available"])
        self.assertEqual(r["interpretation"],"CONSISTENT_WITH_CODED_ADJACENT_SENSOR_MISS")
        for key in ("independent_world_replay","raw_rng_draw_replayed","causal_proof","label_substitution"):
            self.assertIs(r[key],False)
        self.assertEqual(r["scientific_verdict"],"NOT_ISSUED")
        self.assertEqual(r["activation"],"NOT_AUTHORIZED")
