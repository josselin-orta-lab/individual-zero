"""Exact prior transport pins plus new reader/transport and sealed 29th ledger."""
from pathlib import Path
from tools.i3_history_nonperiodic_support_dev.phase_contract import h
from tools.i3_origin_personal_feedback_dev.pins import PINS as PRIOR_PINS
NEW=('__init__.py','schedule.py','schedule_structures.py','design.py','native_cold.py','pair_cold.py','score_external.py','score_personal.py','water_path.py','cohort_readout.py','readout.py','launch_gate.py','operator_preclaim.py','operator_runner.py','prior.py','stops.py','contract.py','plan.py','prepare_claim.py','pins.py','transport.py','verify.py','inventory.py','scan_payload.py','scan_history.py','ref_read.py','preclaim_source_ci_gate.py')
PINS=PRIOR_PINS+tuple('tools/i3_origin_personal_perceptual_feedback_dev/'+n for n in NEW)+('tools/i3_internal_twenty_nine_dev_ledger.py','tools/i3_personal_feedback_actual_work_audit.py','tools/i3_personal_feedback_opportunity_funnel_audit.py','docs/research/studies/i3-internal-twenty-nine-cohort-three-stops-ledger-20270101/REGISTRY.json','docs/research/studies/i3-internal-twenty-nine-cohort-three-stops-ledger-20270101/COHORT_LEDGER.json','docs/research/studies/i3-native-personal-perceptual-feedback-switch-dev-20270101/SOURCE_METHOD.md','docs/research/studies/i3-native-personal-perceptual-feedback-switch-dev-20270101/READOUT_METHOD.md')
def pins():
    root=Path(__file__).resolve().parents[2]
    return {p:h((root/p).read_bytes()) for p in PINS}
