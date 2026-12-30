"""Identity-bound single-process fixture transport around the optional gate.

No World, Mind, policy registration, global reservation or external signature.
Receipt hashes detect local byte substitutions under the expected externally
provided fixture context. A malicious writer can reconstruct its own record;
this is not independently attested native evidence or a security sandbox.
"""
from dataclasses import dataclass,asdict
from hashlib import sha256
import json,re,threading,os
from tools.i3_optional_acquisition_dev.optional_gate import OptionalReadGate,Offer,Prior,APPRAISAL,ACQUISITION,work_add,state,need
from tools.i3_optional_acquisition_dev.verify_gate import verify

HEX=re.compile(r'[a-f0-9]{64}\Z');LABEL=re.compile(r'[A-Za-z0-9_.\-/]{1,128}\Z')
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def digest(x):return sha256(canon(x)).hexdigest()

@dataclass(frozen=True,slots=True)
class Occurrence:
    allocation_sha256:str
    manifest_sha256:str
    arm_id:str
    decision_tick:int
    channel:str
    previous_observation_tick:int
    def __post_init__(self):
        need(type(self.allocation_sha256) is str and HEX.fullmatch(self.allocation_sha256) and type(self.manifest_sha256) is str and HEX.fullmatch(self.manifest_sha256),'invalid fixture identities')
        need(type(self.arm_id) is str and LABEL.fullmatch(self.arm_id) and self.channel=='PERSONAL_RETURN_INFORMATION_CANDIDATE','invalid channel/arm identifier')
        need(type(self.decision_tick) is int and type(self.previous_observation_tick) is int and 1<=self.previous_observation_tick<self.decision_tick,'prior observation must precede decision')
    def key(self):
        # Do not let a caller change prior observation or delivery mode to
        # acquire a second time for the same actual occurrence.
        return (self.allocation_sha256,self.manifest_sha256,self.arm_id,self.decision_tick,self.channel)

class Claims:
    """One trusted-process reservation ledger; separate object is not proof of global authority."""
    def __init__(self):self._used=set();self._pid=os.getpid();self._lock=threading.Lock()
    def claim(self,occ):
        need(type(occ) is Occurrence and os.getpid()==self._pid,'foreign claims process')
        with self._lock:
            k=occ.key();need(k not in self._used,'duplicate optional acquisition occurrence');self._used.add(k)

class SourceContextDrift(ValueError):pass

class BoundGate:
    def __init__(self,claims,occ,budget,offer,prior,mode):
        need(type(claims) is Claims and type(occ) is Occurrence,'trusted occurrence claims required');self._claims=claims;self._occ=occ;self._budget=budget;self._offer=offer;self._prior=prior;self._mode=mode;self._gate=OptionalReadGate(budget,offer,prior,mode);self._finished=False;self._envelope=None
        # Source context is setup-time bound, including actual starting allowance.
        self._start=state(budget);self._law=budget.laws.as_dict();self._initial_work=budget.work
        self._contract={'occurrence':asdict(occ),'starting_ledger':self._start,'starting_laws':self._law,'offer':asdict(offer),'prior':asdict(prior),'mode':mode,'scope':'DETACHED_SYNTHETIC_OCCURRENCE_NO_NATIVE_ALLOCATION'}
    def run(self,source):
        need(not self._finished and callable(source),'one shot');self._claims.claim(self._occ)
        # A change between binding and execution burns the fixture permit and
        # never enters the original gate or supplier.
        if state(self._budget)!=self._start or self._budget.laws.as_dict()!=self._law:
            self._finished=True;self._envelope={'schema':'i3-optional-read-occurrence-bounded/v2','context':self._contract,'context_sha256':digest(self._contract),'status':'STOP_PRE_ENTRY_CONTEXT_DRIFT','gate_audit':None,'event_chain':[],'consumer':{'status':'STOP_PRE_ENTRY_CONTEXT_DRIFT','consumer_value':None},'ending_laws':self._budget.laws.as_dict(),'ending_ledger':state(self._budget)};self._envelope['seal_sha256']=digest(self._envelope);return self._envelope['consumer'].copy()
        b=self._budget;expected=work_add(self._initial_work,work_add(APPRAISAL,ACQUISITION))
        def read():
            if b.work!=expected or b.laws.as_dict()!=self._law:raise SourceContextDrift('before actual source entry')
            raw=source()
            if b.laws.as_dict()!=self._law:raise SourceContextDrift('after actual source entry')
            return raw
        public=self._gate.run(read);a=self._gate.audit();ended_laws=b.laws.as_dict();ended=state(b)
        # Never hand a fabricated or inconsistent receipt to the consumer.
        status='BOUND_FIXTURE_VERIFIED'
        try:need(ended_laws==self._law,'law drift');verify(a)
        except (ValueError,TypeError,KeyError):status='STOP_CONTEXT_OR_AUDIT_DRIFT';public={'status':status,'consumer_value':None}
        context_hash=digest(self._contract);head=context_hash;chain=[]
        for e in a['events']:
            item={'previous':head,'event_sha256':digest(e),'sequence':e['sequence']};head=digest(item);chain.append(item|{'head':head})
        envelope={'schema':'i3-optional-read-occurrence-bounded/v2','context':self._contract,'context_sha256':context_hash,'status':status,'gate_audit':a,'event_chain':chain,'consumer':public,'ending_laws':ended_laws,'ending_ledger':ended};envelope['seal_sha256']=digest(envelope);self._envelope=envelope;self._finished=True;return public.copy()
    def audit(self):
        need(self._finished,'audit not terminal');return json.loads(canon(self._envelope))
