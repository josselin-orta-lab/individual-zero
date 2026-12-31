"""Isolated prospective nominal perceptual-opportunity debt fixture.
Separate from the frozen arrival-time debt: no native Life registration,
no policy input and no forced perception. Budget prices are provisional.
"""
from i3.modules.body import CognitiveBudget,CognitiveWork
from i3.modules.personal_feedback_memory import (PersonalFeedbackMemory,CAPACITY,WRITE,need,paid_read,local_tick,measured_debt,receipt)
PERCEPTUAL_APPRAISAL=CognitiveWork(cycles=2,memory_items=10)
SCOPE='NOMINAL_EARLIEST_NEIGHBOR_ACCESS_IF_FUNDED_SHORTEST_ROUTE_FOLLOWED_NOT_ACTUAL_ARRIVAL'
class PerceptualFeedbackMemory(PersonalFeedbackMemory):
    def register_perceptual_query(self,budget,status,read_pulse,read_query,read_relative_position):
        need(type(budget) is CognitiveBudget and type(status) is str and all(callable(f) for f in (read_pulse,read_query,read_relative_position)),'budget and local readers')
        before=budget.work
        if status!='MEASURED':return receipt('NO_MEASURED_QUERY',before,budget,scope=SCOPE)
        if not budget.try_spend(PERCEPTUAL_APPRAISAL):return receipt('PERCEPTUAL_APPRAISAL_UNFUNDED',before,budget,scope=SCOPE)
        if self._count==CAPACITY:return receipt('PENDING_FULL_APPRAISAL_PAID',before,budget,scope=SCOPE)
        state=self.observer_snapshot()
        tick=local_tick(budget,read_pulse);q=paid_read(budget,read_query);d=measured_debt(q,tick,before)
        need(self.observer_snapshot()==state,'paid reader changed memory')
        if d is None:return receipt('INSUFFICIENT_SUPPORT_APPRAISAL_PAID',before,budget,scope=SCOPE,tick=tick)
        pos=paid_read(budget,read_relative_position)
        need(self.observer_snapshot()==state and type(pos) is tuple and len(pos)==2 and all(type(v) is int for v in pos),'exact paid local relative position')
        dist=abs(pos[0])+abs(pos[1]);arrival=d[1];moves=arrival-tick
        context={'scope':SCOPE,'tick':tick,'arrival_target':arrival,'planned_moves':moves,'relative_position':list(pos),'manhattan_distance':dist}
        if dist<2 or moves!=dist:return receipt('NOT_UNSEEN_SHORTEST_ROUTE_APPRAISAL_PAID',before,budget,**context)
        target=arrival-1;context['perceptual_target']=target
        if target-tick>CAPACITY:return receipt('PERCEPTUAL_OFFSET_OUTSIDE_BUCKET_BOUND_APPRAISAL_PAID',before,budget,**context)
        index=target%CAPACITY;b=self._buckets[index]
        if b is not None and b[0]!=target:return receipt('OCCUPIED_OTHER_DEADLINE_APPRAISAL_PAID',before,budget,**context)
        if not budget.try_spend(WRITE):return receipt('WRITE_UNFUNDED_APPRAISAL_PAID',before,budget,**context)
        debt=(tick,target,d[2],d[3])
        if b is None:self._buckets[index]=(target,[debt])
        else:b[1].append(debt)
        self._count+=1
        return receipt('PERCEPTUAL_DEBT_STORED_MASKED',before,budget,**context,debt=list(debt))
