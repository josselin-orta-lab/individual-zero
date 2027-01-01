"""All previous and new transport source pins; no historical source change."""
from pathlib import Path
from tools.i3_history_nonperiodic_support_dev.phase_contract import h
from tools.i3_origin_personal_perceptual_local_paid_skill_dev.pins import PINS as PRIOR_PINS
NEW=('__init__.py', 'cohort_readout.py', 'contract.py', 'coordinate_preview.py', 'design.py', 'inventory.py', 'launch_gate.py', 'native_cold.py', 'operator_preclaim.py', 'operator_runner.py', 'pair_cold.py', 'paired_shadow.py', 'pins.py', 'plan.py', 'preclaim_full_transport.py', 'preclaim_source_ci_gate.py', 'prepare_claim.py', 'readout.py', 'reduce_shadow.py', 'ref_read.py', 'scan_history.py', 'scan_payload.py', 'schedule.py', 'schedule_structures.py', 'score_external.py', 'score_personal.py', 'shadow_readout.py', 'stops.py', 'transport.py', 'verify.py', 'water_path.py')
PINS=tuple(dict.fromkeys(PRIOR_PINS+tuple('tools/i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev/'+n for n in NEW)+(
    'tools/i3_origin_personal_perceptual_local_paid_skill_dev/stopped_prior.py',
    'tools/i3_internal_thirty_four_four_stops_dev_ledger.py',
    'docs/research/studies/i3-internal-thirty-four-cohort-four-stops-ledger-20270101/STOP_REGISTRY.json',
    'docs/research/studies/i3-internal-thirty-four-cohort-four-stops-ledger-20270101/COHORT_LEDGER.json',
    'docs/research/studies/i3-internal-thirty-four-cohort-four-stops-ledger-20270101/STOP_CONNECTOR_READBACK.json',
    'tools/i3_pre_reservation_transport_readiness_fixture.py',
    'docs/research/studies/i3-local-paid-skill-distinct-post-stop-review-dev-20270101/STRUCTURE_PREVIEW.json',
    'docs/research/studies/i3-native-personal-perceptual-local-paid-skill-distinct-post-stop-dev-20270101/READOUT_METHOD.md',
)))
def pins():
    root=Path(__file__).resolve().parents[2]
    return {p:h((root/p).read_bytes()) for p in PINS}
