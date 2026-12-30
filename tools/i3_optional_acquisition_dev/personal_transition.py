"""Detached bounded personal observed-transition mechanism; not native policy.

Only already paid directly retained bit pairs and subjective gaps are eligible.
No external time, future label, World truth, observer state or automatic fit.
A matching gap estimate concerns a future PERSONAL observation at that gap,
not current hidden presence or an arbitrary later return. Caller provenance
and actual World settlement remain unestablished in this isolated fixture.
"""
from dataclasses import dataclass,asdict
from i3.modules.body import CognitiveBudget,CognitiveWork,E,V
from i3.modules.cognitive_optional import offer_fixed_measurement,OptionalStatus
from tools.i3_optional_acquisition_dev.optional_gate import Prior,work_add,state,need
CAPACITY=8;MIN_SUPPORT=2
STORE=CognitiveWork(cycles=1,memory_items=4)  # three fields and ring cursor
APPRAISAL=CognitiveWork(cycles=1)
SCAN=CognitiveWork(cycles=1,memory_items=2+3*CAPACITY)  # actual query pair + scan all slots

@dataclass(frozen=True,slots=True)
class Transition:
    paid_epoch_gap:int
    previous_retained_bit:bool
    current_retained_bit:bool
    def __post_init__(self):need(type(self.paid_epoch_gap) is int and self.paid_epoch_gap>0 and type(self.previous_retained_bit) is bool and type(self.current_retained_bit) is bool,'invalid personal transition')

@dataclass(frozen=True,slots=True)
class GapQuery:
    paid_epoch_gap:int
    previous_retained_bit:bool
    def __post_init__(self):need(type(self.paid_epoch_gap) is int and self.paid_epoch_gap>0 and type(self.previous_retained_bit) is bool,'invalid subjective gap query')

class PaidTransitionTable:
    def __init__(self):
        self._slots=[(0,False,False)]*CAPACITY;self._cursor=0;self._claimed=set();self._events=[];self._fault=False;self._closed=False
    def _open(self):need(not self._fault and not self._closed,'transition fixture closed or faulted')
    def _claim(self,token,seen):
        # Trusted fixture-only opaque control token, not a feature or paid
        # memory cell; it never enters the estimate. No external clock.
        need(type(token) is object and token not in seen,'duplicate or foreign occurrence');seen.add(token)
    def _event(self,kind,status,budget,before,**fields):self._events.append({'sequence':len(self._events)+1,'kind':kind,'status':status,'before':before,'after':state(budget),'laws':budget.laws.as_dict(),**fields})
    def record(self,token,budget,*,direct_paid_visible,previous_paid_stamp,source):
        self._open();need(type(budget) is CognitiveBudget and type(direct_paid_visible) is bool and type(previous_paid_stamp) is bool and callable(source),'invalid paid storage descriptor');self._claim(token,self._claimed);before=state(budget);desc={'direct_paid_visible':direct_paid_visible,'previous_paid_stamp':previous_paid_stamp}
        if not (direct_paid_visible and previous_paid_stamp):self._event('record','STORE_OUT_OF_SCOPE',budget,before,descriptor=desc,source_entered=False,transition=None);return 'STORE_OUT_OF_SCOPE'
        if not budget.try_spend(STORE):need(state(budget)==before,'unfunded storage changed allowance');self._event('record','STORE_UNFUNDED',budget,before,descriptor=desc,source_entered=False,transition=None);return 'STORE_UNFUNDED'
        paid=state(budget);laws=budget.laws.as_dict()
        try:
            row=source();need(type(row) is Transition and state(budget)==paid and budget.laws.as_dict()==laws,'paid transition source differs')
            self._slots[self._cursor]=(row.paid_epoch_gap,row.previous_retained_bit,row.current_retained_bit);self._cursor=(self._cursor+1)%CAPACITY
        except BaseException:
            self._fault=True;self._event('record','STOP_PAID_STORE_FAULT',budget,before,descriptor=desc,source_entered=True,transition=None);raise
        self._event('record','STORED',budget,before,descriptor=desc,source_entered=True,transition=asdict(row));return 'STORED'
    def estimate(self,token,budget,prior,*,eligible,mode,query_source):
        self._open();need(type(budget) is CognitiveBudget and type(prior) is Prior and type(eligible) is bool and mode in ('visible','masked') and callable(query_source),'invalid estimate descriptor');self._claim(token,self._claimed);before=state(budget);desc={'eligible':eligible,'prior':asdict(prior),'mode':mode};entered=False;raw=None
        if not eligible:self._event('estimate','ESTIMATE_OUT_OF_SCOPE',budget,before,descriptor=desc,source_entered=False,raw=None,consumer_value=None);return {'status':'ESTIMATE_OUT_OF_SCOPE','value':None}
        work_before=budget.work;laws=budget.laws.as_dict()
        def request(rem,price):
            need(budget.work==work_add(work_before,APPRAISAL),'unpaid appraisal');en,vi=price;relative=en/rem[E]+vi/rem[V] if rem[E]>0 and rem[V]>0 else None;value=(1.-abs(2.*prior.probability-1.))*prior.urgency;return relative is not None and value>relative
        def measure():
            nonlocal entered,raw
            need(not entered and budget.work==work_add(work_add(work_before,APPRAISAL),SCAN) and budget.laws.as_dict()==laws,'unpaid or duplicate gap read');entered=True;paid=state(budget);q=query_source();need(type(q) is GapQuery and state(budget)==paid and budget.laws.as_dict()==laws,'paid query source differs')
            support=wet=0;scanned=0
            # Every one of the fixed 8 slots is actually inspected after pay.
            for gap,previous,current in self._slots:
                # All three fields are read even for the explicit empty slot
                # sentinel (gap=0), so the declared fixed scan is real.
                scanned+=1;match=(gap,previous)==(q.paid_epoch_gap,q.previous_retained_bit);support+=int(match);wet+=int(match and current)
            need(scanned==CAPACITY,'fixed scan differs');raw={'target':'PERSONALLY_RETAINED_NEXT_OBSERVATION_AT_EXACT_PAID_GAP','query':asdict(q),'support_count':support,'wet_count':wet,'probability':wet/support if support>=MIN_SUPPORT else None,'support_status':'SUPPORTED_EMPIRICAL_FRACTION' if support>=MIN_SUPPORT else 'INSUFFICIENT_PERSONAL_MATCHES','slots_inspected':scanned};return raw.copy()
        try:
            result=offer_fixed_measurement(budget,SCAN,request=request,measure=measure);need((result.status is OptionalStatus.MEASURED)==entered and (result.value==raw if entered else result.value is None),'paid read disposition differs')
        except BaseException:
            self._fault=True;self._event('estimate','STOP_PAID_ESTIMATE_FAULT',budget,before,descriptor=desc,source_entered=entered,raw=None,consumer_value=None);raise
        from copy import deepcopy
        delivery=deepcopy(result.value) if mode=='visible' else None;self._event('estimate',result.status.name,budget,before,descriptor=desc,source_entered=entered,raw=raw,consumer_value=delivery);return {'status':result.status.name,'value':deepcopy(delivery)}
    def close_audit(self):
        need(not self._closed,'transition fixture already closed');self._closed=True
        from copy import deepcopy
        return {'schema':'i3-personal-observed-transition-fixture/v1','status':'STOP_FAULT' if self._fault else 'CLOSED','events':deepcopy(self._events),'capacity':CAPACITY,'minimum_support':MIN_SUPPORT,'world_settlement':'NOT_ESTABLISHED','native_life':'NOT_RUN','scientific_verdict':'NOT_ISSUED'}
