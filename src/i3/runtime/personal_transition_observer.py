"""Observer-only private transition settlement chain; never passed to Mind."""
from collections import deque
from dataclasses import is_dataclass,asdict
from random import Random
from i3.modules.mind import EffectsModel
from i3.runtime.provenance import digest,canonical,world_snapshot

def snapshot(m):
    return {'epoch':m._personal_epoch,'stamp':list(m._origin_stamp) if m._origin_stamp is not None else None,'slots':[list(x) for x in m._transition_slots],'cursor':m._transition_cursor}

def ordered(value):
    """Preserve insertion order and types that may alter native iteration."""
    if type(value) is dict:return {'dict':[[ordered(k),ordered(v)] for k,v in value.items()]}
    if type(value) is tuple:return {'tuple':[ordered(v) for v in value]}
    if type(value) is list:return {'list':[ordered(v) for v in value]}
    if type(value) is deque:return {'deque':[ordered(v) for v in value],'maxlen':value.maxlen}
    if type(value) is Random:return {'random_state':ordered(value.getstate())}
    if type(value) is EffectsModel:return {'effects':ordered(value.stats)}
    if is_dataclass(value):return {'dataclass':type(value).__name__,'values':ordered(asdict(value))}
    if value is None or type(value) in (str,int,float,bool):return value
    raise RuntimeError('unrecognized native state type; cannot assert parity')

def state_digest(m,w):
    # The only declared treatment flag is excluded. No World state or digest
    # crosses into Mind. Scratch observer records can differ after application
    # and are not behavioral state; all other current Mind attributes included.
    omit={'dev_mode','_observer_competition','_observer_first_forecast'}
    mind={k:v for k,v in vars(m).items() if k not in omit}
    world={k:getattr(w,k) for k in ('t','body','pos','inventory','water','food','effects','dead','laws')}
    world['spec']=world_snapshot(w.spec)
    return digest({'mind':ordered(mind),'world':ordered(world)})

class SettlementChain:
    def __init__(self,manifest_id,admission_receipt):
        self.context={'manifest_id':manifest_id,'admission_receipt_sha256':digest(admission_receipt)}
        self.context_sha=digest(self.context);self.head=self.context_sha;self.rows=[];self.pending=None;self.pre=None
    def before_decision(self,m,world,capture):
        if self.pre is not None or self.pending is not None:raise RuntimeError('unsettled previous private decision')
        pre=state_digest(m,world)
        if self.rows and self.rows[-1]['post_native_state_sha256']!=pre:raise RuntimeError('native state changed between settled steps')
        self.pre={'pre_native_state_sha256':pre,'capture_sha256':digest(capture)}
    def after_decision(self,m,info):
        if self.pre is None or self.pending is not None:raise RuntimeError('private decision without pre-state')
        self.pending=(snapshot(m),digest(info))
    def after_settlement(self,m,world,info,t,native_step_head):
        if self.pre is None or self.pending is None or t!=len(self.rows)+1:raise RuntimeError('private receipt chronology')
        state,info_sha=self.pending
        if canonical(state)!=canonical(snapshot(m)) or digest(info)!=info_sha:raise RuntimeError('private cognitive state or receipt changed after decision')
        item={'previous':self.head,'context_sha256':self.context_sha,'t':t,'native_step_head':native_step_head,'info_sha256':info_sha,'private_state_sha256':digest(state),**self.pre,'post_native_state_sha256':state_digest(m,world)}
        self.head=digest(item);self.rows.append(item|{'head':self.head,'private_state':state});self.pending=None;self.pre=None
    def finish(self,native_terminal_head,terminal,steps_lived):
        if self.pending is not None or self.pre is not None or len(self.rows)!=steps_lived:raise RuntimeError('missing final private settlement')
        head=digest({'previous':self.head,'context_sha256':self.context_sha,'native_terminal_head':native_terminal_head,'steps_lived':steps_lived,'terminal':terminal})
        return {'schema':'i3-internal-dev-private-settlement/v1','context':self.context,'rows':self.rows,'head':head,'scope':'INTERNAL_DEV_NO_SCIENTIFIC_VERDICT'}
