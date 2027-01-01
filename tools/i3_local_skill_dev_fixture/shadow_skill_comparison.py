"""Supplied synthetic shadow comparison of local-skill witness and native p.

Fixed analyst fallback 0.5 when the pre-tick witness is not favorable. It
does not propose a native fallback, price, or activation. No candidate
score, label, world phase or future observation feeds the witness. The
witness tracks the native already-issued probabilities, not its own shadow
substitution. Missing/terminal targets are never scored.
"""
from fractions import Fraction as F
from dataclasses import dataclass
from .settled_skill import witness,need
from .supplied_skill_adapter import Adapter,advance
FAVORABLE='RECENT_LOCAL_SCORE_BETTER_NOT_PERMISSION_TO_ACTIVATE'
@dataclass(frozen=True)
class Entry:
    token:str
    issue:int
    target:int
    native:F
    shadow:F
    pre_tick_witness:str
@dataclass(frozen=True)
class Shadow:
    adapter:Adapter=Adapter()
    pending:tuple=()
def step(s,t,feedback,storage,query,refresh,total_work,relative_position):
    need(type(s) is Shadow and type(s.pending) is tuple,'shadow state')
    need(type(s.adapter) is Adapter and len(s.pending)<=8 and all(type(p) is Entry for p in s.pending),'bounded typed shadow entries')
    q={p.token:p for p in s.adapter.local.pending}
    need(len({p.token for p in s.pending})==len(s.pending) and {p.token for p in s.pending}==set(q),'shadow pending identity')
    for p in s.pending:
        n=q[p.token]
        need((p.issue,p.target,p.native)==(n.issue,n.target,n.p) and type(p.native) is F and type(p.shadow) is F and p.pre_tick_witness in (FAVORABLE,'INSUFFICIENT_PERSONALLY_SETTLED_DISTINCT_TARGETS_REFUSE','NO_RECENT_LOCAL_SKILL_VS_CONSTANT_REFUSE') and p.shadow==(p.native if p.pre_tick_witness==FAVORABLE else F(1,2)),'shadow entry bound to fixed prior rule')
    prior_gate=witness(s.adapter.local)
    ns,v=advance(s.adapter,t,feedback,storage,query,refresh,total_work,relative_position)
    due=[p for p in s.pending if p.target==t];need(len(due)<=1,'distinct shadow target')
    outcomes=[]
    if due:
        p=due[0]
        if v['selected_settlement']=='SELECTED_PERSONAL_PAID_TARGET_SETTLED':
            need(v['chosen_token']==p.token,'selected shadow token')
            proc=feedback['process'];scores=[x for x in proc['settled'] if x[0]==p.issue and x[1]==p.target]
            need(len(scores)==1,'exact selected score')
            label=scores[0][4];need(type(label) is bool,'personal Boolean')
            nl=(p.native-int(label))**2;sl=(p.shadow-int(label))**2
            need(nl==F(scores[0][5],scores[0][6]),'native score identity')
            outcomes.append({'token':p.token,'target':p.target,'status':'PERSONAL_PAID_TARGET_SETTLED','pre_tick_witness':p.pre_tick_witness,'native_probability':str(p.native),'shadow_probability':str(p.shadow),'actual_paid_bit':label,'native_loss':str(nl),'shadow_loss':str(sl),'constant_loss':'1/4'})
        else:
            need(v['selected_settlement'].startswith('SELECTED_TARGET_DUE_NO_PERSONAL_SCORE:'),'explicit missing')
            outcomes.append({'token':p.token,'target':p.target,'status':v['selected_settlement'],'pre_tick_witness':p.pre_tick_witness,'native_probability':str(p.native),'shadow_probability':str(p.shadow),'actual_paid_bit':None,'native_loss':None,'shadow_loss':None,'constant_loss':None})
    pending=tuple(p for p in s.pending if p.target>t);registration=None
    if v['registration']=='EARLIEST_PAID_TARGET_SELECTED':
        r=feedback['register'];i,target,pn,pd=r['debt'];native=F(pn,pd)
        p=Entry(f'{i}:{target}',i,target,native,native if prior_gate==FAVORABLE else F(1,2),prior_gate)
        pending+=(p,);registration={'token':p.token,'issue':i,'target':target,'pre_tick_witness':prior_gate,'native_probability':str(p.native),'shadow_probability':str(p.shadow),'shadow_status':'NATIVE_P' if prior_gate==FAVORABLE else 'ANALYST_CONSTANT_ON_REFUSAL'}
    need({p.token for p in pending}=={p.token for p in ns.local.pending},'shadow/local next pending')
    return Shadow(ns,pending),{'scope':'SUPPLIED_SYNTHETIC_SHADOW_NOT_NATIVE_POLICY','tick':t,'registration':registration,'outcomes':outcomes,'native_fixture':v}
