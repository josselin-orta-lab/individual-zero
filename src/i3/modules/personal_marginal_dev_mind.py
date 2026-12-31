"""Guarded candidate marginal Mind, same reference competition and masked content.

No new native eligibility by itself. A future guarded admission, transport and
exact source/preregistration qualification are required before any life.
"""
from i3.modules.personal_temporal_dev_mind import PersonalTemporalDevMind,need
from i3.modules.personal_marginal_memory import PersonalMarginalMemory

class PersonalMarginalDevMind(PersonalTemporalDevMind):
    def __init__(self,genome,life_seed,*,mode='masked',**kwargs):
        super().__init__(genome,life_seed,mode=mode,**kwargs)
        self._temporal_memory=PersonalMarginalMemory()
    def decide(self,cap,budget):
        result=super().decide(cap,budget);info=result[3]
        need('dev_personal_temporal' in info and 'dev_personal_marginal' not in info,'missing or ambiguous paid receipt')
        receipt=info.pop('dev_personal_temporal');need(receipt['scope']=='INTERNAL_DEV_PERSONAL_TEMPORAL_DECISION' and receipt['mode']=='masked','wrong inherited paid receipt')
        receipt['scope']='INTERNAL_DEV_PERSONAL_MARGINAL_DECISION';info['dev_personal_marginal']=receipt
        return result
