"""Re-read exactly two frozen DEV #35 truth-arm originals, without engine code.

The native sensory miss branch is compatible with these distinct stored and
world bits. No RNG draw/capture payload is reconstructed, no label corrected,
no independently replayed world or new outcome score is claimed.
"""
from hashlib import sha256
import gzip
import json
from pathlib import Path
import sys

SOURCE_COMMIT = "fec802a3a0149212ea5b9caa49e6a22f6b3c3586"
SOURCE_SHA = "f6a9a0a5e8b1918b7dc5730e39d426abf04245d8176e0ae5fb904722a2fdeced"
ORIGINALS_COMMIT = "f98da5079c152eb513697ea767249f4d942f192c"
SOURCE_PINS = {
    "modules/body.py":"af6de9b2a0ed346ca6a1c9a65e8704d607b63bb9347e3698dac02a03efdb5e10",
    "modules/mind.py":"c23b760c19274d01d4c839084d3c654771276d264db49dd821df98378cfb8f18",
    "modules/personal_feedback_dev_mind.py":"647764a6045772445daaef1da72add9bead6e1533ae1e2d96e0dbe3d4c7752cf",
    "modules/personal_temporal_dev_mind.py":"0c390f32a86f362e5287877970676ccb0b407a4b600864c31888f2b20e12fae2",
    "modules/world.py":"04fdb57d1d6df517ad408e404926d054b7f5eec8f2365de48bc5904a609e030f",
    "runtime/personal_perceptual_feedback_native_observer.py":"a71bc9ddb4100a02b24e0d011818ea14ef32dace36d81bd546d628a8d0388c81",
    "runtime/personal_transition_truth_observer.py":"04131428e5ace2ae8d3caadf2095050f798ed41b3b378cbb3648fd9fedcb339b",
}
PINS = {
    235: {"target":4, "pair":"technical-repeat/compact3x2/intermittent-alternative/switch-high-low/r1",
          "gzip_bytes":92615,"gzip_sha256":"1cef003926452b724b8af54fbf11a741d4cc4ffa31f2436722235ea2cf032c01",
          "raw_bytes":771760,"raw_sha256":"47d623254db5bd7abd354290044bd15ea83820b67b0d0ad0bdbbb53b4c3a834b",
          "receipt_bytes":24700,"receipt_sha256":"b00a745818ef8ebbebbf4f42d79309aa02c0b2780bd5d7f64b0c1a37f9469bd0",
          "manifest_id":"3f864e09913b7e48486e65c0112b20f651d2fce49df410edb7eac0e0ace6a246"},
    259: {"target":22,"pair":"technical-repeat/compact4x2/persistent-alternative/stable-high/r1",
          "gzip_bytes":118398,"gzip_sha256":"6a09435d5f2d465628d7f4ad1cef95409050e5f9e0043b79cf9c1da44c680169",
          "raw_bytes":1013968,"raw_sha256":"4d1214eeae55474ec3285ff23cca469fd270763b957c046d69a1f926bc549727",
          "receipt_bytes":27484,"receipt_sha256":"d553578b2d08a814bc2fd8a3a01c037e21158f114447a871d7aaebd0d7e572c8",
          "manifest_id":"bd53fb21413b5c4e3de41f816f6eabc03a1d114e685720625dbca7e296fbbd5e"},
}

def need(ok,message):
    if not ok:
        raise ValueError(message)

