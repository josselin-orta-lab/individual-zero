"""Deterministic synthetic fixture report; no World, Mind, policy or native life."""
import json,sys
from i3.modules.body import CognitiveBudget,CognitiveWork,BodyLaws
from tools.i3_optional_acquisition_dev.private_epoch import PaidOriginMemory,OriginObservation
from tools.i3_optional_acquisition_dev.optional_gate import Prior
from tools.i3_optional_acquisition_dev.verify_private_epoch import verify
BASE=CognitiveWork(cycles=3,memory_items=20)
def b(v=90.):return CognitiveBudget((80.,65.,45.,95.,v),BodyLaws())
def report():
    cases=[]
    for name,gaps,mode,prior,v in [('age2-visible',0,'visible',Prior(.5,1.),90.),('age2-masked-after-unfunded',3,'masked',Prior(.5,1.),90.),('unfunded-appraisal',0,'visible',Prior(.5,1.),.16),('unaffordable-age',0,'visible',Prior(.5,1.),.22),('affordable-decline',0,'visible',Prior(1.,1.),90.)]:
        m=PaidOriginMemory();m.refresh(b(),BASE,lambda:OriginObservation(True,True,False));m.refresh(b(),BASE,lambda:OriginObservation(False,True,None))
        for _ in range(gaps):m.refresh(b(.01),BASE,lambda:(_ for _ in ()).throw(RuntimeError('unfunded perception forbidden')))
        allowance=b(v);token=m.refresh(allowance,BASE,lambda:OriginObservation(False,True,None))['token'];m.offer_age(token,allowance,prior,reachable=True,mode=mode);audit=m.close_audit();cases.append({'case':name,'audit':audit,'cold':verify(audit)})
    return {'schema':'i3-private-paid-epoch-fixtures/v1','cases':cases,'qualification':'SYNTHETIC_ALLOWANCE_CONTRACT_NOT_NATIVE_LIFE_OR_WORLD_SETTLEMENT','scientific_verdict':'NOT_ISSUED'}
if __name__=='__main__':
    assert 'i3.runtime.life' not in sys.modules and 'i3.modules.world' not in sys.modules
    value=report()
    assert 'i3.runtime.life' not in sys.modules and 'i3.modules.world' not in sys.modules
    print(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False))
