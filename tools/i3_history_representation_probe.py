"""Passive CPython profile witness for exact reference Mind history and score mixing.

Software candidate only. No World/life entry point, policy changes, monkeypatch,
second perception, score, or RNG call. Captures primitive snapshots of actual
calls and returns. Its evidence is detached, not a native evidence-head record.
"""
from dataclasses import fields
from math import isfinite
import sys,weakref
from i3.modules.mind import Mind,BELIEF_FLOOR
from i3.modules.body import CognitiveWork

TARGET=(0,0)
OPTION='goto-boire:0,0'
WORK=tuple(f.name for f in fields(CognitiveWork))
FUNDING={'NO_PROCESSING_BUDGET','NO_FUNDED_SCORE','NO_FUNDED_MOTOR','FUNDED'}

def need(ok,msg):
    if not ok:raise PermissionError(msg)

def finite(x):return type(x) in (float,int) and isfinite(x)
def integer(x):return type(x) is int and x>=0

def coord(p):
    need(type(p) is tuple and len(p)==2 and all(type(x) is int for x in p),'foreign coordinate')
    return list(p)

def work(w):
    need(type(w) is CognitiveWork,'foreign cognitive work')
    b={k:getattr(w,k) for k in WORK};need(all(integer(v) for v in b.values()),'invalid work');return b

def snapshot(m):
    need(type(m) is Mind and type(m.map) is dict and type(m.hist) is dict and type(m.visible) is tuple,'foreign reference state')
    p=coord(m.pos);known=TARGET in m.map;cell=m.map.get(TARGET);hist=m.hist.get(TARGET);visible=TARGET in m.visible
    if known:
        need(type(cell) is tuple and len(cell)==2 and type(cell[0]) is bool,'birth target map representation invalid')
    if hist is None:need(not known and not visible,'history/map identity differs');count=0;belief=None
    else:
        need(type(hist) is list and len(hist)==3 and type(hist[0]) is int and hist[0]>0 and finite(hist[1]) and 0<=hist[1]<=1 and type(hist[2]) is dict and known,'invalid target history')
        count=hist[0];belief=hist[1]
    need(not visible or known,'visible target not retained')
    return {'personal_position':p,'map_known':known,'map_water':cell[0] if known else None,'hist_count':count,'hist_water_belief':belief,'target_visible':visible}

def check_refresh(before,after,rate):
    need(before['personal_position']==after['personal_position'] and finite(rate) and 0<=rate<=1,'foreign refresh coordinate/rate')
    if after['target_visible']:
        water=after['map_water'];need(type(water) is bool and after['hist_count']==before['hist_count']+1,'visible history count differs')
        predicted=(1. if water else 0.) if not before['hist_count'] else before['hist_water_belief']+rate*((1. if water else 0.)-before['hist_water_belief'])
        need(after['hist_water_belief']==predicted,'native historical update arithmetic differs')
    else:
        for k in ('map_known','map_water','hist_count','hist_water_belief'):need(before[k]==after[k],'nonvisible representation changed during refresh')

def presence_value(state):
    if state['target_visible']:return 1. if state['map_water'] else 0.
    b=state['hist_water_belief'];return b if b is not None and b>BELIEF_FLOOR else 0.

def plan_keys(value):
    need(type(value) is list and all(type(x) is tuple and len(x)==1 and x[0] in ('se_deplacer','boire') for x in value),'target travel plan differs')
    return [x[0] for x in value]

def target_offer(m):
    v=getattr(m,'_presence',{}).get(OPTION)
    if v is None:return None
    need(type(v) is tuple and len(v)==2 and finite(v[0]) and 0<v[0]<=1,'target offer presence differs');keys=plan_keys(v[1]);need(keys and all(k=='se_deplacer' for k in keys),'target offer travel differs');return {'probability':v[0],'travel':keys}

