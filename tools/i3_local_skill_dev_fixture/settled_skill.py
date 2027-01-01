"""Synthetic local self-error witness for a previously issued paid query.

No native motor, history or cohort labels, fees, or external/environment
bits. Requires a separate exact paid receipt transport before any use.
One occurrence per target, bounded queue and recent score window. Negative
local skill is a refusal witness, not a proof of change or of adaptivity.
"""
from dataclasses import dataclass
from fractions import Fraction as F
MAX_PENDING=8
RECENT=4
MAX_TICK=2**31-1
@dataclass(frozen=True)
class Prediction:
    token:str
    issue:int
    target:int
    p:F
@dataclass(frozen=True)
class State:
    clock:int=-1
    pending:tuple=()
    recent:tuple=()
def need(x,msg):
    if not x:raise ValueError(msg)
def check(s):
    need(type(s) is State and type(s.clock) is int and -1<=s.clock<=MAX_TICK,'clock')
    need(type(s.pending) is tuple and len(s.pending)<=MAX_PENDING and type(s.recent) is tuple and len(s.recent)<=RECENT,'bounded roster')
    tokens=set();targets=set();last=-1
    for p in s.pending:
        need(type(p) is Prediction and type(p.token) is str and 0<len(p.token)<=64 and type(p.issue) is int and type(p.target) is int and 0<=p.issue<=s.clock<p.target<=MAX_TICK and type(p.p) is F and 0<=p.p<=1 and p.issue>=last and p.token==f'{p.issue}:{p.target}' and p.token not in tokens and p.target not in targets,'pending identity')
        last=p.issue;tokens.add(p.token);targets.add(p.target)
    need(all(type(v) is F and F(-1,4)<=v<=F(3,4) for v in s.recent),'exact relative Brier loss')
    return s
def tick(s,t,missing=()):
    check(s);need(type(t) is int and s.clock<t<=MAX_TICK,'strict time')
    # Caller must report each expired/missing receipt distinctly. Expiration
    # never becomes a label or loss. No pending target survives the clock.
    due=tuple(p.token for p in s.pending if p.target<=t)
    need(type(missing) is tuple and missing==due,'exact explicitly reported missing occurrence roster')
    return State(t,tuple(p for p in s.pending if p.target>t),s.recent)
def issue(s,t,token,target,p,paid):
    check(s);need(type(t) is int and type(target) is int and s.clock<=t<target<=MAX_TICK and paid is True,'pre-target issue and actual payment required')
    ns=tick(s,t) if t>s.clock else s
    need(token==f'{t}:{target}','canonical exact occurrence token')
    need(len(ns.pending)<MAX_PENDING and all(x.target!=target and x.token!=token for x in ns.pending),'unique pending target/token')
    return check(State(t,ns.pending+(Prediction(token,t,target,p),),ns.recent))
def settle(s,t,token,bit,paid,missing=()):
    check(s);need(type(t) is int and s.clock<t<=MAX_TICK and type(bit) is bool and paid is True,'actual future personal settlement required')
    hit=[p for p in s.pending if p.target==t and p.token==token];need(len(hit)==1,'exact pending occurrence/target')
    due=tuple(p.token for p in s.pending if p.target<t)
    need(type(missing) is tuple and missing==due,'exact older missing occurrence roster')
    e=(hit[0].p-int(bit))**2-F(1,4)
    return check(State(t,tuple(p for p in s.pending if p.target>t),(s.recent+(e,))[-RECENT:]))
def witness(s):
    check(s)
    if len(s.recent)<RECENT:return 'INSUFFICIENT_PERSONALLY_SETTLED_DISTINCT_TARGETS_REFUSE'
    if sum(s.recent,F(0))>=0:return 'NO_RECENT_LOCAL_SKILL_VS_CONSTANT_REFUSE'
    return 'RECENT_LOCAL_SCORE_BETTER_NOT_PERMISSION_TO_ACTIVATE'
