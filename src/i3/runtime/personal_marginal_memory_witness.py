"""Detached supplied-event verifier for isolated paid marginal memory fixtures.

No native occurrence/authentication or actual life runtime integration. The
ordinary timestamped storage contract is checked independently of the candidate.
"""
from math import isfinite
from .personal_temporal_memory_witness import validate_step,state,delta,work,digest,need

APPRAISAL=(1,0,0,0);SCAN=(11,0,13,0);ZERO=(0,0,0,0);CAPACITY=8;MIN_SUPPORT=2

def verify_step(before,after_decision,after_settlement,storage,query):
    # Validate exactly the supplied storage and settlement phase, with no own query work.
    blank={'status':'NOT_OFFERED','work_before':storage['work_after'],'work_after':storage['work_after'],'baseline_p':None,'used_p':None,'raw_receipt':None}
    s=validate_step(before,after_decision,after_settlement,storage,blank);b=state(after_decision)
    need(type(query) is dict and set(query)=={'status','work_before','work_after','baseline_p','used_p','raw_receipt'},'marginal query shape')
    status=query['status'];p=query['baseline_p'];r=query['raw_receipt'];bill=delta(query['work_before'],query['work_after'])
    need(all(x<=y for x,y in zip(work(storage['work_after']),work(query['work_before']))),'query predates storage payment')
    if status=='NOT_OFFERED':need(p is None and query['used_p'] is None,'unoffered option cannot claim reference probability')
    else:
        need(storage['status']=='NO_VISIBLE_OBSERVATION' and b['latest'] is not None and b['pulse']>b['latest'],'offered query lacks eligible unseen paid stamp')
        need(type(p) in (float,int) and isfinite(p) and 0<=p<=1 and type(query['used_p']) in (float,int) and query['used_p']==p,'masked probability changed')
    if status=='MEASURED':
        need(bill==tuple(x+y for x,y in zip(APPRAISAL,SCAN)) and type(r) is dict,'marginal measurement not fully paid')
        moves=r.get('planned_moves');need(type(moves) is int and 1<=moves<=4096,'invalid funded offset')
        stamps=[v for v in b['slots'] if v is not None];n=len(stamps);wet=sum(v[1] for v in stamps);gap=b['pulse']-b['latest']
        need(1<=n<=CAPACITY,'marginal history bounds')
        expected={'elapsed_gap':gap,'planned_moves':moves,'arrival_gap':gap+moves,'support':n,'wet':wet,'empirical_p':wet/n if n>=MIN_SUPPORT else None,'beta11_p':(wet+1)/(n+2) if n>=MIN_SUPPORT else None,'slots_inspected':CAPACITY}
        need(digest(r)==digest(expected),'marginal query differs from retained paid stamps')
    else:
        want={'NOT_OFFERED':ZERO,'EVALUATION_UNFUNDED':ZERO,'MEASUREMENT_UNAFFORDABLE':APPRAISAL,'DECLINED_WHILE_AFFORDABLE':APPRAISAL}
        need(status in want and bill==want[status] and r is None,'unpaid query claimed content')
    return {'status':'SYNTHETIC_MARGINAL_STEP_CONTRACT_VERIFIED','stored':s['stored'],'measured':status=='MEASURED','supported':status=='MEASURED' and r['support']>=MIN_SUPPORT,'scope':'FIXTURE_ONLY_NO_NATIVE_SETTLEMENT_AUTHENTICATION'}
