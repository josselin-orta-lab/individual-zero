"""Structural optional consumer preflight, exact reference plan-chunk semantics.

Input is already paid route metadata, never a new BFS, future World, optional
result or result-dependent aggregate. Bounds are necessary, not sufficient;
actual death, budget and option admission can still prevent a consumer.
"""
from i3.modules.body import CognitiveBudget,CognitiveWork,CognitiveFundingError,debit_cognition

def need(ok,msg):
    if not ok:raise ValueError(msg)
FIELDS=('cycles','simulated_steps','memory_items','replays')
def add(*ws):return CognitiveWork(*(sum(getattr(w,k) for w in ws) for k in FIELDS))
def state(b):return (b.body,b.remaining,b.work,b.laws)

def check(budget,*,channel_declared,route_paid,route_steps,target_currently_visible,horizon,appraisal,acquisition):
    need(type(budget) is CognitiveBudget and all(type(x) is bool for x in (channel_declared,route_paid,target_currently_visible)) and type(horizon) is int and horizon>=1 and type(appraisal) is CognitiveWork and type(acquisition) is CognitiveWork,'invalid pre-result descriptor')
    need(route_steps is None or (type(route_steps) is int and route_steps>=0),'invalid route length');before=state(budget)
    def out(status,**kw):
        need(state(budget)==before,'preflight modified allowance');return {'status':status,'source_read':'NOT_RUN','actual_consumer':'NOT_ESTABLISHED','scope':'STRUCTURAL_LOWER_BOUND_ONLY_NO_NATIVE_LIFE',**kw}
    if not channel_declared:return out('CHANNEL_NOT_DECLARED')
    if target_currently_visible:return out('DIRECT_VISIBLE_NOT_OPTIONAL_HISTORICAL_CHANNEL')
    if not route_paid:return out('NO_ALREADY_PAID_ROUTE_EVIDENCE')
    if route_steps is None:return out('NO_KNOWN_PERSONAL_ROUTE')
    d=route_steps;chunks=(d+horizon-1)//horizon
    # The original goto branch uses travel + terminal resource action. It
    # cannot contain the resource read if all horizon chunks are travel.
    if chunks>=horizon:return out('STRUCTURALLY_UNREACHABLE_RESOURCE_READ',route_steps=d,travel_chunks=chunks,horizon=horizon)
    success_min=chunks+1;failure_min=chunks;consumer_min=success_min+failure_min
    # Pure cost lower bound for both branches if reaching the resource step;
    # bootstrap and other already planned work may cost more. No spend here.
    total=add(budget.work,appraisal,acquisition,CognitiveWork(simulated_steps=consumer_min))
    try:rem,_=debit_cognition(budget.body,budget.laws,total)
    except CognitiveFundingError:
        return out('MINIMUM_CONSUMER_WORK_UNAFFORDABLE',route_steps=d,travel_chunks=chunks,horizon=horizon,consumer_min_simulated_steps=consumer_min)
    return out('POTENTIALLY_REACHABLE_AND_MINIMUM_AFFORDABLE',route_steps=d,travel_chunks=chunks,horizon=horizon,consumer_min_simulated_steps=consumer_min,projected_lower_bound_remaining=list(rem))
