"""Synthetic and static funding-boundary controls, no new native life or reservation."""
import base64,copy,gzip,hashlib,json,pathlib,unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch
from tools.i3_decision_boundary_dev import cold as C,phase_contract as P,plan as Pmod,runner as R,verify as V
ROOT=pathlib.Path(__file__).resolve().parents[2]
PLAN_PATH=ROOT/R.PLAN_PATH
PLAN=json.loads(PLAN_PATH.read_text())
PREVIOUS=ROOT/"docs/research/studies/i3-native-phase-settlement-dev-20261230/PLAN.json"
PREVIOUS2=ROOT/"docs/research/studies/i3-native-funding-boundary-dev-20261230/PLAN.json"

def synthetic_plan():
    p=copy.deepcopy(PLAN);p["schema"]="TEST_ONLY_FUNDING_BOUNDARY";p["horizon"]=1
    files={"fictional-source.py":"1"*64};p["engine_source_sha256"]=P.digest(files);p["engine_files"]=1
    for i,u in enumerate(p["units"]):u["index"]=500+i;u["seed"]=700+i
    return p,files

def fixture(mode,p=None,unit=None):
    if p is None:p,files=synthetic_plan()
    else:files={"fictional-source.py":"1"*64}
    u=unit or p["units"][3];positive=mode=="positive";admitted=mode in ("mixed","positive")
    label={"none":"NO_PROCESSING_BUDGET","score":"NO_FUNDED_SCORE","control":"NO_FUNDED_MOTOR","mixed":"FUNDED","positive":"FUNDED"}[mode]
    category=C.CATEGORIES[label];scored=0 if mode in ("none","score") else 1;offered=0 if mode=="none" else 1;rejected=int(mode=="control")
    w1={"cycles":0 if mode=="none" else 3,"simulated_steps":0,"memory_items":0,"replays":0};w2={**w1,"cycles":2 if positive else 0}
    def phase(before,w):
        bills=P.cost(u["world"]["laws"],w);after=before[:]
        for c,i in (("energy",0),("vigilance",4)):after[i]-=bills[c]
        return {"work":w,"body_before":before,"body_after_debit":after,
              "accounting":{c:{"requested":bill,"paid":bill,"unpaid":0.} for c,bill in bills.items()}}
    d1=phase(u["world"]["body"][:],w1);l=phase(d1["body_after_debit"][:],w2)
    a={c:{k:d1["accounting"][c][k]+l["accounting"][c][k] for k in P.FIELDS} for c in P.CHANNELS};w={k:w1[k]+w2[k] for k in P.WORK}
    fam=lambda n:{"resource":0,"movement":0,"exploration":0,"rest":n}
    witness=[{"option":"attendre","base_return":1.0,"curiosity_bonus_applied":0.2,"risk_penalty_applied":-0.1,
              "curiosity_bonus_computed":0.2,"risk_penalty_computed":-0.1,"total_score":1.1}] if scored else []
    choice="attendre" if admitted else None
    comp=None if not scored else {"scored_order":["attendre"],"winner_before_control":"attendre","control_order":["attendre"],
         "control_attempts":[{"option":"attendre","admitted":admitted}],"paid_competition_cycles":0,
         "status":"ACTION_ADMITTED" if admitted else "ALL_CONTROLS_REJECTED","final_admitted_option":choice,
         "final_admitted_action":choice,"tie_candidates":["attendre"],"selection_mechanism":"raw_score_fallback"}
    diag={"decision_outcome":category,"offered_options":offered,"scored_options":scored,"rejected_controls":rejected,
          "offered_families":fam(offered),"scored_families":fam(scored),"pre_body":u["world"]["body"],"score_witness":witness}
    if comp is not None:diag["competition_witness"]=comp
    if admitted:diag["admitted_action"]=choice
    row={"step_observation":"POST_DECISION_PRE_PHYSICS","body_before_decision":u["world"]["body"],
         "funding":label,"decision_outcome":category,"offered_options":offered,"scored_options":scored,"offered_families":fam(offered),
         "scored_families":fam(scored),"paid_option_scores":witness,"competition":comp,"chosen_option":choice,
         "physical_action":choice,"physical_param":None,"paid_decision_work":w1}
    m={"schema":"i3-life-manifest/v2","execution_model":"i3-funded-v2","protocol":p["schema"],"python":p["python"],
       "source":{"sha256":P.digest(files),"files":files,"git_head":p["engine_source_commit"],"working_tree_dirty":False},
       "world":u["world"],"world_sha256":u["world_sha256"],"genome":p["genome"],"life_seed":u["seed"],"horizon":1}
    base={"t":1,"action":choice,"param":None,"option":choice,"body":l["body_after_debit"],"pos":u["world"]["spawn"],"dead":[]}
    phases={"decision":d1,"learning":l};record={**base,"cognitive_work":w,"cognitive_accounting":a,"funding_phases":phases,"info":{"funding":label,"option":choice,"observer":diag}}
    mid=P.digest(m);head=P.h(json.dumps([p["genome_sha256"],u["world"]["name"],u["seed"],1],separators=(",",":")).encode())
    head=P.h((head+json.dumps(base,separators=(",",":"),sort_keys=True)).encode())
    e=P.digest({"previous":mid,"record":base,"work":w,"accounting":a,"funding_phases":phases})
    accounting={"schema":"i3-cognitive-funding/v2","status":"SETTLED_FOR_DECLARED_WORK","learning_updates":int(positive),
                "replays_executed":0,"inactive_steps":int(not admitted),"shortfall_steps":0,"pending_replays":0,"pending_energy":0.,"pending_vigilance":0.,"totals":a}
    aggregate={**{k:int(k==category) for k in C.CATEGORIES.values()},"offered_options":offered,"scored_options":scored,
               "rejected_controls":rejected,"offered_families":fam(offered),"scored_families":fam(scored)}
    out={"manifest":m,"manifest_id":mid,"genome":p["genome_sha256"],"world":u["world"]["name"],"life_seed":u["seed"],
      "horizon":1,"trace":[record],"steps_lived":1,"terminal":"censored","death_causes":[],"final_body":[round(x,6) for x in base["body"]],
      "actions":{choice or "physical_inactivity":1},"drinks":0,"meals":0,"first_drink_step":None,
      "trace_head":head,"evidence_head":P.digest({"previous":e,"terminal":"censored","accounting":accounting}),"cognitive_accounting":accounting,
      "observer_decision_diagnostics":aggregate,"observer_full_competition":{"schema":"i3-p5e-full-paid-competition/v1","status":"DEVELOPMENT_ONLY_EXTERNAL_WITNESS","steps":[row]},
      "effect_readout":"full","score_addend_mode":"normal"}
    return p,u,out

