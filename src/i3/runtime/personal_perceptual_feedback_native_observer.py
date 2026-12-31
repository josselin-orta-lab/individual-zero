"""Detached feedback settlement witness draft; no native admission exists.

The runtime, not this observer, advances the local somatic pulse only after a
successful physical body step. Validate exact body occurrence, paid history
and query primitives and full native state continuity. No future stock enters
Mind and no scientific verdict. This is native evidence, not full World replay.
"""
from dataclasses import asdict
from i3.runtime.provenance import digest,canonical
from i3.runtime.personal_transition_observer import state_digest
from i3.runtime.personal_temporal_memory_witness import initial,state,delta,work,hx
from i3.runtime.personal_marginal_memory_witness import verify_step as validate_step
from i3.runtime.personal_marginal_admission import PULSE_LAW
from i3.runtime.personal_feedback_memory_witness import initial as feedback_initial
from i3.runtime.personal_perceptual_feedback_memory_witness import verify_step as verify_feedback
SCHEMA='i3-internal-dev-perceptual-feedback-settlement/v1';SCOPE='INTERNAL_DEV_NO_SCIENTIFIC_VERDICT'

def need(ok,msg):
    if not ok:raise RuntimeError(msg)

def snapshot(m):
    q=m._temporal_memory
    return state({'pulse':q._pulse,'slots':[list(v) if v is not None else None for v in q._slots],'cursor':q._cursor,'latest':q._latest})