class HistoryRepresentationProbe:
    """One single-thread, fresh exact Mind decision stream; no live runner yet.

    If the observer fails, stop and never certify that incomplete evidence. No
    prior profiler overwritten; no callback references retained in the output.
    """
    def __init__(self):
        need(sys.implementation.name=='cpython','exact CPython profiling required')
        self.codes={name:getattr(Mind,name).__code__ for name in ('decide','perceive','presence','options','_sources','simulate')}
        self._active=None;self._mind=None;self._last_seen=None;self._rows=[];self._installed=False;self._finished=False;self._clean_exit=False;self._callback=self._on_event
    def __enter__(self):
        need(not self._installed and not self._finished and sys.getprofile() is None,'existing or reused profiler')
        self._installed=True;sys.setprofile(self._callback);return self
    def __exit__(self,kind,value,tb):
        current=sys.getprofile()
        if current is self._callback:sys.setprofile(None)
        self._installed=False;self._finished=True
        if kind is None:
            need(current is self._callback and self._active is None and bool(self._rows),'profile stream incomplete/replaced');self._clean_exit=True
        return False
    def rows(self):
        need(self._finished and self._clean_exit and self._active is None,'unsealed profile stream')
        import copy
        return copy.deepcopy(self._rows)
    def _same_mind(self,m):
        need(type(m) is Mind and m.simulation_mode=='reference' and m.effect_readout=='full' and m.score_addend_mode=='normal' and m.observer_decision_diagnostics is True and m.observer_full_competition is True,'not exact observed reference Mind')
        if self._mind is None:self._mind=weakref.ref(m)
        need(self._mind() is m,'multiple/foreign Mind instances')
    def _on_event(self,frame,event,arg):
        if event not in ('call','return'):return
        c=frame.f_code
        # Compare actual function code object identity only, not a name or stack text.
        if c is self.codes['decide']:
            m=frame.f_locals['self'];self._same_mind(m)
            if event=='call':self._decision_begin(m)
            else:self._decision_end(m,arg)
        elif c is self.codes['perceive']:
            m=frame.f_locals['self'];self._same_mind(m);a=self._active;need(a is not None and frame.f_back.f_code is self.codes['decide'],'perception outside original decision')
            if event=='call':need(a['refresh'] is None and snapshot(m)==a['before_refresh'],'unexpected/repeated pre-perception state')
            else:
                need(arg is not None,'perception unwound');s=snapshot(m);check_refresh(a['before_refresh'],s,m.belief_rate);a['refresh']=s
                if s['target_visible']:self._last_seen=a['tick']
        elif c is self.codes['presence'] and event=='return':
            loc=frame.f_locals
            if loc.get('q')!=TARGET or loc.get('token') is not None:return
            m=loc['self'];self._same_mind(m);a=self._active;need(a is not None and a['refresh'] is not None,'presence outside paid refreshed decision')
            caller=frame.f_back.f_code;kind='options' if caller is self.codes['options'] else 'sources' if caller is self.codes['_sources'] else None
            need(kind is not None and finite(arg),'unexpected or unwound origin presence read');s=snapshot(m);need(s==a['refresh'] and arg==presence_value(s),'actual origin presence value differs from refreshed history/visibility')
            a['presence_reads'].append({'caller':kind,'value':arg,'source':'VISIBLE_DIRECT_BIT' if s['target_visible'] else 'NONVISIBLE_HISTORY_BELIEF'})
        elif c is self.codes['simulate']:
            if frame.f_back is None or frame.f_back.f_code is not self.codes['decide'] or frame.f_back.f_locals.get('oid')!=OPTION:return
            loc=frame.f_locals;m=loc['self'];self._same_mind(m);a=self._active;need(a is not None and a['refresh'] is not None,'target simulation outside paid decision');keys=plan_keys(loc['plan']);offer=target_offer(m);need(offer is not None,'simulation without target presence offer')
            rows=a['branches'];budget=loc['budget'];b=work(budget.work)
            if event=='call':
                k=len(rows);need(k in (0,1) and keys==(offer['travel']+['boire'] if k==0 else offer['travel']) and (k==0 or rows[0]['complete'] is True),'target branch order differs')
                rows.append({'branch':'success' if k==0 else 'failure','plan':keys,'work_before':b,'complete':None,'probability':offer['probability']})
            else:
                need(rows and rows[-1]['complete'] is None and rows[-1]['plan']==keys,'target branch return without original call')
                row=rows[-1];delta={k:b[k]-row['work_before'][k] for k in WORK};need(all(integer(v) for v in delta.values()),'target branch work decreased')
                row.update(work_after=b,work_delta=delta,complete=arg is not None)
                if arg is not None:
                    need(type(arg) is tuple and len(arg)==3 and finite(arg[0]) and integer(arg[1]) and finite(arg[2]) and b['simulated_steps']>row['work_before']['simulated_steps'],'target completed simulation receipt differs')
                    row.update(return_value=arg[0],returned_steps=arg[1],uncertainty=arg[2])
    def _decision_begin(self,m):
        need(self._active is None,'overlapping decisions');s=snapshot(m);tick=len(self._rows)+1
        if tick==1:need(s['personal_position']==[0,0] and not s['map_known'] and s['hist_count']==0 and not s['target_visible'],'not a fresh birth-origin history stream')
        else:
            prev=self._rows[-1]['after_decision'];need(all(s[k]==prev[k] for k in ('map_known','map_water','hist_count','hist_water_belief','target_visible')),'representation changed outside original perception')
        self._active={'tick':tick,'before_refresh':s,'last_paid_observation_before':self._last_seen,'refresh':None,'presence_reads':[],'branches':[]}
    def _decision_end(self,m,arg):
        a=self._active;need(a is not None and type(arg) is tuple and len(arg)==4,'unwound/foreign decision')
        action,param,actual_work,info=arg;bill=work(actual_work);funding=info['funding'];need(funding in FUNDING,'unknown funding category');processed=funding!='NO_PROCESSING_BUDGET';s=snapshot(m);need((a['refresh'] is not None)==processed,'paid processing/perception mismatch')
        if not processed:need(s==a['before_refresh'] and not any(bill.values()) and not a['presence_reads'] and not a['branches'],'unfunded processing changed state');offer=None
        else:need(s==a['refresh'] and bill['cycles']>=3,'representation changed after perception or paid base absent');offer=target_offer(m)
        witness=info['observer']['score_witness'];scores=[w for w in witness if w['option']==OPTION];need(len(scores)<=1,'duplicate target score');reads=[x for x in a['presence_reads'] if x['caller']=='options'];need(len(reads)<=1,'repeated target options presence read')
        if offer is not None:need(len(reads)==1 and offer['probability']==reads[0]['value'],'offered probability not actual options read')
        else:need(not a['branches'] and not scores,'unoffered target was simulated/scored')
        rows=a['branches'];need(all(x['complete'] is not None for x in rows),'unsealed simulation receipt')
        score=None
        if scores:
            need(processed and offer is not None and len(rows)==2 and all(x['complete'] for x in rows),'score without both funded branches')
            p=offer['probability'];mix=p*rows[0]['return_value']+(1.-p)*rows[1]['return_value'];w=scores[0]
            need(all(finite(w[k]) for k in ('base_return','total_score','curiosity_bonus_applied','risk_penalty_applied','uncertainty')) and mix==w['base_return'] and w['base_return']+w['curiosity_bonus_applied']+w['risk_penalty_applied']==w['total_score'] and w['uncertainty']==rows[0]['uncertainty'],'actual weighted native score arithmetic differs')
            score={k:w[k] for k in ('base_return','total_score','curiosity_bonus_applied','risk_penalty_applied','uncertainty')};score['actual_mixed_return']=mix
        else:need(len(rows)<2 or not all(x['complete'] for x in rows),'two complete target branches without score')
        need(not rows or all(rows[-1]['work_after'][k]<=bill[k] for k in WORK),'target branch work outside declared decision bill')
        admitted=info['option']==OPTION;need(not admitted or (score is not None and action=='se_deplacer' and funding=='FUNDED'),'target admission without original paid score')
        age=None if a['last_paid_observation_before'] is None else a['tick']-a['last_paid_observation_before'];need(age is None or age>=1,'invalid previous observation age')
        a.update(after_decision=s,last_paid_observation_after=self._last_seen,previous_observation_age_ticks=age,decision_work=bill,funding=funding,offer=offer,score=score,chosen_option=info['option'],action=action,param=param,target_admitted=admitted,scope='DETACHED_PROFILE_READBACK_NOT_NATIVE_EVIDENCE_HEAD')
        self._rows.append(a);self._active=None
