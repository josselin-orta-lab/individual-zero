"""Isolated masked DEV Mind fixture; no Life dispatch/admission exists.
The already-paid marginal estimate registers a debt; feedback never enters
scores, actions, urgency, probabilities or the policy. Only its explicit
work changes the available cognitive budget. Passive snapshots are emitted
for an independent cold witness, not read by the decision.
"""
from dataclasses import asdict
from .personal_marginal_dev_mind import PersonalMarginalDevMind
from .personal_feedback_memory import PersonalFeedbackMemory,need

class PersonalFeedbackDevMind(PersonalMarginalDevMind):
    def __init__(self,genome,life_seed,*,mode='masked',**kwargs):
        super().__init__(genome,life_seed,mode=mode,**kwargs)
        self._feedback_memory=PersonalFeedbackMemory()
    def _paid_refresh_memory(self,budget):
        s=super()._paid_refresh_memory(budget)
        need(self._feedback_process is None,'duplicate refresh phase')
        self._feedback_process=self._feedback_memory.process_due(budget,lambda:self._temporal_memory._pulse,lambda:s)
        return s
    def _paid_branch_estimate(self,budget,pr,urgency,travel):
        q=super()._paid_branch_estimate(budget,pr,urgency,travel)
        need(self._feedback_register is None,'duplicate marginal query phase')
        self._feedback_register=self._feedback_memory.register_query(budget,q['status'],lambda:self._temporal_memory._pulse,lambda:q)
        need(q['used_p']==pr,'feedback cannot alter masked probability')
        return q
    def decide(self,cap,budget):
        before=self._feedback_memory.observer_snapshot()
        self._feedback_process=None;self._feedback_register=None
        result=super().decide(cap,budget);info=result[3]
        need('dev_personal_marginal' in info and 'dev_personal_feedback' not in info,'marginal receipt identity')
        r=info.pop('dev_personal_marginal');need(r['scope']=='INTERNAL_DEV_PERSONAL_MARGINAL_DECISION' and r['mode']=='masked','wrong inherited receipt')
        r['scope']='INTERNAL_DEV_PERSONAL_FEEDBACK_DECISION'
        r['feedback']={'before':before,'after_decision':self._feedback_memory.observer_snapshot(),'process':self._feedback_process,'register':self._feedback_register,'mode':'MASKED_NO_SCORE_APPLICATION','content_applied':False}
        r['total_work']=asdict(budget.work);info['dev_personal_feedback']=r
        return result
