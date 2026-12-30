"""Deterministic detached personal-observation transitions; no World/life."""
import json,sys
from i3.modules.body import CognitiveBudget,BodyLaws
from tools.i3_optional_acquisition_dev.optional_gate import Prior
from tools.i3_optional_acquisition_dev.personal_transition import PaidTransitionTable,Transition,GapQuery
from tools.i3_optional_acquisition_dev.verify_personal_transition import verify

def b(v=90.):return CognitiveBudget((80.,65.,45.,95.,v),BodyLaws())
def store(m,data):
    for row in data:m.record(object(),b(),direct_paid_visible=True,previous_paid_stamp=True,source=lambda row=row:Transition(*row))
def report():
    cases=[]
    for name,data,query,mode,prior,v in [('exact-visible',[(2,False,True),(2,False,False),(1,False,True),(2,True,True)],(2,False),'visible',Prior(.5,1.),90.),('exact-masked',[(2,False,True),(2,False,False),(1,False,True),(2,True,True)],(2,False),'masked',Prior(.5,1.),90.),('insufficient',[(2,True,False)],(2,True),'visible',Prior(.5,1.),90.),('ring-eviction',[(2,False,True)]+[(2,False,False)]*8,(2,False),'visible',Prior(.5,1.),90.),('unfunded-appraisal',[(2,False,True)],(2,False),'visible',Prior(.5,1.),.01),('unaffordable-scan',[(2,False,True)],(2,False),'visible',Prior(.5,1.),.07),('affordable-decline',[(2,False,True)],(2,False),'masked',Prior(1.,1.),90.)]:
        m=PaidTransitionTable();store(m,data);m.estimate(object(),b(v),prior,eligible=True,mode=mode,query_source=lambda:GapQuery(*query));a=m.close_audit();cases.append({'case':name,'audit':a,'cold':verify(a)})
    return {'schema':'i3-personal-observed-transition-fixtures/v1','cases':cases,'qualification':'DETACHED_ALLOWANCE_CONTRACT_NOT_NATIVE_LIFE_OR_WORLD_SETTLEMENT','scientific_verdict':'NOT_ISSUED'}
if __name__=='__main__':
    assert 'i3.runtime.life' not in sys.modules and 'i3.modules.world' not in sys.modules
    value=report();assert 'i3.runtime.life' not in sys.modules and 'i3.modules.world' not in sys.modules
    print(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False))
