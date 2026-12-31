"""Opt-in DEV temporal observation memory component; not a runtime policy.

A local body pulse advances only after a separately settled physiological turn.
No external time, world tick, unseen cell, future stock or native motor authority
is accepted. Observation storage and the fixed pair scan are explicitly paid.
This component is deliberately NOT wired into reference Mind or life runner.
"""
from dataclasses import dataclass,field
from math import isfinite
from .body import CognitiveBudget,CognitiveWork,E,V
from .cognitive_optional import offer_fixed_measurement,OptionalStatus

CAPACITY=8
PAIR_COMPARISONS=CAPACITY*(CAPACITY-1)//2
MIN_SUPPORT=2
# One storage block covers a local pulse read, timestamp/bit write and ring update.
STAMP_WORK=CognitiveWork(cycles=1,memory_items=5)
# Fixed upper bound: a plan-offset appraisal/read block and 28 pair comparisons;
# one materialization of eight two-field slots, plus clock/cursor/plan offset.
SCAN_WORK=CognitiveWork(cycles=1+PAIR_COMPARISONS,memory_items=2*CAPACITY+3)
APPRAISAL_WORK=CognitiveWork(cycles=1)

def need(ok,msg):
    if not ok:raise ValueError(msg)

def add(a,b):return CognitiveWork(*(getattr(a,k)+getattr(b,k) for k in ('cycles','simulated_steps','memory_items','replays')))

@dataclass(frozen=True,slots=True)
class TemporalEstimate:
    elapsed_gap:int
    planned_moves:int
    arrival_gap:int
    previous_bit:bool
    support:int
    wet:int
    probability:float|None
    pairs_inspected:int=PAIR_COMPARISONS

@dataclass(frozen=True,slots=True)
class TemporalMeasurement:
    status:OptionalStatus
    # The test component is masked; neither the estimate nor future information
    # may affect action selection. The returned estimate is a DEV receipt only.
    raw_receipt:TemporalEstimate|None
    baseline_p:float
    used_p:float

@dataclass
class PersonalTemporalMemory:
    """Fixed eight paid visible stamps, one local somatic pulse per settled turn.

    Future integration MUST bind pulse advancement to native settlement with
    an exact receipt and verify it occurs even when processing is unfunded.
    Caller ownership of that event is not proven by this isolated component.
    """
    _pulse:int=field(default=0,init=False,repr=False)
    _slots:list=field(default_factory=lambda:[None]*CAPACITY,init=False,repr=False)
    _cursor:int=field(default=0,init=False,repr=False)
    _latest:int|None=field(default=None,init=False,repr=False)

    def after_body_settlement(self):
        """Advance this individual's candidate somatic pulse, not a World tick."""
        self._pulse+=1

    def store_visible(self,budget:CognitiveBudget,bit:bool):
        """Caller has already paid for direct perception. Pay before new storage.

        Missing/unseen observations must not call this method; false is a real
        perceived dry bit, never an unknown default. Unfunded storage makes no
        change, including no clock read or update to the latest observation.
        """
        need(type(budget) is CognitiveBudget and type(bit) is bool,'native budget and observed boolean required')
        if not budget.try_spend(STAMP_WORK):return 'STAMP_UNFUNDED'
        pulse=self._pulse
        need(self._latest is None or pulse>self._latest,'duplicate or nonmonotone paid observation')
        self._slots[self._cursor]=(pulse,bit)
        self._cursor=(self._cursor+1)%CAPACITY
        self._latest=pulse
        return 'STAMP_STORED'

    def measure_masked(self,budget:CognitiveBudget,baseline_p:float,urgency:float,read_funded_plan_moves):
        """Pay before taking the internal clock, history or funded plan offset.

        Eligibility (a known but currently unseen origin and already funded
        target plan) belongs to a future guarded runtime. No lookup of future
        stock or predicted future paid epoch. An unsupported estimate is None.
        """
        need(type(budget) is CognitiveBudget and type(baseline_p) in (float,int) and isfinite(baseline_p) and 0<=baseline_p<=1 and type(urgency) in (float,int) and isfinite(urgency) and urgency>=0 and callable(read_funded_plan_moves),'invalid appraisal input')
        before=budget.work;entered=False
        def request(rem,price):
            need(budget.work==add(before,APPRAISAL_WORK),'appraisal unpaid')
            e,v=price;relative=e/rem[E]+v/rem[V] if rem[E]>0 and rem[V]>0 else None
            return relative is not None and (1.-abs(2.*baseline_p-1.))*urgency>relative
        def measure():
            nonlocal entered
            need(not entered and budget.work==add(add(before,APPRAISAL_WORK),SCAN_WORK),'pair scan unpaid or repeated')
            entered=True
            # Only this paid block reads the pulse, slot data and plan offset.
            pulse=self._pulse;latest=self._latest;cursor=self._cursor;history=tuple(self._slots)
            paid_state=(budget.body,budget.laws,budget.work,budget.remaining)
            moves=read_funded_plan_moves()
            need((budget.body,budget.laws,budget.work,budget.remaining)==paid_state and (self._pulse,self._latest,self._cursor,tuple(self._slots))==(pulse,latest,cursor,history),'funded plan reader changed allowance or memory')
            need(type(moves) is int and 1<=moves<=4096 and latest is not None and pulse>latest,'unseen past observation and exact positive funded route required')
            gap=pulse-latest;target=gap+moves
            # Slot order is circular; chronological order derives from local
            # stored pulse values, not from externally supplied timestamps.
            last=[x for x in history if x is not None and x[0]==latest]
            need(len(last)==1,'latest stored stamp is missing or ambiguous')
            bit=last[0][1];support=wet=count=0
            for i in range(CAPACITY):
                for j in range(i+1,CAPACITY):
                    count+=1;a,b=history[i],history[j]
                    if a is None or b is None:continue
                    if a[0]>b[0]:a,b=b,a
                    need(a[0]<b[0]<=latest and type(a[1]) is bool and type(b[1]) is bool,'invalid paid stamp history')
                    matched=b[0]-a[0]==target and a[1] is bit
                    support+=int(matched);wet+=int(matched and b[1])
            need(count==PAIR_COMPARISONS,'fixed pair scan roster differs')
            return TemporalEstimate(gap,moves,target,bit,support,wet,wet/support if support>=MIN_SUPPORT else None)
        result=offer_fixed_measurement(budget,SCAN_WORK,request=request,measure=measure)
        need((result.status is OptionalStatus.MEASURED) is entered,'measurement disposition differs')
        return TemporalMeasurement(result.status,result.value,baseline_p,baseline_p)
