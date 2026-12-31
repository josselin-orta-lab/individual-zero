"""Isolated masked DEV personal feedback memory; not admitted to Life.
Existing paid marginal estimates generate short-lived prediction debts for
the personal origin only. A score is stored only for a paid direct-origin
stamp at the exact local due pulse. None is missing, never a dry default.
Provisional model-block prices; no claim of adaptive or native cost benefit.
"""
from dataclasses import asdict,dataclass,field
from fractions import Fraction
from .body import CognitiveBudget,CognitiveWork

CAPACITY=8
ELIGIBILITY=CognitiveWork(memory_items=1)
WRITE_APPRAISAL=CognitiveWork(cycles=1,memory_items=8)
WRITE=CognitiveWork(cycles=2,memory_items=7)

def need(x,msg):
    if not x:raise ValueError(msg)
def bucket_work(n):
    need(type(n) is int and 1<=n<=CAPACITY,'exact due bucket count')
    return CognitiveWork(cycles=1+3*n,memory_items=18*n)
def paid_read(budget,reader):
    allowance=(budget.body,budget.laws,budget.work,budget.remaining);value=reader()
    need((budget.body,budget.laws,budget.work,budget.remaining)==allowance,'paid reader changed allowance')
    return value
def local_tick(budget,read_pulse):
    p=paid_read(budget,read_pulse);need(type(p) is int and p>=0,'local somatic pulse')
    return p+1
def receipt(status,before,budget,**values):
    return {'status':status,'work_before':asdict(before),'work_after':asdict(budget.work),**values}
def work_delta(a,b):
    keys=('cycles','simulated_steps','memory_items','replays')
    need(type(a) is dict and type(b) is dict and set(a)==set(b)==set(keys) and all(type(z[k]) is int and z[k]>=0 for z in (a,b) for k in keys),'work receipt shape')
    d=tuple(b[k]-a[k] for k in keys);need(all(x>=0 for x in d),'negative work')
    return d
def within(w,prior):
    need(all(w[k]<=getattr(prior,k) for k in ('cycles','simulated_steps','memory_items','replays')),'old receipt exceeds pre-feedback allowance')
def measured_debt(q,tick,prior):
    need(type(q) is dict and set(q)=={'status','work_before','work_after','baseline_p','used_p','raw_receipt'} and q['status']=='MEASURED','paid marginal query')
    need(work_delta(q['work_before'],q['work_after'])==(12,0,13,0) and q['used_p']==q['baseline_p'],'paid masked query work/content')
    within(q['work_after'],prior);r=q['raw_receipt']
    need(type(r) is dict and set(r)=={'elapsed_gap','planned_moves','arrival_gap','support','wet','empirical_p','beta11_p','slots_inspected'},'marginal receipt')
    n,w,m,e=r['support'],r['wet'],r['planned_moves'],r['elapsed_gap']
    need(all(type(v) is int for v in (n,w,m,e)) and 1<=n<=8 and 0<=w<=n and 1<=m<=4096 and e>=1 and r['arrival_gap']==e+m and r['slots_inspected']==8,'query roster')
    if n<2:
        need(r['empirical_p'] is None and r['beta11_p'] is None,'insufficient support claimed probability')
        return None
    p=Fraction(w+1,n+2);need(r['beta11_p']==float(p) and r['empirical_p']==w/n,'funded marginal arithmetic')
    return (tick,tick+m,p.numerator,p.denominator)
def paid_bit(s,prior):
    need(type(s) is dict and set(s)=={'status','visible_bit','work_before','work_after'},'origin storage receipt')
    delta=work_delta(s['work_before'],s['work_after']);within(s['work_after'],prior)
    bit=s['visible_bit'];status=s['status']
    if status=='STAMP_STORED':
        need(type(bit) is bool and delta==(1,0,5,0),'paid directly perceived origin bit')
        return bit
    need(delta==(0,0,0,0),'non-storage charged stamp')
    need((status=='STAMP_UNFUNDED' and type(bit) is bool) or (status in ('NO_VISIBLE_OBSERVATION','NO_PROCESSING_BUDGET') and bit is None),'missing storage status')
    return None