class PerceptualFeedbackSettlementChain:
    def __init__(self,manifest_id,admission_receipt,origin_world):
        need(hx(manifest_id) and type(origin_world) in (tuple,list) and len(origin_world)==2 and all(type(v) is int for v in origin_world),'perceptual manifest/origin identity')
        self.context={'manifest_id':manifest_id,'admission_receipt_sha256':digest(admission_receipt),'pulse_law':PULSE_LAW,'origin_world':list(origin_world)};self.context_sha=digest(self.context);self.head=self.context_sha;self.rows=[];self.pre=None;self.pending=None;self.body_event=None
    def before_decision(self,m,world,capture):
        need(self.pre is None and self.pending is None and self.body_event is None,'unsettled previous marginal turn')
        before=snapshot(m);private=m._feedback_memory.observer_snapshot();native=state_digest(m,world);need(world.t==len(self.rows) and before['pulse']==len(self.rows),'marginal native chronology')
        if self.rows:need(self.rows[-1]['post_native_state_sha256']==native and self.rows[-1]['after_settlement']==before and self.rows[-1]['feedback_after_settlement']==private,'native/private marginal continuity')
        else:need(before==initial() and private==feedback_initial(),'marginal memory not virgin at birth')
        origin=self.context['origin_world'];need(list(world.spec.spawn)==origin and type(world.pos) is tuple and len(world.pos)==2 and all(type(v) is int for v in world.pos),'actual world origin/pre-position')
        rel=[p-o for p,o in zip(world.pos,origin,strict=True)];need(type(m.pos) is tuple and list(m.pos)==rel,'relative cognitive/physical position differs')
        self.pre={'pre_native_state_sha256':native,'capture_sha256':digest(capture),'before':before,'feedback_before':private,'pre_world_pos':list(world.pos),'relative_position':rel}
    def after_decision(self,m,info):
        need(self.pre is not None and self.pending is None and self.body_event is None,'marginal decision without pre-state')
        receipt=info['dev_personal_perceptual_feedback'];need(receipt['scope']=='INTERNAL_DEV_PERSONAL_PERCEPTUAL_FEEDBACK_DECISION' and receipt['mode']=='masked','wrong marginal policy receipt')
        post=snapshot(m);query=receipt['query'];route=None
        if query['status']!='NOT_OFFERED':
            target='goto-boire:0,0';need(receipt['target']=='BRANCH_MIX_WITH_OPTIONAL_DISPOSITION' and len([x for x in info['observer']['score_witness'] if x['option']==target])==1,'optional query not on funded target')
            p,travel=m._presence[target];need(p==query['baseline_p']==query['used_p'] and type(travel) is list and 1<=len(travel)<=4096 and all(type(a) is tuple and a==('se_deplacer',) for a in travel),'funded plan witness differs')
            if query['status']=='MEASURED':need(query['raw_receipt']['planned_moves']==len(travel),'funded plan offset differs')
            mix=receipt['branch_mix'];chunks=(len(travel)+mix['simulation_horizon']-1)//mix['simulation_horizon'];need(mix['travel_chunks']==chunks and mix['success_steps']>chunks and mix['failure_steps']>=chunks,'target resource simulation not fully funded');need(mix['content_applied'] is False and mix['baseline_p']==p and mix['baseline_mixed_return']==mix['consumed_mixed_return']==p*mix['success_return']+(1.-p)*mix['failure_return'],'masked branch mix differs')
            route={'target':target,'travel_moves':len(travel),'travel_sha256':digest(travel),'baseline_p':p}
        else:need('branch_mix' not in receipt,'no query but marginal mix claimed')
        need(list(m.pos)==self.pre['relative_position'],'position changed during decision')
        private=m._feedback_memory.observer_snapshot();need(receipt['feedback']['before']==self.pre['feedback_before'] and receipt['feedback']['after_decision']==private,'feedback decision state differs')
        self.pending={'after_decision':post,'feedback_after_decision':private,'info_sha256':digest(info),'storage':receipt['storage'],'query':query,'route':route}
    def after_body(self,m,world,result):
        # Called after actual world.step and the runtime-owned pulse advance.
        need(self.pre is not None and self.pending is not None and self.body_event is None,'absent or duplicate physical settlement')
        t=len(self.rows)+1;after=snapshot(m);need(world.t==t and tuple(result['body'])==tuple(world.body) and tuple(result['dead'])==tuple(world.dead),'physical body occurrence differs')
        need(after==self.pending['after_decision']|{'pulse':t},'marginal pulse did not advance exactly once after body step')
        private=m._feedback_memory.observer_snapshot();need(private==self.pending['feedback_after_decision'],'feedback changed at physical settlement')
        self.body_event={'t':t,'feedback_after_settlement':private,'physical_body':list(world.body),'dead':list(world.dead),'after_settlement':after,'post_world_pos':list(world.pos)}
    def after_settlement(self,m,world,info,t,native_step_head):
        need(self.pre is not None and self.pending is not None and self.body_event is not None and t==world.t==self.body_event['t']==len(self.rows)+1 and hx(native_step_head) and list(world.pos)==self.body_event['post_world_pos'],'native perceptual settlement chronology')
        need(snapshot(m)==self.body_event['after_settlement'] and m._feedback_memory.observer_snapshot()==self.body_event['feedback_after_settlement'] and digest(info)==self.pending['info_sha256'],'learning changed marginal memory or receipt')
        validate_step(self.pre['before'],self.pending['after_decision'],self.body_event['after_settlement'],self.pending['storage'],self.pending['query'])
        r=info['dev_personal_perceptual_feedback'];verify_feedback(r['feedback'],r['storage'],r['query'],r['refresh'],r['total_work'],t,self.pre['relative_position'])
        primitive=self.pre|self.pending|self.body_event|{'native_step_head':native_step_head,'post_native_state_sha256':state_digest(m,world)}
        item={'previous':self.head,'context_sha256':self.context_sha,**primitive};self.head=digest(item);self.rows.append(item|{'head':self.head});self.pre=None;self.pending=None;self.body_event=None
    def finish(self,native_terminal_head,terminal,steps_lived):
        need(self.pre is None and self.pending is None and self.body_event is None and len(self.rows)==steps_lived and hx(native_terminal_head) and terminal in ('dead','censored'),'incomplete marginal terminal')
        head=digest({'previous':self.head,'context_sha256':self.context_sha,'native_terminal_head':native_terminal_head,'steps_lived':steps_lived,'terminal':terminal})
        return {'schema':SCHEMA,'scope':SCOPE,'context':self.context,'rows':self.rows,'head':head,'scientific_verdict':'NOT_ISSUED'}
