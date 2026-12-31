"""Exact three stops; previous 27 complete ledger remains unchanged."""
from pathlib import Path
from tools.i3_origin_arrival_v2_dev.stopped_prior import STOPS as TWO,summary
from tools.i3_origin_marginal_switch_only_agreement_dev import stopped_prior as T
from tools.i3_history_nonperiodic_support_dev.phase_contract import h,need
import json
ROOT=Path(__file__).resolve().parents[2]
DOC=ROOT/'docs/research/studies/i3-internal-twenty-seven-cohort-three-stops-ledger-20261231'
THIRD=T.registry(DOC/'STOP_REGISTRY.json')
raw=(DOC/'COORDINATE_EXTENSION.json').read_bytes()
need(h(raw)=='166d87bc45db15607ee2725118f20ee04ca90c8f95a88413c158bc70e331261c','third stop extension differs')
ext=json.loads(raw);need(ext['known_consumed_coords']==4464 and ext['third_stop']==summary(THIRD),'third stop report identity')
STOPS=TWO+[THIRD];THIRD_STUDY=T.STUDY
def refs():return {k:v for s in STOPS for k,v in ((s['claim_ref'],s['claim_commit']),(s['stop_ref'],s['stop_commit']))}
def verify_third(read,seen):return T.verify(read,seen,THIRD)
def local_third(root):return T.local_stop(root,THIRD)
