"""Detached paid personal perception-epoch state; not a native policy or clock.

Uses the existing native fixed measurement helper for a typed age read. The
separate optional_gate fixture is NOT invoked (no double billing). The public
consumer gets neither absolute motor/world time nor detached profiler data.
Callback/control receipts are trusted engineering objects, not a sandbox.
"""
from dataclasses import dataclass,asdict
from i3.modules.body import CognitiveBudget,CognitiveWork,debit_cognition,E,V
from i3.modules.cognitive_optional import offer_fixed_measurement,OptionalStatus
from tools.i3_optional_acquisition_dev.optional_gate import Prior,work_add,state,need

REFRESH_MEMORY=CognitiveWork(memory_items=2)  # epoch service + origin-stamp service
AGE_APPRAISAL=CognitiveWork(cycles=1)  # exact existing native helper price
AGE_READ=CognitiveWork(cycles=1,memory_items=2)  # declared new typed read fixture
FIELDS=('cycles','simulated_steps','memory_items','replays')

@dataclass(frozen=True,slots=True)
class OriginObservation:
    """Result of the already paid PERSONAL perception/map service only."""
    visible:bool
    known:bool
    bit:bool|None
    def __post_init__(self):
        need(type(self.visible) is bool and type(self.known) is bool,'invalid visibility/known descriptor')
        need((self.visible and self.known and type(self.bit) is bool) or (not self.visible and self.bit is None),'nonvisible cannot provide a new bit')

@dataclass(frozen=True,slots=True)
class AgeReading:
    paid_perception_epochs:int
    last_retained_bit:bool
    def __post_init__(self):
        need(type(self.paid_perception_epochs) is int and self.paid_perception_epochs>0 and type(self.last_retained_bit) is bool,'invalid private age')

class RefreshFault(RuntimeError):pass

