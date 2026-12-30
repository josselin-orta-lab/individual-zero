"""Generate exact prospective plan only from verified source and fixed design.

No native World or Mind constructed here. The runtime lock is supplied by the
reviewer after the exact source PR and CI are confirmed. Publication and an
atomic consumed marker are separate.
"""
import platform,json,sys
from i3.runtime.provenance import source_snapshot,world_snapshot
from i3.modules.world import WorldSpec,WaterSource,FoodPatch
from i3.modules.body import BodyLaws
from .design import design,DOMAIN,HORIZON
from .prior import PRIOR
from .native_cold import PROTOCOL,hx,H40,H64,exact
from tools.i3_history_nonperiodic_support_dev.phase_contract import canon,h,need,digest
from .contract import STUDY,CLAIM_REF,ORIGINALS_REF,SOURCE_SHA,ENGINE_FILES,PYTHON,assigned,coordinate_set
def spec_from_unit(unit):
    w=unit['world']
    # Preserve exact effect and event order; no schedule is regenerated from
    # later observations. No World is constructed.
    s=WorldSpec(w['name'],w['width'],w['height'],tuple(w['spawn']),tuple(w['body']),
                water={tuple(pos):WaterSource(**value) for pos,value in w['water']},
                food={tuple(pos):FoodPatch(**value) for pos,value in w['food']},
                token_effects={key:tuple(value) for key,value in w['token_effects']},
                changes=tuple((t,kind,tuple(key),value) for t,kind,key,value in w['changes']),
                laws=BodyLaws(**w['laws']))
    need(exact(world_snapshot(s),w) and digest(w)==unit['world_sha256'],'world reconstruction differs')
    return s
def build_plan(source_lock):
    need(type(source_lock) is dict and set(source_lock)=={'source_commit','source_sha256','engine_files','ci_head','ci_run','ci_tree'} and hx(source_lock['source_commit'],H40) and hx(source_lock['ci_head'],H40) and hx(source_lock['ci_tree'],H40) and type(source_lock['ci_run']) is int and source_lock['ci_run']>0 and source_lock['source_sha256']==SOURCE_SHA and source_lock['engine_files']==ENGINE_FILES,'source lock differs from reviewed source proposal')
    s=source_snapshot()
    need(s['git_head']==source_lock['source_commit'] and s['sha256']==SOURCE_SHA and len(s['files'])==ENGINE_FILES and s['working_tree_dirty'] is False and {'implementation':platform.python_implementation(),'version':platform.python_version()}==PYTHON,'exact clean source or Python differs')
    draft=design();need(draft['status']=='DESIGN_ONLY_NO_SOURCE_CI_OR_RESERVATION' and draft['horizon']==HORIZON and len(coordinate_set(draft['units']))==80,'fixed design differs')
    for u in draft['units']:spec_from_unit(u)
    return {'schema':DOMAIN,'protocol':PROTOCOL,'scope':'INTERNAL_DEV_ONLY_PROSPECTIVE_NO_SCIENTIFIC_ADMISSION',
            'source_lock':source_lock,'python':PYTHON,'horizon':HORIZON,'units':draft['units'],'design_sha256':h(canon(draft)+b'\n'),
            'maximum_lives':32,'maximum_motor_ticks':1536,'paired_seed_count':16,'distinct_numeric_coordinates':80,
            'prior_completed_studies':PRIOR,'max_original_bytes_per_unit':16*1024*1024,'max_gzip_bytes_per_unit':2*1024*1024,
            'custody':{'claim_ref':CLAIM_REF,'originals_ref':ORIGINALS_REF,'one_shot':True,'retry':False,'external_independence':False},
            'gate':draft['gate'],'disposition':'PREREGISTRATION_ONLY_NOT_CONSUMED','scientific_verdict':'NOT_ISSUED'}
def validate_plan_shape(p):
    # Stdlib cold entry has a separate shape/roster validator. This function
    # additionally regenerates the fixed design when exact source available.
    need(exact(p,build_plan(p['source_lock'])),'fixed prospective plan not reproduced')
if __name__=='__main__':
    lock=json.loads(open(sys.argv[1]).read());print(canon(build_plan(lock)).decode())