class FundingCold(unittest.TestCase):
    def test_exact_design_and_previous_consumed_disjunction(self):
        self.assertEqual(PLAN_PATH.read_bytes(),R.canonical(Pmod.design())+b"\n")
        old=json.loads(PREVIOUS.read_bytes());old2=json.loads(PREVIOUS2.read_bytes());coords=lambda p:{r[k] for r in p["units"] for k in ("seed","index")}
        self.assertEqual(len(coords(PLAN)),32);self.assertEqual({n.bit_length() for n in coords(PLAN)},{256});self.assertFalse(coords(PLAN)&(coords(old)|coords(old2)))
        self.assertEqual(PLAN["maximum_lives"],16);self.assertEqual(PLAN["maximum_motor_ticks"],128)
        self.assertEqual(hashlib.sha256((ROOT/"tools/i3_funding_boundary_dev/phase_contract.py").read_bytes()).hexdigest(),"00aa08130e6706ab2b003b9ca9871b0d1c013567698b932d600cf4d690964af4")
    def test_all_categories_and_mixed(self):
        for mode in ("none","score","control","mixed","positive"):
            with self.subTest(mode=mode):
                p,u,o=fixture(mode);r=C.check(p,u,o)
                self.assertEqual(r["mixed_paid_decision_zero_learning_admitted_nonterminal"],int(mode=="mixed"))
                self.assertEqual(r["voluntary_refusal"],"NOT_ESTABLISHED")
                self.assertEqual(len(r["no_funded_score_ticks"]),int(mode=="score"))
                self.assertEqual(len(r["control_rejected_ticks"]),int(mode=="control"))
                self.assertEqual(sum(r["decision_categories"].values()),1)
    def test_observer_falsifiers(self):
        mutations=[
            lambda o:o.pop("observer_full_competition"),
            lambda o:o["observer_full_competition"]["steps"][0].update(physical_action="boire"),
            lambda o:o["observer_full_competition"]["steps"][0].update(funding="NO_FUNDED_MOTOR"),
            lambda o:o["observer_full_competition"]["steps"][0].update(scored_options=2),
            lambda o:o["observer_full_competition"]["steps"][0]["paid_decision_work"].update(cycles=99),
            lambda o:o["observer_full_competition"]["steps"][0]["paid_option_scores"][0].update(total_score=999.),
            lambda o:o["observer_full_competition"]["steps"][0]["competition"].update(paid_competition_cycles=1),
            lambda o:o["observer_full_competition"]["steps"][0]["competition"].update(control_order=["boire"]),
            lambda o:o["observer_full_competition"]["steps"][0]["competition"].update(tie_candidates=["bad"]),
            lambda o:o["observer_full_competition"]["steps"][0]["competition"]["control_attempts"][0].update(admitted=False),
            lambda o:o["observer_decision_diagnostics"].update(action_admitted=0),
            lambda o:o["observer_full_competition"]["steps"].clear(),
            lambda o:o.update(effect_readout="blind_all"),
            lambda o:o["trace"][0]["funding_phases"].pop("learning"),
            lambda o:o.update(evidence_head="f"*64),
        ]
        for change in mutations:
            p,u,o=fixture("mixed");change(o)
            with self.assertRaises((ValueError,KeyError)):C.check(p,u,o)
    def test_full_cold_bundle_two_blocks_and_missing_mixed(self):
        for all_mixed in (True,False):
            with self.subTest(all_mixed=all_mixed),TemporaryDirectory() as d:
                root=pathlib.Path(d);p,files=synthetic_plan();pr=R.canonical(p)+b"\n";assigned=R.roster(p)
                delta={"assigned":assigned,"status":"NO_CONFLICT_IN_REVIEWED_SCOPE","global_freshness":"NOT_ESTABLISHED","prior_completed_studies":p["prior_completed_studies"]};dr=R.canonical(delta)+b"\n"
                bind={"manifest_sha256":R.h(pr),"exclusion_delta_sha256":R.h(dr),"transport_pins":{}};br=R.canonical(bind)+b"\n"
                marker={"assigned":assigned,"manifest_sha256":R.h(pr),"binding_sha256":R.h(br),"source_commit":p["engine_source_commit"],"transport_pins":{},"status":"CONSUMED_BEFORE_EXPOSURE_NO_RETRY"}
                for n,b in (("PLAN.json",pr),("BINDING.json",br),("EXCLUSION_DELTA.json",dr),("REMOTE_MARKER.json",R.canonical(marker)+b"\n"),("REMOTE_COMMIT.txt",b"a"*40+b"\n")):R.write(root/n,b)
                rows=[]
                for i,u in enumerate(p["units"]):
                    # Only use positive/mixed at >=0.35 V, below processing zero.
                    level=u["condition"].split("/")[1]
                    mode="none" if level=="below-processing" else "score" if level=="score-floor-gap" else "control" if (all_mixed or u["block"]=="primary") else "mixed"
                    _,_,o=fixture(mode,p,u)
                    raw=R.canonical(o)+b"\n";gz=gzip.compress(raw,mtime=0);receipt=C.check(p,u,json.loads(raw))
                    receipt.update(raw_sha256=R.h(raw),gzip_sha256=R.h(gz),raw_bytes=len(raw),gzip_bytes=len(gz))
                    folder=root/("unit-%02d"%i);folder.mkdir();R.write(folder/"ATTEMPT_ENTERED.json",R.canonical(u)+b"\n");R.write(folder/"ORIGINAL.json.gz",gz);R.write(folder/"RECEIPT.json",R.canonical(receipt)+b"\n");rows.append({"unit":u["unit"],"status":"SEALED_NATIVE_DEV"})
                R.write(root/"DISPOSITIONS.json",R.canonical(rows)+b"\n")
                report=V.verify(root)
                self.assertEqual(report["status"],"DEV_DECISION_BOUNDARY_COVERAGE_PASS" if all_mixed else "DEV_INSUFFICIENT_COVERAGE")
                self.assertEqual(report["sealed"],16);self.assertEqual(report["motor_ticks"],16)
                self.assertEqual([x["assigned"] for x in report["blocks"]],[8,8])
                (root/"unit-04/ORIGINAL.json.gz").write_bytes(b"corrupt")
                with self.assertRaises((ValueError,PermissionError,gzip.BadGzipFile)):V.verify(root)

