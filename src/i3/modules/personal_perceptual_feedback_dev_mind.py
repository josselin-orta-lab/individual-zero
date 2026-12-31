"""Isolated supplied-capture DEV Mind; no admission, Life or motor run.
Actual marginal query remains unchanged. A separately financed debt targets
nominal imminent neighborhood access, not claimed arrival or future sight.
"""
from i3.modules.personal_feedback_dev_mind import PersonalFeedbackDevMind
from i3.modules.personal_marginal_dev_mind import PersonalMarginalDevMind
from i3.modules.personal_feedback_memory import need
from i3.modules.personal_perceptual_feedback_memory import PerceptualFeedbackMemory

class PersonalPerceptualFeedbackDevMind(PersonalFeedbackDevMind):
    def __init__(self,genome,life_seed,*,mode='masked',**kwargs):
        super().__init__(genome,life_seed,mode=mode,**kwargs)
        self._feedback_memory=PerceptualFeedbackMemory()
    def _paid_branch_estimate(self,budget,pr,urgency,travel):
        # Skip exactly the previous arrival-debt registration, not the
        # paid marginal query itself. No old receipt or route is rewritten.
        q=PersonalMarginalDevMind._paid_branch_estimate(self,budget,pr,urgency,travel)
        need(self._feedback_register is None,'duplicate perceptual registration phase')
        self._feedback_register=self._feedback_memory.register_perceptual_query(budget,q['status'],lambda:self._temporal_memory._pulse,lambda:q,lambda:self.pos)
        need(q['used_p']==pr,'feedback cannot alter masked probability')
        return q
    def decide(self,cap,budget):
        result=super().decide(cap,budget);info=result[3]
        need('dev_personal_feedback' in info and 'dev_personal_perceptual_feedback' not in info,'distinct perceptual receipt')
        r=info.pop('dev_personal_feedback');need(r['scope']=='INTERNAL_DEV_PERSONAL_FEEDBACK_DECISION' and r['mode']=='masked','wrong inherited mask')
        r['scope']='INTERNAL_DEV_PERSONAL_PERCEPTUAL_FEEDBACK_DECISION'
        r['feedback']['mode']='PERCEPTUAL_MASKED_NO_SCORE_APPLICATION'
        info['dev_personal_perceptual_feedback']=r
        return result
