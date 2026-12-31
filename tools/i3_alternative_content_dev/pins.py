"""Transport byte pins; read-only, no native imports."""
from pathlib import Path
from tools.i3_history_nonperiodic_support_dev.phase_contract import h
NEW=('__init__.py','schedule.py','design.py','prior.py','contract.py','plan.py','prepare_claim.py','pins.py','transport.py',
     'verify.py','inventory.py','selection_boundary.py','scan_payload.py','scan_history.py')
OLD=('__init__.py','plan.py','transport.py','contract.py','prior.py','native_cold.py','pair_cold.py','verify.py','design.py','prepare_claim.py')
PINS=tuple('tools/i3_alternative_content_dev/'+n for n in NEW)+tuple('tools/i3_private_transition_dev/'+n for n in OLD)+(
    'tools/i3_optional_acquisition_dev/verify_native_transition_consumer.py','tools/i3_optional_acquisition_dev/verify_gate.py',
    'tools/i3_optional_acquisition_dev/verify_settlement_chain.py','tools/i3_history_nonperiodic_support_dev/phase_contract.py',
    'tools/i3_internal_dev_ledger.py','tools/i3_internal_eleven_dev_ledger.py','tools/i3_internal_thirteen_dev_ledger.py')
def pins():
    root=Path(__file__).resolve().parents[2]
    return {p:h((root/p).read_bytes()) for p in PINS}