def digest(value):
    return sha256(json.dumps(value,sort_keys=True,separators=(",",":"),
                             ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def validate_bytes(data,size,sha):
    need(type(data) is bytes and len(data)==size and sha256(data).hexdigest()==sha,"exact bytes")

def verify_chain(chain,head,steps,terminal):
    context=digest(chain["context"])
    previous=context
    need(len(chain["rows"])==steps,"exact chain length")
    for row in chain["rows"]:
        need(row["previous"]==previous and row["context_sha256"]==context
             and digest({k:v for k,v in row.items() if k!="head"})==row["head"],"chain hash")
        previous=row["head"]
    need(digest({"previous":previous,"context_sha256":context,"native_terminal_head":head,
                 "steps_lived":steps,"terminal":terminal})==chain["head"],"terminal seal")


def link(private,external,trace,t):
    primitive=external["primitive"]
    need(type(t) is int and (private["t"],primitive["t"],trace["t"])==(t,t,t)
         and primitive["world_tick_before"]==t-1,"same tick")
    need(primitive["capture_sha256"]==private["capture_sha256"]
         and primitive["pre_native_state_sha256"]==private["pre_native_state_sha256"]
         and external["private_settlement_head"]==private["head"]
         and all(private[k]==external[k] for k in ("native_step_head","info_sha256","post_native_state_sha256"))
         and digest(trace["info"])==private["info_sha256"],"same supplied occurrence")


def source_check(manifest,source_root):
    need(manifest["git_head"]==SOURCE_COMMIT and manifest["sha256"]==SOURCE_SHA
         and manifest["working_tree_dirty"] is False,"exact source declaration")
    for name,pin in SOURCE_PINS.items():
        need(manifest["files"][name]==pin and sha256((source_root/name).read_bytes()).hexdigest()==pin,
             "exact historical source bytes")


def review_unit(n,gz,receipt_bytes,source_root):
    pin=PINS[n]
    validate_bytes(gz,pin["gzip_bytes"],pin["gzip_sha256"])
    validate_bytes(receipt_bytes,pin["receipt_bytes"],pin["receipt_sha256"])
    raw=gzip.decompress(gz)  # exact, bounded-by-hash historical input
    validate_bytes(raw,pin["raw_bytes"],pin["raw_sha256"])
    j=json.loads(raw); r=json.loads(receipt_bytes)
    need(j["manifest_id"]==r["manifest_id"]==pin["manifest_id"] and
         all(r[k]==pin[k] for k in ("gzip_bytes","gzip_sha256","raw_bytes","raw_sha256"))
         and j["evidence_head"]==r["native_head"] and j["steps_lived"]==r["steps"]==48
         and j["terminal"]==r["terminal"]=="censored","exact unit receipt")
    need(j["world"].endswith("/"+pin["pair"]),"exact pair")
    source_check(j["manifest"]["source"],source_root)
    private=j["private_perceptual_feedback_settlement"]
    external=j["private_perceptual_feedback_truth_witness"]
    need(private["head"]==r["private_head"] and
         private["context"]["manifest_id"]==external["context"]["manifest_id"]==j["manifest_id"]
         and external["status"]=="COMPLETE_OBSERVER_WITNESS","exact chain context")
    for chain in (private,external):
        verify_chain(chain,r["native_head"],48,"censored")
    for i,(a,b,trace) in enumerate(zip(private["rows"],external["rows"],j["trace"],strict=True),1):
        link(a,b,trace,i)
    t=pin["target"]; a=private["rows"][t-1]; b=external["rows"][t-1]; trace=j["trace"][t-1]
    info=trace["info"]["dev_personal_perceptual_feedback"]
    origin=b["primitive"]["origin_world"]; pos=a["pre_world_pos"]
    need(origin==private["context"]["origin_world"]==external["context"]["origin_world"]==[1,0]
         and pos==[2,0] and a["relative_position"]==[1,0]
         and sum(abs(x-y) for x,y in zip(origin,pos,strict=True))==1,"adjacent origin at predecision")
    need(b["primitive"]["status"]=="OBSERVED_PREDECISION_WORLD_BIT" and b["primitive"]["origin_wet"] is True
         and info["storage"]==a["storage"] and a["storage"]["status"]=="STAMP_STORED"
         and a["storage"]["visible_bit"] is False and info["refresh"]=="PAID","distinct observed bits")
    process=info["feedback"]["process"]
    selected=[d for d in process["settled"] if d[:2]==[t-1,t]]
    need(process["status"]=="DEBT_PROCESSED_MASKED" and selected==[[t-1,t,1,2,False,1,4]]
         and selected[0] in a["feedback_after_decision"]["scores"],"paid personal settlement")
    p=[v for v in r["personal_feedback_diagnostic"]["rows"] if (v["issue_tick"],v["target_capture"])==(t-1,t)]
    e=[v for v in r["external_diagnostic"]["rows"] if (v["t"],v["perceptual_target"])==(t-1,t)]
    need(len(p)==len(e)==1 and p[0]["paid_bit"] is False and p[0]["debt"]==selected[0][:4]
         and p[0]["disposition"]=="SETTLED_PERSONAL_PAID_CAPTURE"
         and e[0]["actual_future_bit"] is True and e[0]["actual_future_truth_head"]==b["head"]
         and e[0]["private_settlement_head"]==a["previous"],"exact receipt labels")
    need(info["body"][3]==95,"exact predecision integrity")
    return {"unit_directory":f"unit-{n}",**pin,"private_chain_rows_verified":48,
            "external_chain_rows_verified":48,"cross_links_verified":48,"terminal_seals_verified":2,
            "origin_world":origin,"pre_world_pos":pos,"relative_position":a["relative_position"],
            "capture_sha256":a["capture_sha256"],"native_step_head":a["native_step_head"],
            "pre_native_state_sha256":a["pre_native_state_sha256"],
            "private_target_head":a["head"],"external_target_head":b["head"],
            "stored_personal_bit":False,"actual_external_bit":True,"settled_debt":selected[0],
            "predecision_integrity":95,"source_implied_neighbor_miss_probability":"1/100",
            "raw_random_draw_available":False,"capture_payload_replayed":False}


def review(directory):
    source_root=directory/"source/src/i3"
    rows=[review_unit(n,(directory/f"unit-{n}.json.gz").read_bytes(),
                      (directory/f"unit-{n}-RECEIPT.json").read_bytes(),source_root) for n in PINS]
    return {"scope":"TWO_FROZEN_DEV_35_LABEL_DISAGREEMENTS_SOURCE_COMPATIBILITY_ONLY",
            "originals_commit":ORIGINALS_COMMIT,"source_commit":SOURCE_COMMIT,"source_sha256":SOURCE_SHA,
            "source_file_sha256":SOURCE_PINS,"units":rows,"private_rows_verified":96,
            "external_rows_verified":96,"cross_links_verified":96,"terminal_seals_verified":4,
            "interpretation":"CONSISTENT_WITH_CODED_ADJACENT_SENSOR_MISS",
            "independent_world_replay":False,"raw_rng_draw_replayed":False,"causal_proof":False,
            "label_substitution":False,"scientific_verdict":"NOT_ISSUED","activation":"NOT_AUTHORIZED"}


if __name__=="__main__":
    print(json.dumps(review(Path(sys.argv[1])),sort_keys=True,indent=2))
