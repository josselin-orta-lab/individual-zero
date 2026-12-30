"""Read-only lower-bound funding analysis on already sealed originals."""
import gzip,json,hashlib,pathlib,subprocess
ROOTS=(("phase-settlement","2a05c3fe23b430efeb1d65200f5dc604960edc171c82b24761b5efcb6363a312","3bbf264a4e28a3f57f14203bce3e98ef73c7c290"),
       ("funding-boundary","f88a493c0871f81e049e59f57463b33410255f9de648c16e79b6bb0a80ea0352","16b786fed9470e62decf7b6c2f9370e5baf7ad01"))
SOURCE="839c72ebbd00feb923dafb48949b3c6720f9d167"
PINS={"src/i3/modules/mind.py":"c23b760c19274d01d4c839084d3c654771276d264db49dd821df98378cfb8f18",
      "src/i3/modules/body.py":"af6de9b2a0ed346ca6a1c9a65e8704d607b63bb9347e3698dac02a03efdb5e10",
      "src/i3/runtime/life.py":"08cc0e44e6e5be97ba711a189bfb59c4304942c1033fdb754421aeb943fa27f1"}
def h(b):return hashlib.sha256(b).hexdigest()
def need(x,msg):
    if not x:raise ValueError(msg)
def check(engine_root,phase_root,funding_root):
    engine=pathlib.Path(engine_root)
    need(subprocess.check_output(["git","-C",str(engine),"rev-parse","HEAD"],text=True).strip()==SOURCE,"source commit")
    for p,s in PINS.items():need(h((engine/p).read_bytes())==s,"source bytes")
    result=[]
    for (label,expected,commit),root in zip(ROOTS,(phase_root,funding_root)):
        root=pathlib.Path(root);cold=(root/"COLD_REPORT.json").read_bytes();need(h(cold)==expected,"cold report")
        report=json.loads(cold);rows=[]
        count={"lived_ticks":0,"admitted_mixed":0,"admitted_mixed_below_learning_floor":0,
               "no_processing_records":0,"no_processing_below_floor":0,"no_funded_score":0,"control_rejected":0}
        for i,rec in enumerate(report["receipts"]):
            raw=(root/f"unit-{i:02}"/"ORIGINAL.json.gz").read_bytes()
            need(h(raw)==rec["gzip_sha256"] and len(raw)==rec["gzip_bytes"],"original identity")
            native=gzip.decompress(raw);need(h(native)==rec["raw_sha256"] and len(native)==rec["raw_bytes"],"native identity")
            life=json.loads(native);laws=life["manifest"]["world"]["laws"];need(life["manifest"]["source"]["git_head"]==SOURCE,"life source")
            for s in life["trace"]:
                count["lived_ticks"]+=1
                d=s["funding_phases"]["decision"];l=s["funding_phases"]["learning"]
                e_floor=3*laws["energy_per_cycle"];v_floor=3*laws["vigilance_per_cycle"]
                e_learn=2*laws["energy_per_cycle"];v_learn=2*laws["vigilance_per_cycle"]
                if s["info"]["funding"]=="NO_PROCESSING_BUDGET":
                    count["no_processing_records"]+=1
                    if d["body_before"][0]<e_floor or d["body_before"][4]<v_floor:count["no_processing_below_floor"]+=1
                elif s["info"]["funding"]=="NO_FUNDED_SCORE":count["no_funded_score"]+=1
                elif s["info"]["funding"]=="NO_FUNDED_MOTOR":count["control_rejected"]+=1
                if s["action"] is not None and not s["dead"] and any(d["work"].values()) and not any(l["work"].values()):
                    count["admitted_mixed"]+=1
                    below=l["body_before"][0]<e_learn or l["body_before"][4]<v_learn
                    count["admitted_mixed_below_learning_floor"]+=int(below)
                    rows.append({"unit":rec["unit"],"tick":s["t"],"action":s["action"],"before_learning_energy":l["body_before"][0],
                                 "before_learning_vigilance":l["body_before"][4],"minimum_base_learning_energy":e_learn,
                                 "minimum_base_learning_vigilance":v_learn,"below_known_lower_bound":below})
        need(count["lived_ticks"]==report["motor_ticks"],"complete denominator")
        result.append({"study":label,"original_commit":commit,"cold_report_sha256":expected,"counts":count,"mixed_rows":rows})
    return {"schema":"i3-native-funding-lower-bound-posthoc/v1","status":"SOURCE_BOUND_POSTHOC_NOT_A_NEW_COHORT",
      "source_commit":SOURCE,"source_pins":PINS,
      "basis":"Mind.decide allocates 3 cycles before processing; Mind.prepare_learning allocates an update with 2 cycles plus nonnegative additional work; actual phase body comes from verified native funding_phases. Lower bounds exclude any assumption about future recovery.",
      "interpretation":"Rows below a known lower bound cannot fund that base block under the pinned nonnegative rates. Zero declared work outside those bounds remains unresolved. Native funding strings are raw-custodied observations. No voluntary refusal, exact full base cost, scientific efficacy or generalization claimed.",
      "studies":result}
if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine_checkout");parser.add_argument("phase_originals");parser.add_argument("funding_originals")
    args=parser.parse_args()
    print(json.dumps(check(args.engine_checkout,args.phase_originals,args.funding_originals),sort_keys=True,separators=(",",":"),allow_nan=False))
