"""Generate prospective plan from exact already-qualified engine source only."""
import platform
from i3.runtime.provenance import source_snapshot
from tools.i3_private_transition_dev.plan import spec_from_unit
from .design import design
from .contract import *


def build_plan(prereg_base_commit):
    need(hx(DESIGN_SHA),'design not yet bound; no plan construction')
    need(type(SOURCE_LOCK) is dict and hx(prereg_base_commit,H40) and prereg_base_commit!='0'*40,'prereg base commit')
    s=source_snapshot()
    need(s['git_head']==SOURCE_LOCK['source_commit'] and s['sha256']==SOURCE_LOCK['source_sha256']
         and len(s['files'])==SOURCE_LOCK['engine_files'] and s['working_tree_dirty'] is False
         and exact({'implementation':platform.python_implementation(),'version':platform.python_version()},PYTHON),
         'exact clean source or Python differs')
    draft=design()
    need(draft['status']=='DESIGN_ONLY_NO_SOURCE_CI_OR_RESERVATION' and len(coordinate_set(draft['units']))==COORD_COUNT,'draft shape')
    for u in draft['units']:spec_from_unit(u)
    p={'schema':DOMAIN,'protocol':PROTOCOL,'scope':'INTERNAL_DEV_ONLY_PROSPECTIVE_NO_SCIENTIFIC_ADMISSION',
       'source_lock':SOURCE_LOCK,'prereg_base_commit':prereg_base_commit,'python':PYTHON,
       'horizon':HORIZON,'units':draft['units'],'design_sha256':h(canon(draft)+b'\n'),
       'maximum_lives':UNIT_COUNT,'maximum_motor_ticks':MAX_TICKS,'paired_seed_count':PAIR_COUNT,
       'distinct_numeric_coordinates':COORD_COUNT,'prior_completed_studies':PRIOR,'prior_stopped_reservations':STOPS,
       'max_original_bytes_per_unit':16*1024*1024,'max_gzip_bytes_per_unit':2*1024*1024,
       'custody':{'claim_ref':CLAIM_REF,'originals_ref':ORIGINALS_REF,'one_shot':True,'retry':False,'external_independence':False},
       'gate':GATE,'disposition':'PREREGISTRATION_ONLY_NOT_CONSUMED','scientific_verdict':'NOT_ISSUED'}
    check_plan(p);return p

def validate_plan_shape(p):
    need(exact(p,build_plan(p['prereg_base_commit'])),'prospective plan not reproduced')

if __name__=='__main__':
    import sys
    print(canon(build_plan(sys.argv[1])).decode())
