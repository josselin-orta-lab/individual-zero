"""Synthetic reference-Mind perception/options bridge; no decide/scoring/motor.

Uses actual reference Mind methods with caller-supplied personal capture. It
is a detached integration fixture, not run_life, an installed policy, a World
settlement or evidence of autonomous native acquisition. No World object.
"""
from i3.modules.mind import Mind
from i3.modules.body import CognitiveBudget,CognitiveWork,capacities,W
from tools.i3_optional_acquisition_dev.optional_gate import Prior,need
from tools.i3_optional_acquisition_dev.private_epoch import PaidOriginMemory,OriginObservation,AGE_APPRAISAL,AGE_READ
from tools.i3_optional_acquisition_dev.reachability import check as reachability

ORIGIN=(0,0);TARGET='goto-boire:0,0'
def native_shaped_base_work(mind,cap):
    """Pinned native Mind.decide base slot formula, asserted by entry test."""
    slots=(len(mind.buffer)+2*len(mind.map)+len(mind.effects.stats)+len(mind.tokens)+len(mind.external)+len(mind.acc)+sum(len(v) for v in mind.values)+12+len(cap['inventory'])+sum(len(c[1]) for c in (cap['here'],*cap['neighbors']) if c is not None))
    return CognitiveWork(cycles=3,memory_items=slots)

class ReferencePerceptionBridge:
    def __init__(self,mind):
        need(type(mind) is Mind,'exact reference Mind required');self.mind=mind;self._memory=PaidOriginMemory();self._prepared=None;self._fault=False;self._closed=False;self._cases=[]
    def _open(self):need(not self._fault and not self._closed,'bridge stopped or closed')
    def prepare(self,cap,budget):
        self._open();need(type(budget) is CognitiveBudget and tuple(cap['body'])==budget.body and budget.work==CognitiveWork(),'fresh allowance/capture body mismatch');self._prepared=None;m=self.mind;inventory=None;horizon=None
        def perceive():
            nonlocal inventory,horizon
            # Same body-derived capacities AFTER paid admission as reference.
            _,horizon,miss=capacities(cap['body'],m.n_base,m.h_max)
            inventory=m.perceive(cap,miss)
            # Origin bit is taken only from the PERSONAL map after actual miss
            # logic. No raw neighbor bit or World position/stock is supplied.
            visible=ORIGIN in m.visible;known=m.map.get(ORIGIN) is not None;bit=m.map[ORIGIN][0] if visible else None
            return OriginObservation(visible,known,bit)
        try:
            paid=self._memory.refresh(budget,native_shaped_base_work(m,cap),perceive)
            if paid['status']=='REFRESH_UNFUNDED':
                out={'status':'NO_PROCESSING_BUDGET','offered_options':0,'target_offered':False,'target_prior':None,'route_status':'NOT_RUN'};self._cases.append(out);return out.copy()
            # Options are the existing paid base service, not a second BFS.
            opts=m.options(inventory,cap['body'],horizon);target=[o for o in opts if o[0]==TARGET];need(len(target)<=1,'duplicate target option')
            visible=ORIGIN in m.visible;offered=bool(target);p=None;d=None
            if offered:
                p,travel=m._presence[TARGET];need(type(travel) is list and travel==[('se_deplacer',)]*len(travel) and len(travel)>0 and target[0][1]==travel+[('boire',)],'actual paid route differs');d=len(travel)
            # This is a conservative structural lower bound using an option
            # already produced by the paid base service, never a new BFS.
            route=reachability(budget,channel_declared=True,route_paid=offered,route_steps=d,target_currently_visible=visible,horizon=horizon,appraisal=AGE_APPRAISAL,acquisition=AGE_READ)
            can=route['status']=='POTENTIALLY_REACHABLE_AND_MINIMUM_AFFORDABLE';prior=Prior(p if p is not None else 0.,m.feats(cap['body'])[1+W])
            self._prepared=(paid['token'],budget,prior,can);out={'status':'BASE_PERCEPTION_OPTIONS_PAID','offered_options':len(opts),'target_offered':offered,'target_prior':p,'body_urgency':prior.urgency,'route_status':route['status'],'route_steps':d,'horizon':horizon,'current_origin_visible':visible};self._cases.append(out);return out.copy()
        except BaseException:
            self._fault=True;raise
    def offer(self,budget,mode):
        self._open();need(self._prepared is not None and budget is self._prepared[1],'no paid prepared options or foreign allowance');token,_,prior,can=self._prepared;self._prepared=None
        try:return self._memory.offer_age(token,budget,prior,reachable=can,mode=mode)
        except BaseException:self._fault=True;raise
    def close_audit(self):
        need(not self._closed,'bridge already closed');self._closed=True;self._prepared=None
        return {'scope':'DETACHED_REFERENCE_PERCEPTION_OPTIONS_FIXTURE','status':'STOP_BRIDGE_FAULT' if self._fault else 'CLOSED','prepared':self._cases.copy(),'memory':self._memory.close_audit(),'native_decide':'NOT_COMPLETED','score_or_action':'NOT_RUN','world_settlement':'NOT_ESTABLISHED','scientific_verdict':'NOT_ISSUED'}
