"""Candidate detached DEV optional-read protocol, not native Mind integration.

Uses the exact native CognitiveBudget and pure debit arithmetic. Appraisal
formula is deliberately a provisional synthetic contract (not claimed native
value, learning, pricing or scientific evidence). No World, motor, or policy.
A callback can be invoked only after verified paid request. This is a trusted
single-process contract, not a sandbox against malicious callback/consumer.
"""
from dataclasses import dataclass,asdict
from math import isfinite
from i3.modules.body import CognitiveBudget,CognitiveWork,CognitiveFundingError,cognitive_cost,debit_cognition,E,V

FIELDS=('cycles','simulated_steps','memory_items','replays')
APPRAISAL=CognitiveWork(cycles=1,memory_items=2)
ACQUISITION=CognitiveWork(cycles=2,memory_items=4)

def need(ok,msg):
    if not ok:raise ValueError(msg)

def finite_unit(x):return type(x) in (float,int) and isfinite(x) and 0<=x<=1

def work_add(a,b):return CognitiveWork(*(getattr(a,k)+getattr(b,k) for k in FIELDS))

def state(b):
    return {'starting_body':list(b.body),'remaining_body':list(b.remaining),'cumulative_work':asdict(b.work)}

@dataclass(frozen=True,slots=True)
class Offer:
    """Only pre-result metadata, fixed channel/reachability, no value."""
    channel_declared:bool
    reachable:bool
    def __post_init__(self):need(type(self.channel_declared) is bool and type(self.reachable) is bool,'invalid pre-result descriptor')

@dataclass(frozen=True,slots=True)
class Prior:
    """Known personal prior, not the optional measurement or derived aggregate."""
    probability:float
    urgency:float
    def __post_init__(self):need(finite_unit(self.probability) and finite_unit(self.urgency),'invalid prior')

class OptionalReadGate:
    def __init__(self,budget,offer,prior,mode,event_sink=None):
        need(type(budget) is CognitiveBudget and type(offer) is Offer and type(prior) is Prior and mode in ('visible','masked'),'invalid fixture gate')
        need(all(cost>0 for w in (APPRAISAL,ACQUISITION) for cost in cognitive_cost(budget.laws,w)),'positive declared energy and vigilance prices required')
        self._budget=budget; self._offer=offer;self._prior=prior;self._mode=mode;self._entered=False;self._finished=False;self._events=[];self._record=None;self._sink=event_sink;need(event_sink is None or callable(event_sink),'event sink must be callable')
    def _record_event(self,name,**extra):
        event={'sequence':len(self._events)+1,'event':name,'ledger':state(self._budget),**extra}
        if self._sink is not None:self._sink(event) # persist before corresponding following action
        self._events.append(event)
    def _finish(self,status,delivery=None,raw=None):
        self._record_event('TERMINAL',status=status)
        self._record={'schema':'i3-optional-acquisition-detached-dev/v1','status':status,'mode':self._mode,'body_laws':self._budget.laws.as_dict(),'pre_result_offer':asdict(self._offer),'known_prior':asdict(self._prior),'events':self._events,'raw_read_value':raw,'consumer_value':delivery,'classification':'ALLOWANCE_CONTRACT_FIXTURE_NOT_WORLD_SETTLEMENT','scientific_verdict':'NOT_ISSUED','policy_integration':'NOT_IMPLEMENTED'};self._finished=True
        # Never pass the audit/raw read into the simulated consumer's interface.
        return {'status':status,'consumer_value':delivery}
    def audit(self):
        need(self._finished,'audit is available only after terminal');import copy;return copy.deepcopy(self._record)
    def run(self,source):
        need(not self._entered and callable(source),'one shot, valid source callback required');self._entered=True
        b=self._budget;self._record_event('DESCRIPTOR_VERIFIED',channel_declared=self._offer.channel_declared,reachable=self._offer.reachable)
        if not (self._offer.channel_declared and self._offer.reachable):return self._finish('OUT_OF_SCOPE_NO_APPRAISAL')
        before=state(b);self._record_event('APPRAISAL_REQUEST',work=asdict(APPRAISAL))
        if not b.try_spend(APPRAISAL):
            need(state(b)==before,'failed appraisal altered allowance');return self._finish('APPRAISAL_UNFUNDED')
        self._record_event('APPRAISAL_PAID',work=asdict(APPRAISAL))
        # Compute value only AFTER the appraisal work is paid. Formula and
        # weights are illustrative; no access to the result/supplier here.
        e,v=cognitive_cost(b.laws,ACQUISITION)
        possible=True
        try: projected,_=debit_cognition(b.body,b.laws,work_add(b.work,ACQUISITION))
        except CognitiveFundingError:possible=False;projected=None
        # Pure feasibility check on cumulative bill, never a speculative spend.
        cost=(e/b.remaining[E]+v/b.remaining[V]) if b.remaining[E]>0 and b.remaining[V]>0 else None
        value=(1.-abs(2.*self._prior.probability-1.))*self._prior.urgency
        want=cost is not None and value>cost
        self._record_event('APPRAISAL_RESULT',expected_value=value,relative_cost=cost,wants_result=want,acquisition_affordable=possible,projected_remaining=list(projected) if projected is not None else None)
        if not possible:return self._finish('ACQUISITION_UNFUNDED_AFTER_PAID_APPRAISAL')
        if not want:return self._finish('AFFORDABLE_DECLINED_WITHOUT_READ')
        self._record_event('ACQUISITION_REQUEST',work=asdict(ACQUISITION))
        if not b.try_spend(ACQUISITION):
            return self._finish('STOP_BUDGET_DRIFT_NO_READ')
        need(tuple(b.remaining)==projected,'paid purchase differs from pure feasibility')
        self._record_event('ACQUISITION_PAID',work=asdict(ACQUISITION))
        # Exact callback boundary; subsequent failures never refund, rearm or read again.
        paid_state=state(b);self._record_event('SOURCE_READ_ENTERED')
        try:raw=source()
        except Exception as exc:
            self._record_event('SOURCE_READ_FAILED',error_type=type(exc).__name__);return self._finish('STOP_PAID_READ_FAILED_NO_RETRY')
        if state(b)!=paid_state:
            self._record_event('SOURCE_MUTATED_ALLOWANCE');return self._finish('STOP_PAID_READ_MUTATED_ALLOWANCE')
        if not finite_unit(raw):
            self._record_event('SOURCE_RESULT_INVALID');return self._finish('STOP_PAID_READ_INVALID_NO_RETRY')
        self._record_event('SOURCE_READ_COMPLETE')
        delivered=raw if self._mode=='visible' else None
        self._record_event('DELIVERY',mode=self._mode,consumer_value=delivered)
        return self._finish('PAID_RESULT_VISIBLE' if self._mode=='visible' else 'PAID_RESULT_MASKED',delivered,raw)