@dataclass
class PersonalFeedbackMemory:
    _buckets:list=field(default_factory=lambda:[None]*CAPACITY,init=False,repr=False)
    _count:int=field(default=0,init=False,repr=False)
    _scores:list=field(default_factory=lambda:[None]*CAPACITY,init=False,repr=False)
    _cursor:int=field(default=0,init=False,repr=False)
    def observer_snapshot(self):
        """Detached read-only observer state, never consumed by a decision."""
        return {'buckets':[None if x is None else [x[0],[list(d) for d in x[1]]] for x in self._buckets],
                'pending_count':self._count,'scores':[None if x is None else list(x) for x in self._scores],
                'score_cursor':self._cursor}
    def process_due(self,budget,read_pulse,read_storage):
        need(type(budget) is CognitiveBudget and callable(read_pulse) and callable(read_storage),'budget and local readers')
        before=budget.work
        if not budget.try_spend(ELIGIBILITY):return receipt('PROCESS_APPRAISAL_UNFUNDED',before,budget)
        tick=local_tick(budget,read_pulse);index=tick%CAPACITY;b=self._buckets[index]
        if b is None or b[0]>tick:return receipt('NO_DUE_DEBT_APPRAISAL_PAID',before,budget,tick=tick)
        deadline,debts=b;n=len(debts)
        if not budget.try_spend(bucket_work(n)):return receipt('PROCESS_UNFUNDED_APPRAISAL_PAID',before,budget,tick=tick,deadline=deadline,count=n)
        # Storage is read only after the due-bucket block is paid, and never
        # on late expiration. The origin is the same fixed personal origin
        # the previous paid marginal mechanism observes.
        bit=paid_bit(paid_read(budget,read_storage),before) if deadline==tick else None
        expired=missing=0;settled=[]
        for d in debts:
            issue,target,pn,pd=d;need(target==deadline and issue<tick,'due debt identity')
            if deadline<tick:expired+=1
            elif bit is None:missing+=1
            else:
                loss=(Fraction(pn,pd)-int(bit))**2
                f=(issue,target,pn,pd,bit,loss.numerator,loss.denominator)
                self._scores[self._cursor]=f;self._cursor=(self._cursor+1)%CAPACITY;settled.append(list(f))
        self._buckets[index]=None;self._count-=n
        return receipt('DEBT_PROCESSED_MASKED',before,budget,tick=tick,deadline=deadline,count=n,expired=expired,missing=missing,settled=settled)
    def register_query(self,budget,status,read_pulse,read_query):
        need(type(budget) is CognitiveBudget and type(status) is str and callable(read_pulse) and callable(read_query),'budget and local readers')
        before=budget.work
        if status!='MEASURED':return receipt('NO_MEASURED_QUERY',before,budget)
        if not budget.try_spend(WRITE_APPRAISAL):return receipt('WRITE_APPRAISAL_UNFUNDED',before,budget)
        if self._count==CAPACITY:return receipt('PENDING_FULL_APPRAISAL_PAID',before,budget)
        tick=local_tick(budget,read_pulse);d=measured_debt(paid_read(budget,read_query),tick,before)
        if d is None:return receipt('INSUFFICIENT_SUPPORT_APPRAISAL_PAID',before,budget,tick=tick)
        target=d[1]
        if target-tick>CAPACITY:return receipt('OFFSET_OUTSIDE_BUCKET_BOUND_APPRAISAL_PAID',before,budget,tick=tick,target=target)
        index=target%CAPACITY;b=self._buckets[index]
        if b is not None and b[0]!=target:return receipt('OCCUPIED_OTHER_DEADLINE_APPRAISAL_PAID',before,budget,tick=tick,target=target)
        if not budget.try_spend(WRITE):return receipt('WRITE_UNFUNDED_APPRAISAL_PAID',before,budget,tick=tick,target=target)
        if b is None:self._buckets[index]=(target,[d])
        else:b[1].append(d)
        self._count+=1
        return receipt('DEBT_STORED_MASKED',before,budget,debt=list(d))
