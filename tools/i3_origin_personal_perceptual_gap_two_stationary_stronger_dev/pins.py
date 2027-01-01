"""Exact prior transport pins plus new reader/transport and sealed 29th ledger."""
from pathlib import Path
from tools.i3_history_nonperiodic_support_dev.phase_contract import h
from tools.i3_origin_personal_perceptual_gap_two_stationary_dev.pins import PINS as PRIOR_PINS
NEW=('__init__.py','schedule.py','schedule_structures.py','design.py','native_cold.py','pair_cold.py','score_external.py','score_personal.py','water_path.py','cohort_readout.py','readout.py','launch_gate.py','operator_preclaim.py','operator_runner.py','prior.py','stops.py','contract.py','plan.py','prepare_claim.py','pins.py','transport.py','verify.py','inventory.py','scan_payload.py','scan_history.py','ref_read.py','preclaim_source_ci_gate.py','lag2_probe.py')
PINS=PRIOR_PINS+tuple('tools/i3_origin_personal_perceptual_gap_two_stationary_stronger_dev/'+n for n in NEW) + ('tools/i3_gap_two_known_regime_benchmark.py', 'tools/i3_gap_two_stationary_detached_probe_filter.py', 'tools/i3_gap_two_stationary_known_rate_benchmark.py', 'tools/i3_internal_thirty_two_dev_ledger.py', 'tools/i3_perceptual_gap_two_stationary_actual_work_audit.py', 'tools/i3_perceptual_gap_two_stationary_geometry_audit.py', 'tools/i3_perceptual_gap_two_stationary_opportunity_funnel_audit.py', 'docs/research/studies/i3-internal-thirty-two-cohort-three-stops-ledger-20270101/REGISTRY.json', 'docs/research/studies/i3-internal-thirty-two-cohort-three-stops-ledger-20270101/COHORT_LEDGER.json', 'docs/research/studies/i3-native-personal-perceptual-gap-two-stationary-stronger-signal-dev-20270101/READOUT_METHOD.md')
def pins():
    root=Path(__file__).resolve().parents[2]
    return {p:h((root/p).read_bytes()) for p in PINS}