class Admission(unittest.TestCase):
 def setUp(self):
    self.rootctx=TemporaryDirectory()
    self.addCleanup(self.rootctx.cleanup)
    self.base=pathlib.Path(self.rootctx.name)
    self.root=self.base/"work"
    self.manifest=R.canonical_read(PLAN_PATH.read_bytes());self.raw=PLAN_PATH.read_bytes()
    self.pins=R.pin_files();self.commit="a"*40;self.prereg="b"*40;self.cihead="c"*40;self.tree="d"*40
    self.delta={"schema":"i3-decision-boundary-exclusions/v1","status":"NO_CONFLICT_IN_REVIEWED_SCOPE",
      "assigned":R.roster(self.manifest),"global_freshness":"NOT_ESTABLISHED","unresolved_operational_claims":[],"matching_blob_ids":[],
      "live_claim_ref_absent":True,"live_originals_ref_absent":True,"live_ref_snapshot_sha256":"e"*64,"history_scan_sha256":"f"*64,"prior_completed_studies":self.manifest["prior_completed_studies"]}
    self.deltaraw=R.canonical(self.delta)+b"\n"
    self.binding={"schema":"i3-decision-boundary-binding/v1","prereg_commit":self.prereg,"ci_head":self.cihead,"ci_run":234,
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
    for study in self.manifest["prior_completed_studies"]:
       claim_ref,originals_ref,_=R.PRIOR_STUDIES[study["schema"]]
       if path=="/git/ref/heads/"+claim_ref.removeprefix("refs/heads/"):
          return {"ref":claim_ref,"object":{"type":"commit","sha":study["consumed_commit"]}}
       if path=="/git/ref/heads/"+originals_ref.removeprefix("refs/heads/"):
          return {"ref":originals_ref,"object":{"type":"commit","sha":study["original_commit"] if self.mode!="prior-drift" else "0"*40}}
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
    elif p in {v[2] for v in R.PRIOR_STUDIES.values()}:
       b=(PREVIOUS2 if "funding-boundary" in p else PREVIOUS).read_bytes() if self.mode!="prior-bytes" else b"forged"
    elif p.startswith(R.TOOLS):b=(ROOT/p).read_bytes() if self.mode!="changed-transport" else b"changed"
    else:raise AssertionError(path)
    return {"encoding":"base64","path":p,"content":base64.b64encode(b).decode()}
 def verify(self,**kwargs):
    a=dict(raw=self.markerraw,commit=self.commit,manifest=self.manifest,manifest_raw=self.raw,binding_raw=self.bindingraw,delta_raw=self.deltaraw,pins=self.pins,root=self.root);a.update(kwargs)
    return R.marker_check(**a)
 def test_static_plan_exact_and_domain(self):
    self.assertEqual(self.raw,R.canonical(Pmod.design())+b"\n")
    nums=[u[k] for u in self.manifest["units"] for k in ("seed","index")]
    self.assertEqual(len(set(nums)),32);self.assertEqual({n.bit_length() for n in nums},{256})
    self.assertEqual(self.manifest["maximum_motor_ticks"],128)
    with patch.object(Pmod,"source_snapshot",return_value={"sha256":"0"*64,"files":{},"git_head":"a"*40,"working_tree_dirty":False}):
      with self.assertRaises(PermissionError):Pmod.plan()
 def test_marker_binding_and_refusals(self):
    with patch.object(R,"get",side_effect=self.get):
       self.assertEqual(self.verify()["prereg_commit"],self.prereg)
       for mode in ("foreign-ref","changed-marker","failed-ci","foreign-tree","changed-transport","prior-drift","prior-bytes"):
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
    self.assertEqual([x["status"] for x in r["dispositions"]],["ATTEMPT_ENTERED"]+["NOT_STARTED"]*15)

if __name__=="__main__":unittest.main()