class PaidOriginMemory:
    """One trusted fixture life, private clock counts successfully paid refreshes.

    No external tick parameter; unpaid processing leaves clock/stamp unchanged.
    Base and two private memory services are charged atomically BEFORE the
    supplier. A failed paid refresh stops this fixture; partial perception
    cannot be treated as a successful clock tick. The two memory service items
    correspond to advancing epoch and rewriting/checking the origin stamp on
    every admitted refresh, including maintaining the old stamp when invisible.
    """
    def __init__(self):
        self._epoch=0;self._stamp=None;self._active=None;self._fault=False;self._closed=False;self._events=[]
    def _open(self):need(not self._fault and not self._closed,'private fixture stopped or closed')
    def _record(self,kind,status,budget,before,**fields):
        self._events.append({'sequence':len(self._events)+1,'kind':kind,'status':status,'before':before,'after':state(budget),'laws':budget.laws.as_dict(),**fields})
    def refresh(self,budget,base_work,perceive):
        self._open();need(type(budget) is CognitiveBudget and type(base_work) is CognitiveWork and budget.work==CognitiveWork() and base_work.cycles==3 and base_work.memory_items>0 and base_work.simulated_steps==base_work.replays==0 and callable(perceive),'fresh native-shaped base allowance required')
        # A previous decision token is no longer valid, even if next refresh
        # fails funding. Token bookkeeping is not personal memory state.
        self._active=None;total=work_add(base_work,REFRESH_MEMORY);before=state(budget)
        if not budget.try_spend(total):
            need(state(budget)==before,'unfunded refresh altered allowance');self._record('refresh','REFRESH_UNFUNDED',budget,before,base_work=asdict(base_work),source_entered=False,observation=None);return {'status':'REFRESH_UNFUNDED','token':None}
        paid=state(budget);laws=budget.laws.as_dict()
        try:
            observation=perceive()
            need(type(observation) is OriginObservation and state(budget)==paid and budget.laws.as_dict()==laws,'paid perception context differs')
            need(observation.visible or observation.known==(self._stamp is not None),'known-origin provenance differs')
            epoch=self._epoch+1
            # Both priced memory operations actually execute on admission.
            stamp=(epoch,observation.bit) if observation.visible else self._stamp
            self._epoch=epoch;self._stamp=stamp
        except BaseException as exc:
            self._fault=True;self._record('refresh','STOP_PAID_REFRESH_FAULT',budget,before,base_work=asdict(base_work),source_entered=True,observation=None);raise RefreshFault('paid refresh invalid or incomplete; no continuation') from exc
        token=object();self._active=(token,budget,observation.visible,observation.known,paid,laws);self._record('refresh','REFRESH_PAID',budget,before,base_work=asdict(base_work),source_entered=True,observation=asdict(observation));return {'status':'REFRESH_PAID','token':token}
    def offer_age(self,token,budget,prior,*,reachable,mode):
        self._open();need(type(prior) is Prior and type(reachable) is bool and mode in ('visible','masked'),'invalid paid age descriptor')
        need(self._active is not None and token is self._active[0] and budget is self._active[1],'stale, duplicate or foreign refresh token')
        _,_,visible,known,paid,laws=self._active;self._active=None
        # Existing legitimate cumulative work (e.g. route service) is allowed.
        # Verify exact original body/laws plus cumulative allowance identity;
        # no independent age/bit read is used to establish eligibility.
        start=state(budget);desc={'visible':visible,'known':known,'reachable':reachable,'prior':asdict(prior),'mode':mode}
        try:
            need(start['starting_body']==paid['starting_body'] and budget.laws.as_dict()==laws and all(start['cumulative_work'][k]>=paid['cumulative_work'][k] for k in FIELDS),'allowance drift before optional age')
            remaining,_=debit_cognition(budget.body,budget.laws,budget.work);need(tuple(remaining)==tuple(budget.remaining),'allowance projection differs')
        except BaseException as exc:
            self._fault=True;self._record('age','STOP_PRE_AGE_CONTEXT_DRIFT',budget,start,descriptor=desc,source_entered=False,raw_paid_age=None,consumer_value=None);raise RefreshFault('private age context drift; no continuation') from exc
        if visible or not known or not reachable:
            self._record('age','AGE_OUT_OF_SCOPE',budget,start,descriptor=desc,source_entered=False,raw_paid_age=None,consumer_value=None);return {'status':'AGE_OUT_OF_SCOPE','value':None}
        work_before=budget.work;called=0;raw=None
        def request(rem,price):
            need(budget.work==work_add(work_before,AGE_APPRAISAL),'native helper appraisal not yet paid')
            er,vi=price;cost=er/rem[E]+vi/rem[V] if rem[E]>0 and rem[V]>0 else None
            value=(1.-abs(2.*prior.probability-1.))*prior.urgency
            return cost is not None and value>cost
        def measure():
            nonlocal called,raw
            need(called==0 and budget.work==work_add(work_add(work_before,AGE_APPRAISAL),AGE_READ) and budget.laws.as_dict()==laws,'native helper purchase not paid exactly once')
            called+=1;stamp=self._stamp;need(stamp is not None,'known origin without paid stamp');raw=AgeReading(self._epoch-stamp[0],stamp[1]);return raw
        try:
            result=offer_fixed_measurement(budget,AGE_READ,request=request,measure=measure)
            if result.status is OptionalStatus.MEASURED:need(called==1 and result.value==raw,'paid measured input differs')
            else:need(called==0 and result.value is None,'unfunded/declined leaked age')
        except BaseException as exc:
            self._fault=True;self._record('age','STOP_PAID_AGE_FAULT',budget,start,descriptor=desc,source_entered=bool(called),raw_paid_age=None,consumer_value=None);raise RefreshFault('optional typed age fault; no continuation') from exc
        delivered=result.value if mode=='visible' else None;status=result.status.name
        self._record('age',status,budget,start,descriptor=desc,source_entered=bool(called),raw_paid_age=asdict(raw) if raw is not None else None,consumer_value=asdict(delivered) if delivered is not None else None);return {'status':status,'value':delivered}
    def close_audit(self):
        """Detached terminal fixture audit, deliberately not a decision input."""
        need(not self._closed,'audit already closed');self._closed=True;self._active=None
        return {'scope':'DETACHED_ALLOWANCE_AND_PRIVATE_PAID_EPOCH_FIXTURE_ONLY','status':'STOP_FAULT' if self._fault else 'CLOSED','events':self._events.copy(),'world_settlement':'NOT_ESTABLISHED','native_life':'NOT_RUN','scientific_verdict':'NOT_ISSUED'}
