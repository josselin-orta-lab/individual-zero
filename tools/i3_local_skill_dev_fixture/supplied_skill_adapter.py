"""Isolated adapter from exact supplied masked feedback step to local skill.

The existing engine-free step verifier checks supplied snapshots, query and
work receipts, not an actual native body debit/manifest. A separate exact
cold chain must authenticate those for any future prospective evaluation.
No actual traces are read, no native Life/World, no fee or policy activation.
"""
from dataclasses import dataclass
from fractions import Fraction as F
import hashlib,json
from i3.runtime.personal_perceptual_feedback_memory_witness import verify_step
from i3.runtime.personal_feedback_memory_witness import initial,origin,state as native_state
from .settled_skill import State,check,issue,tick,settle,witness,need
def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
@dataclass(frozen=True)
class Adapter:
    local:State=State(clock=0)
    native_after_sha:str=digest(initial())
def advance(s,t,feedback,storage,query,refresh,total_work,relative_position):
    need(type(s) is Adapter,'exact local adapter')
    check(s.local);need(type(t) is int and t==s.local.clock+1,'contiguous supplied ticks')
    need(digest(feedback['before'])==s.native_after_sha,'native feedback snapshot continuity')
    before=native_state(feedback['before'])
    debts={tuple(d) for b in before['buckets'] if b is not None for d in b[1]}
    need(all((p.issue,p.target,p.p.numerator,p.p.denominator) in debts for p in s.local.pending),'local outstanding occurrence absent from native bucket')
    origin(storage)  # independently verifies paid stamp receipt shape even if no due bucket
    verified=verify_step(feedback,storage,query,refresh,total_work,t,relative_position)
    need(verified['scope']=='FIXTURE_ONLY','unexpected verification scope')
    proc=feedback['process'];reg=feedback['register'];local=s.local
    due=[p for p in local.pending if p.target==t];need(len(due)<=1,'one selected forecast per target')
    older=tuple(p.token for p in local.pending if p.target<t);need(not older,'local due chronology')
    disposition='NO_SELECTED_TARGET_DUE';chosen=None
    if due:
        p=due[0]
        scores=[] if proc is None or proc['status']!='DEBT_PROCESSED_MASKED' else proc['settled']
        matched=[z for z in scores if z[:4]==[p.issue,p.target,p.p.numerator,p.p.denominator]]
        need(len(matched)<=1,'duplicate selected settlement')
        if matched:
            y=matched[0];need(y[1]==t and storage['status']=='STAMP_STORED' and storage['visible_bit'] is y[4],'personal paid target occurrence')
            local=settle(local,t,p.token,y[4],True)
            disposition='SELECTED_PERSONAL_PAID_TARGET_SETTLED';chosen=p.token
        else:
            local=tick(local,t,(p.token,));disposition='SELECTED_TARGET_DUE_NO_PERSONAL_SCORE:'+('NOT_RUN' if proc is None else proc['status'])
    else:local=tick(local,t)
    selection='NO_PAID_REGISTRATION'
    if reg is not None and reg['status']=='PERCEPTUAL_DEBT_STORED_MASKED':
        i,target,pn,pd=reg['debt'];need(i==t and target>t,'exact registration chronology')
        if any(p.target==target for p in local.pending):selection='DUPLICATE_TARGET_IGNORED_EARLIEST_SELECTED'
        else:
            local=issue(local,t,f'{i}:{target}',target,F(pn,pd),True);selection='EARLIEST_PAID_TARGET_SELECTED'
    nxt=Adapter(local,digest(feedback['after_decision']))
    return nxt,{'scope':'SUPPLIED_FEEDBACK_FIXTURE_ONLY_NEXT_TICK_NOT_NATIVE_FUNDING_OR_ACTIVATION','tick':t,'selected_settlement':disposition,'chosen_token':chosen,'registration':selection,'native_settled_count':verified['settled'],'local_pending':len(local.pending),'local_recent':len(local.recent),'next_tick_witness':witness(local)}
