"""Detached validation of a chronological prefix of exact paid stamp receipts.
An observer check, not an engine memory implementation or proof of funding.
No external labels, schedules, forecasts, future rows or decisions accepted.
The full cold verifier must separately establish trace and receipt provenance.
"""
from dataclasses import dataclass
from .retention_counter import Counter,append_paid,need,check
from .retention_estimator import estimate
KEYS=('cycles','simulated_steps','memory_items','replays')
CAPACITY=8
@dataclass(frozen=True)
class Prefix:
    next_pulse:int=0
    cursor:int=0
    slots:tuple=(None,)*CAPACITY
    count:Counter=Counter()

def delta(a,b):
    need(type(a) is dict and type(b) is dict and set(a)==set(b)==set(KEYS) and all(type(z[k]) is int and z[k]>=0 for z in (a,b) for k in KEYS),'work receipt shape')
    d=tuple(b[k]-a[k] for k in KEYS);need(all(x>=0 for x in d),'negative work');return d

def consume(s,pulse,storage,snapshot):
    need(type(s) is Prefix and type(pulse) is int and pulse==s.next_pulse and type(s.slots) is tuple and len(s.slots)==CAPACITY and type(s.cursor) is int and 0<=s.cursor<CAPACITY,'exact chronological prefix')
    check(s.count)
    need(type(storage) is dict and set(storage)=={'status','visible_bit','work_before','work_after'},'storage receipt identity')
    d=delta(storage['work_before'],storage['work_after']);status=storage['status'];bit=storage['visible_bit'];slots=list(s.slots);cur=s.cursor;counter=s.count
    if status=='STAMP_STORED':
        need(type(bit) is bool and d==(1,0,5,0),'actual paid origin stamp');counter=append_paid(counter,pulse,bit,True);slots[cur]=(pulse,bit);cur=(cur+1)%CAPACITY
    else:
        need(d==(0,0,0,0),'unstored stamp charged')
        need((status=='STAMP_UNFUNDED' and type(bit) is bool) or (status in ('NO_VISIBLE_OBSERVATION','NO_PROCESSING_BUDGET') and bit is None),'missing storage disposition')
    need(type(snapshot) is dict and set(snapshot)=={'pulse','latest','cursor','slots'} and type(snapshot['pulse']) is int and type(snapshot['cursor']) is int and type(snapshot['slots']) is list and len(snapshot['slots'])==CAPACITY,'snapshot shape')
    need(snapshot['latest'] is None or type(snapshot['latest']) is int,'latest shape')
    need(all(x is None or (type(x) is list and len(x)==2 and type(x[0]) is int and type(x[1]) is bool) for x in snapshot['slots']),'slot shape')
    expected={'pulse':pulse,'latest':counter.latest,'cursor':cur,'slots':[None if x is None else list(x) for x in slots]}
    need(snapshot==expected,'snapshot disagrees with chronological paid prefix')
    return Prefix(pulse+1,cur,tuple(slots),counter)

def query(s,source_tick,issue_pulse,gap):
    need(type(s) is Prefix and type(issue_pulse) is int and s.next_pulse==issue_pulse+1 and type(source_tick) is int and source_tick==s.count.latest and source_tick<issue_pulse and type(gap) is int and gap==2,'exact unseen source and nominal gap-two query')
    return estimate(s.count,source_tick)
