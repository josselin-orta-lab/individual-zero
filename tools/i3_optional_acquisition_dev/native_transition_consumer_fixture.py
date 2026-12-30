"""Deterministic direct native-method decisions and one synthetic World step per arm."""
import json,sys
from dataclasses import asdict
from i3.modules.genome import midpoint
from i3.modules.body import CognitiveBudget,BodyLaws
from i3.modules.world import World,WorldSpec
from tools.i3_optional_acquisition_dev.personal_transition_mind import ExperimentalPersonalTransitionMind
from tools.i3_optional_acquisition_dev.verify_native_transition_consumer import verify

def make(mode):
    m=ExperimentalPersonalTransitionMind(midpoint(),2,mode=mode,observer_full_competition=True)
    for key,delta in [(('boire',),(-.5,-.2,25.,0.,0.)),(('se_deplacer',),(-2.,-.2,-.4,0.,0.)),(('dormir',),(3.,-.3,-.4,0.,4.)),(('attendre',),(-.35,-.2,-.4,0.,0.))]:m.effects.observe(key,delta)
    return m

def capture(bit):return {'body':(80.,65.,45.,95.,100.),'here':(bit,()),'neighbors':((False,()),)*4,'inventory':()}
def report():
    cases=[]
    for mode in ('visible','masked'):
        m=make(mode);rows=[]
        for bit in (False,True,False,True,False):
            c=capture(bit);m.pos=(0,0);b=CognitiveBudget(c['body'],BodyLaws());a,p,w,info=m.decide(c,b);rows.append({'action':a,'param':p,'work':asdict(w),'info':info,'world_accounting':None})
        world=World(WorldSpec('synthetic-transition-decision-settlement',5,3,(2,1),capture(False)['body']));m.pos=(2,0);b=CognitiveBudget(world.body,world.laws);a,p,w,info=m.decide(world.capture(),b);result=world.step(a,p,w);rows.append({'action':a,'param':p,'work':asdict(w),'info':info,'world_accounting':result['cognitive_accounting']});cases.append({'mode':mode,'rows':rows,'cold':verify(rows)})
    return {'schema':'i3-native-transition-consumer-synthetic-fixtures/v1','cases':cases,'scope':'SYNTHETIC_DIRECT_DECISIONS_ONE_WORLD_ACCOUNTING_STEP_PER_ARM_NO_LIFE','scientific_verdict':'NOT_ISSUED'}
if __name__=='__main__':
    assert 'i3.runtime.life' not in sys.modules
    x=report();assert 'i3.runtime.life' not in sys.modules;print(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False))
