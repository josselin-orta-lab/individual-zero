"""Fictitious receipt tests only; no World, Mind, run_life or reservation."""
import json,copy,pathlib,unittest
from tools.i3_phase_settlement_dev.cold import *
from tools.i3_phase_settlement_dev import plan as Pmod,runner as R,verify as V
from unittest.mock import patch
from tempfile import TemporaryDirectory
import base64,os,sys
ROOT=pathlib.Path(__file__).resolve().parents[2]
PLAN_PATH=ROOT/R.PLAN_PATH
P=json.loads(PLAN_PATH.read_text())
def fixture(positive=True):
    p=copy.deepcopy(P);u=p["units"][0];p["horizon"]=1
    source_files={"fake.py":"1"*64};p["engine_source_sha256"]=digest(source_files);p["engine_files"]=1
    m={"schema":"i3-life-manifest/v2","execution_model":"i3-funded-v2","protocol":p["schema"],
       "source":{"sha256":digest(source_files),"files":source_files,"git_head":p["engine_source_commit"],"working_tree_dirty":False},
       "python":p["python"],"world":u["world"],"world_sha256":u["world_sha256"],"genome":p["genome"],"life_seed":u["seed"],"horizon":1}
    def fake_phase(before,w):
        bills=cost(m["world"]["laws"],w);after=before[:]
        for c,i in (("energy",0),("vigilance",4)):after[i]-=bills[c]
        return {"work":w,"body_before":before,"body_after_debit":after,
           "accounting":{c:{"requested":bill,"paid":bill,"unpaid":0.} for c,bill in bills.items()}}
    w1={"cycles":1,"simulated_steps":0,"memory_items":0,"replays":0};w2={**w1,"cycles":2 if positive else 0}
    d=fake_phase(m["world"]["body"][:],w1);l=fake_phase(d["body_after_debit"][:],w2)
    a={c:{k:d["accounting"][c][k]+l["accounting"][c][k] for k in FIELDS} for c in CHANNELS}
    w={k:w1[k]+w2[k] for k in WORK}
    base={"t":1,"action":"attendre","param":None,"option":None,"body":l["body_after_debit"],"pos":[2,2],"dead":[]}
    phases={"decision":d,"learning":l};r={**base,"cognitive_work":w,"cognitive_accounting":a,"funding_phases":phases,"info":{}}
    mid=digest(m);head=h(json.dumps([p["genome_sha256"],u["world"]["name"],u["seed"],1],separators=(",",":")).encode())
    head=h((head+json.dumps(base,separators=(",",":"),sort_keys=True)).encode())
    e=digest({"previous":mid,"record":base,"work":w,"accounting":a,"funding_phases":phases})
    accounting={"schema":"i3-cognitive-funding/v2","status":"SETTLED_FOR_DECLARED_WORK","learning_updates":int(positive),"replays_executed":0,"inactive_steps":0,"shortfall_steps":0,
                "pending_replays":0,"pending_energy":0.,"pending_vigilance":0.,"totals":a}
    out={"manifest":m,"manifest_id":mid,"genome":p["genome_sha256"],"world":u["world"]["name"],"life_seed":u["seed"],
      "horizon":1,"trace":[r],"steps_lived":1,"terminal":"censored","death_causes":[],"final_body":[round(x,6) for x in base["body"]],
      "actions":{"attendre":1},"drinks":0,"meals":0,"first_drink_step":None,"trace_head":head,"evidence_head":digest({"previous":e,"terminal":"censored","accounting":accounting}),
      "cognitive_accounting":accounting}
    return p,u,out
