"""Exact transport/read-only dependencies, including shared canonical handoff."""
from pathlib import Path
from tools.i3_history_nonperiodic_support_dev.phase_contract import h
NEW=('__init__.py','schedule.py','design.py','native_cold.py','pair_cold.py','score_temporal.py','water_path.py','readout.py','launch_gate.py','operator_preclaim.py','operator_runner.py','prior.py','contract.py','plan.py','prepare_claim.py','pins.py','transport.py','verify.py','inventory.py','scan_payload.py','scan_history.py','ref_read.py')
V2=('__init__.py','marker_handoff.py','stopped_prior.py','prior.py','contract.py','verify.py','inventory.py')
STOCK=('__init__.py','prior.py','contract.py','verify.py','pair_cold.py','clock_audit.py','readout.py','schedule.py')
TRUTH=('__init__.py','design.py','schedule.py','native_cold.py','pair_cold.py','score_truth.py')
OLD=('__init__.py','plan.py','transport.py','contract.py','prior.py','native_cold.py','pair_cold.py','verify.py','design.py','prepare_claim.py')
PINS=tuple('tools/i3_origin_temporal_dev/'+n for n in NEW)+tuple('tools/i3_origin_arrival_v2_dev/'+n for n in ('__init__.py','contract.py','schedule.py','prior.py','stopped_prior.py','verify.py','native_cold.py','pair_cold.py','score_arrival.py','readout.py','scan_history.py','scan_payload.py'))+tuple('tools/i3_origin_arrival_dev/'+n for n in ('__init__.py','contract.py','schedule.py','prior.py','scan_history.py','scan_payload.py'))+tuple('tools/i3_stock_predictability_dev/'+n for n in STOCK)+tuple('tools/i3_hydration_load_v2_dev/'+n for n in V2)+tuple('tools/i3_hydration_load_dev/'+n for n in ('__init__.py','contract.py','prior.py','schedule.py','pair_cold.py','water_path.py'))+tuple('tools/i3_origin_truth_dev/'+n for n in TRUTH)+tuple('tools/i3_private_transition_dev/'+n for n in OLD)+(
    'tools/i3_optional_acquisition_dev/verify_native_transition_consumer.py','tools/i3_optional_acquisition_dev/verify_gate.py','tools/i3_optional_acquisition_dev/verify_settlement_chain.py','tools/i3_history_nonperiodic_support_dev/phase_contract.py',
    'tools/i3_internal_dev_ledger.py','tools/i3_internal_eleven_dev_ledger.py','tools/i3_internal_thirteen_dev_ledger.py','tools/i3_internal_fourteen_dev_ledger.py','tools/i3_internal_fifteen_dev_ledger.py','tools/i3_internal_sixteen_dev_ledger.py','tools/i3_internal_seventeen_dev_ledger.py','tools/i3_internal_eighteen_dev_ledger.py','docs/research/studies/i3-native-personal-temporal-masked-dev-20261231/READOUT_METHOD.md')
def pins():
    root=Path(__file__).resolve().parents[2]
    return {p:h((root/p).read_bytes()) for p in PINS}
