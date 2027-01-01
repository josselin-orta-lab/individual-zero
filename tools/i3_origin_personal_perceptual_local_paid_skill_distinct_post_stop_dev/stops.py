"""Four independently consumed and stopped internal DEV allocations."""
from pathlib import Path
from tools.i3_origin_personal_perceptual_local_paid_skill_dev import stops as past, stopped_prior as S
from tools.i3_history_nonperiodic_support_dev.phase_contract import need,h
from tools import i3_internal_dev_ledger as L
ROOT=Path(__file__).resolve().parents[2]
FOURTH=S.registry(ROOT/S.HERE/'STOP_REGISTRY.json')
REPORT_RAW=L.read(ROOT/S.HERE/'COHORT_LEDGER.json')
need(h(REPORT_RAW)=='88a2ea85c32c4d4a8b991e85c67333531d75d8672b52dd52bf8f8f5b045d95cc','four-stop report pin')
REPORT=L.strict(REPORT_RAW)
need(REPORT['known_consumed_coordinates']==8784 and REPORT['stopped_coordinates']==2240 and len(REPORT['stopped_reservations'])==4,'four-stop report identity')
STOPS=past.STOPS+[FOURTH]
FOURTH_STUDY=S.STUDY
def summary(s):
    if s==FOURTH:
        row=REPORT['stopped_reservations'][3]
        need(row['claim_commit']==s['claim_commit'] and row['stop_commit']==s['stop_commit'] and row['consumed_coordinates']==1600 and row['native_lives']==row['motor_ticks']==0 and row['runner_exit_code'] is None,'fourth stop identity')
        return row
    return past.summary(s)
def refs():
    return {k:v for s in STOPS for k,v in ((s['claim_ref'],s['claim_commit']),(s['stop_ref'],s['stop_commit']))}
def verify_fourth(read,seen):return S.verify(read,seen,FOURTH)
def local_fourth(root):return S.local_stop(root)
need([summary(s) for s in STOPS]==REPORT['stopped_reservations'],'exact stop summaries')
