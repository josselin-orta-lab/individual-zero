"""Local detached candidate: bounded retention of previously paid lag-two edges.
No native engine, policy, environment rate, live payment, or output labels.
An estimate is not a permission to calculate; native funding is untested.
"""
from dataclasses import dataclass
from fractions import Fraction
from .retention_counter import Counter,check,counts_without_latest_source,need
@dataclass(frozen=True)
class Estimate:
    source_tick:int
    disjoint_edges:int
    agreeing_edges:int
    wet_probability:Fraction|None
    status:str

def estimate(s:Counter,source_tick:int)->Estimate:
    check(s)
    need(type(source_tick) is int and s.latest is not None and source_tick==s.latest,'exact latest paid source required')
    prior,agree=counts_without_latest_source(s,source_tick)
    if prior<2:return Estimate(source_tick,prior,agree,None,'INSUFFICIENT_PRIOR_PAID_DISJOINT_EDGES')
    stamp=(s.even,s.odd)[source_tick%2]
    need(stamp is not None and stamp.t==source_tick and type(stamp.wet) is bool,'paid source identity')
    q=Fraction(agree+1,prior+2)
    return Estimate(source_tick,prior,agree,q if stamp.wet else 1-q,'DETACHED_FIXED_ADD_ONE_ESTIMATE')