class Cold(unittest.TestCase):
 def test_both_coverage_classes(self):
    for positive in (True,False):
      p,u,out=fixture(positive);r=check(p,u,out)
      self.assertEqual(r["positive_learning_work"],int(positive));self.assertEqual(r["zero_learning_work_reason_unresolved"],int(not positive))
 def test_refusals(self):
    mutations=[lambda o:o.update(life_seed=2),lambda o:o["trace"][0].update(t=2),
       lambda o:o["trace"][0]["funding_phases"].pop("learning"),
       lambda o:o["trace"][0]["funding_phases"]["learning"]["accounting"]["energy"].update(paid=0.),
       lambda o:o["trace"][0]["funding_phases"]["decision"]["body_after_debit"].__setitem__(0,0.),
       lambda o:o["trace"][0]["funding_phases"]["learning"]["body_after_debit"].__setitem__(4,0.),
       lambda o:o.update(evidence_head="f"*64),lambda o:o["cognitive_accounting"].update(learning_updates=0),
       lambda o:o.update(terminal="dead"),lambda o:o["manifest"]["source"].update(working_tree_dirty=True),
       lambda o:o["trace"][0]["cognitive_work"].update(cycles=999),lambda o:o["trace"].clear()]
    for m in mutations:
       p,u,o=fixture();m(o)
       with self.assertRaises((ValueError,KeyError)):check(p,u,o)


