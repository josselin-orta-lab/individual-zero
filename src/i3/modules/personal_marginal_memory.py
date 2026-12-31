"""Isolated DEV marginal estimate over paid personal observation stamps.

No native life registration, policy use, future stock or world clock. This is a
new candidate, not an inexpensive retrofit of the frozen temporal cohort.
The posterior mean uses a fixed symmetric Beta(1,1) prior; not fitted to data.
"""
from dataclasses import dataclass
from math import isfinite
from .body import CognitiveBudget,CognitiveWork,E,V
from .cognitive_optional import offer_fixed_measurement,OptionalStatus
from .personal_temporal_memory import PersonalTemporalMemory,CAPACITY,MIN_SUPPORT,APPRAISAL_WORK,add,need

# One funded plan/clock block, eight fixed slot reads, two count normalizations.
# Eight bit reads, three local route/clock metadata items, two count fields.
MARGINAL_SCAN_WORK=CognitiveWork(cycles=CAPACITY+3,memory_items=CAPACITY+5)

@dataclass(frozen=True,slots=True)
class MarginalEstimate:
    elapsed_gap:int
    planned_moves:int
    arrival_gap:int
    support:int
    wet:int
    empirical_p:float|None
    beta11_p:float|None
    slots_inspected:int=CAPACITY

@dataclass(frozen=True,slots=True)
class MarginalMeasurement:
    status:OptionalStatus
    raw_receipt:MarginalEstimate|None
    baseline_p:float
    used_p:float

class PersonalMarginalMemory(PersonalTemporalMemory):
    """The paid eight-stamp store/pulse is unchanged; only measurement differs."""
    def measure_masked(self,budget:CognitiveBudget,baseline_p:float,urgency:float,read_funded_plan_moves):
        need(type(budget) is CognitiveBudget and type(baseline_p) in (float,int) and isfinite(baseline_p) and 0<=baseline_p<=1 and type(urgency) in (float,int) and isfinite(urgency) and urgency>=0 and callable(read_funded_plan_moves),'invalid appraisal input')
        before=budget.work;entered=False
        def request(rem,price):
            need(budget.work==add(before,APPRAISAL_WORK),'appraisal unpaid')
            e,v=price;relative=e/rem[E]+v/rem[V] if rem[E]>0 and rem[V]>0 else None
            return relative is not None and (1.-abs(2.*baseline_p-1.))*urgency>relative
        def measure():
            nonlocal entered
            need(not entered and budget.work==add(add(before,APPRAISAL_WORK),MARGINAL_SCAN_WORK),'marginal scan unpaid or repeated')
            entered=True
            pulse=self._pulse;latest=self._latest;cursor=self._cursor;history=tuple(self._slots)
            paid_state=(budget.body,budget.laws,budget.work,budget.remaining)
            moves=read_funded_plan_moves()
            need((budget.body,budget.laws,budget.work,budget.remaining)==paid_state and (self._pulse,self._latest,self._cursor,tuple(self._slots))==(pulse,latest,cursor,history),'funded plan reader changed allowance or memory')
            need(type(moves) is int and 1<=moves<=4096 and latest is not None and pulse>latest,'unseen past observation and exact positive funded route required')
            support=wet=inspected=0
            # No historical pair or initial-bit filter; scan every paid slot.
            for stamp in history:
                inspected+=1
                if stamp is None:continue
                need(type(stamp[1]) is bool,'invalid paid observation bit')
                support+=1;wet+=int(stamp[1])
            need(inspected==CAPACITY and 1<=support<=CAPACITY,'fixed marginal slot roster differs')
            raw=wet/support if support>=MIN_SUPPORT else None
            posterior=(wet+1)/(support+2) if support>=MIN_SUPPORT else None
            gap=pulse-latest
            return MarginalEstimate(gap,moves,gap+moves,support,wet,raw,posterior,inspected)
        result=offer_fixed_measurement(budget,MARGINAL_SCAN_WORK,request=request,measure=measure)
        need((result.status is OptionalStatus.MEASURED) is entered,'measurement disposition differs')
        return MarginalMeasurement(result.status,result.value,baseline_p,baseline_p)