class Admission(unittest.TestCase):
 def setUp(self):
    self.rootctx=TemporaryDirectory()
    self.addCleanup(self.rootctx.cleanup)
    self.base=pathlib.Path(self.rootctx.name)
    self.root=self.base/"work"
    self.manifest=R.canonical_read(PLAN_PATH.read_bytes());self.raw=PLAN_PATH.read_bytes()
    self.pins=R.pin_files();self.commit="a"*40;self.prereg="b"*40;self.cihead="c"*40;self.tree="d"*40
    self.delta={"schema":"i3-phase-settlement-exclusions/v1","status":"NO_CONFLICT_IN_REVIEWED_SCOPE",
      "assigned":R.roster(self.manifest),"global_freshness":"NOT_ESTABLISHED","unresolved_operational_claims":[],"matching_blob_ids":[],
      "live_claim_ref_absent":True,"live_originals_ref_absent":True,"live_ref_snapshot_sha256":"e"*64,"history_scan_sha256":"f"*64}
    self.deltaraw=R.canonical(self.delta)+b"\n"
    self.binding={"schema":"i3-phase-settlement-binding/v1","prereg_commit":self.prereg,"ci_head":self.cihead,"ci_run":234,
     "source_commit":self.manifest["engine_source_commit"],"manifest_sha256":R.h(self.raw),"transport_pins":self.pins,
     "exclusion_delta_sha256":R.h(self.deltaraw),"run_attempt":1,"work_root_sha256":R.h(str(self.root).encode()),"scope":"INTERNAL_DEV_ONLY"}
    self.bindingraw=R.canonical(self.binding)+b"\n"
    self.markerraw=R.canonical(R.marker_payload(self.manifest,self.raw,self.bindingraw,self.pins,self.root))+b"\n"
    for n,b in (("binding.json",self.bindingraw),("delta.json",self.deltaraw),("marker.json",self.markerraw)): (self.base/n).write_bytes(b)
    self.calls=[]
    self.mode="ok"
    self.addCleanup(patch.stopall)
    patch.object(R,"verified_ref_snapshot",return_value=self.delta["live_ref_snapshot_sha256"]).start()
 def get(self,path):
    self.calls.append(path)
    if path.startswith("/git/ref/"):
       return {"ref":R.REF,"object":{"sha":self.commit if self.mode!="foreign-ref" else "0"*40,"type":"commit","url":"https://api.github.com/repos/"+R.REPO+"/git/commits/"+self.commit}}
    if path.endswith("/jobs?per_page=100"):
       return {"total_count":2,"jobs":[{"name":"I3 software (Python "+v+")","status":"completed","conclusion":"success"} for v in ("3.11","3.12")]}
    if path.startswith("/actions/runs/"):
       return {"id":234,"head_sha":self.cihead,"event":"pull_request","name":"I3 proposal software checks","run_attempt":1,"status":"completed","conclusion":"success" if self.mode!="failed-ci" else "failure","repository":{"full_name":R.REPO}}
    if path.startswith("/git/commits/"):
       sha=path.rsplit("/",1)[1]
       return {"sha":sha,"tree":{"sha":self.tree if self.mode!="foreign-tree" or sha==self.prereg else "0"*40}}
    p=path.removeprefix("/contents/").split("?ref=")[0]
    if p==R.MARKER:b=self.markerraw if self.mode!="changed-marker" else b"forged"
    elif p==R.PLAN_PATH:b=self.raw
    elif p.startswith(R.TOOLS):b=(ROOT/p).read_bytes() if self.mode!="changed-transport" else b"changed"
    else:raise AssertionError(path)
    return {"encoding":"base64","path":p,"content":base64.b64encode(b).decode()}
 def verify(self,**kwargs):
    a=dict(raw=self.markerraw,commit=self.commit,manifest=self.manifest,manifest_raw=self.raw,binding_raw=self.bindingraw,delta_raw=self.deltaraw,pins=self.pins,root=self.root);a.update(kwargs)
    return R.marker_check(**a)
 def test_static_plan_exact_and_domain(self):
    self.assertEqual(self.raw,R.canonical(Pmod.design())+b"\n")
    nums=[u[k] for u in self.manifest["units"] for k in ("seed","index")]
    self.assertEqual(len(set(nums)),16);self.assertEqual({n.bit_length() for n in nums},{256})
    self.assertEqual(self.manifest["maximum_motor_ticks"],128)
    with patch.object(Pmod,"source_snapshot",return_value={"sha256":"0"*64,"files":{},"git_head":"a"*40,"working_tree_dirty":False}):
      with self.assertRaises(PermissionError):Pmod.plan()
 def test_marker_binding_and_refusals(self):
    with patch.object(R,"get",side_effect=self.get):
       self.assertEqual(self.verify()["prereg_commit"],self.prereg)
       for mode in ("foreign-ref","changed-marker","failed-ci","foreign-tree","changed-transport"):
          self.mode=mode
          with self.subTest(mode=mode),self.assertRaises(PermissionError):self.verify()
       self.mode="ok"
       with patch.object(R,"verified_ref_snapshot",return_value="0"*64),self.assertRaises(PermissionError):self.verify()
       for override in ({"raw":b"forged"},{"root":self.base/"other"},{"delta_raw":b"{}\n"},{"pins":{}},{"commit":"0"}):
          with self.subTest(override=list(override)),self.assertRaises(PermissionError):self.verify(**override)
    self.assertFalse(self.root.exists())
 def test_missing_claim_and_failure_burns_once(self):
    # Patching only the engine callable to prove no native execution in fixtures.
    with patch.object(R,"plan",return_value=self.manifest),patch.object(R,"get",side_effect=self.get),patch("i3.runtime.life.run_life",side_effect=RuntimeError("fixture")) as native:
       args=(PLAN_PATH,self.base/"binding.json",self.base/"delta.json",self.base/"marker.json",self.commit,self.root)
       self.mode="foreign-ref"
       with self.assertRaises(PermissionError):R.execute(*args)
       native.assert_not_called();self.assertFalse(self.root.exists())
       self.mode="ok"
       with self.assertRaises(RuntimeError):R.execute(*args)
       native.assert_called_once()
       with self.assertRaises(PermissionError):R.execute(*args)
       native.assert_called_once()
    self.assertTrue((self.root/"unit-00/ATTEMPT_ENTERED.json").is_file())
    self.assertFalse((self.root/"unit-01").exists())
    r=V.verify(self.root)
    self.assertEqual(r["status"],"DEV_INCOMPLETE_NO_RETRY");self.assertEqual(r["sealed"],0)
    self.assertEqual([x["status"] for x in r["dispositions"]],["ATTEMPT_ENTERED"]+["NOT_STARTED"]*7)

if __name__=="__main__":unittest.main()
