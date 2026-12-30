"""Unregistered experimental Mind decision consumer. NO run_life integration.

The pinned reference decide body is retained below, with explicit opt-in
private observation-epoch storage and a paid estimate used ONLY in the
already offered origin-water target branch mix after both native simulations.
No external time, future stock, profiler state, forced motor or learned claim.
Baseline mode executes the same copied reference path with no mechanism.
"""
from dataclasses import asdict
from i3.modules.mind import Mind
from i3.modules.body import CognitiveBudget,CognitiveWork,CognitiveFundingError,capacities,E,V,W,F,I
from i3.modules.cognitive_optional import offer_fixed_measurement,OptionalStatus

ORIGIN=(0,0);TARGET='goto-boire:0,0';CAPACITY=8;MIN_SUPPORT=2
PRIVATE_REFRESH=CognitiveWork(memory_items=2)
STORE=CognitiveWork(cycles=1,memory_items=4)
APPRAISAL=CognitiveWork(cycles=1)
SCAN=CognitiveWork(cycles=1,memory_items=2+3*CAPACITY)

def add(a,b):return CognitiveWork(*(getattr(a,k)+getattr(b,k) for k in ('cycles','simulated_steps','memory_items','replays')))
def need(ok,msg):
    if not ok:raise RuntimeError(msg)

class ExperimentalPersonalTransitionMind(Mind):
    """Bounded private state and single per-decision receipt; unregistered DEV."""
    def __init__(self,genome,life_seed,*,mode='reference',**kwargs):
        super().__init__(genome,life_seed,**kwargs)
        if mode not in ('reference','visible','masked'):raise ValueError('unknown engineering consumer mode')
        if mode!='reference' and (self.effect_readout!='full' or self.score_addend_mode!='normal' or self.simulation_mode!='reference'):
            raise ValueError('experimental fixture requires normal reference decision primitives')
        self.dev_mode=mode;self._personal_epoch=0;self._origin_stamp=None;self._transition_slots=[(0,False,False)]*CAPACITY;self._transition_cursor=0

    def _paid_refresh_memory(self,budget):
        # Called only after combined base/private admission and normal perception.
        previous=self._origin_stamp;epoch=self._personal_epoch+1
        visible=ORIGIN in self.visible;known=self.map.get(ORIGIN) is not None
        self._personal_epoch=epoch
        before=budget.work;status='NOT_DIRECTLY_VISIBLE';stored=None;bit=None
        if visible:
            bit=self.map[ORIGIN][0];need(type(bit) is bool and known,'invalid personal origin bit')
            # Always update the paid stamp; optional sample storage may decline.
            self._origin_stamp=(epoch,bit)
            if previous is None:status='NO_PRIOR_PAID_STAMP'
            elif budget.try_spend(STORE):
                gap=epoch-previous[0];need(gap>0,'nonpositive paid personal gap');row=(gap,previous[1],bit);self._transition_slots[self._transition_cursor]=row;self._transition_cursor=(self._transition_cursor+1)%CAPACITY;status='STORED';stored=list(row)
            else:status='STORE_UNFUNDED'
        else:
            self._origin_stamp=previous;need(known==(previous is not None),'personal origin memory diverged')
        return {'paid_epoch':epoch,'origin_visible':visible,'origin_known':known,'current_retained_bit':bit,'storage_status':status,'stored_transition':stored,'storage_before':asdict(before),'storage_after':asdict(budget.work)}

    def _paid_branch_estimate(self,budget,pr,urgency):
        """Actual expenditure before query/slot scan, same in masked and visible."""
        before=budget.work;body=budget.body;laws=budget.laws;entered=0;raw=None
        def request(rem,price):
            need(budget.work==add(before,APPRAISAL),'unpaid appraisal')
            e,v=price;relative=e/rem[E]+v/rem[V] if rem[E]>0 and rem[V]>0 else None
            return relative is not None and (1.-abs(2.*pr-1.))*urgency>relative
        def measure():
            nonlocal entered,raw
            need(entered==0 and budget.work==add(add(before,APPRAISAL),SCAN) and budget.body==body and budget.laws==laws,'invalid typed read expenditure')
            entered+=1;stamp=self._origin_stamp;need(stamp is not None,'nonvisible origin lacks stamp');gap=self._personal_epoch-stamp[0];need(gap>0 and type(stamp[1]) is bool,'age read requires nonvisible past observation');support=wet=0;count=0
            for age,previous,current in self._transition_slots:
                count+=1;match=(age,previous)==(gap,stamp[1]);support+=int(match);wet+=int(match and current)
            need(count==CAPACITY,'bounded scan differs');raw={'paid_epoch_gap':gap,'previous_bit':stamp[1],'support':support,'wet':wet,'probability':wet/support if support>=MIN_SUPPORT else None,'slots_inspected':count};return raw.copy()
        out=offer_fixed_measurement(budget,SCAN,request=request,measure=measure);need((out.status is OptionalStatus.MEASURED)==bool(entered),'measurement disposition differs');need(out.value==raw if entered else out.value is None,'optional result differs')
        delivered=raw['probability'] if entered and self.dev_mode=='visible' else None
        return (pr if delivered is None else delivered),{'status':out.status.name,'source_entered':bool(entered),'work_before':asdict(before),'work_after':asdict(budget.work),'baseline_p':pr,'personal_urgency':urgency,'raw_paid_estimate':raw,'delivered_p':delivered,'used_p':pr if delivered is None else delivered}

    def decide(self, cap, budget: CognitiveBudget):
        body = cap["body"]
        if tuple(body) != budget.body or budget.work != CognitiveWork():
            raise ValueError("fresh allowance must match the perceived body")
        self.last = None
        # Three block allocations: perception/memory service, option/model
        # preparation, and control/outcome bookkeeping. Not CPU instructions.
        slots = (len(self.buffer) + 2 * len(self.map) + len(self.effects.stats)
                 + len(self.tokens) + len(self.external) + len(self.acc)
                 + sum(len(v) for v in self.values) + 12
                 + len(cap["inventory"]) + sum(len(c[1]) for c in
                   (cap["here"], *cap["neighbors"]) if c is not None))
        candidate=self.dev_mode!='reference'
        receipt={'scope':'UNREGISTERED_DEV_DECISION_FIXTURE_ONLY','mode':self.dev_mode,'refresh':'NOT_RUN','target':'NOT_SCORED','world_settlement':'NOT_ESTABLISHED','body':list(body),'laws':budget.laws.as_dict()} if candidate else None
        base=CognitiveWork(cycles=3,memory_items=slots)
        admitted_bill=add(base,PRIVATE_REFRESH) if candidate else base
        if candidate:receipt['base_declared']=asdict(admitted_bill)
        if not budget.try_spend(admitted_bill):
            info = {"option": None, "funding": "NO_PROCESSING_BUDGET"}
            if self.observer_decision_diagnostics:
                info["observer"] = {
                    "offered_options": 0, "scored_options": 0,
                    "rejected_controls": 0, "decision_outcome": "no_processing_budget",
                    "offered_families": self._observer_option_families(()),
                    "scored_families": self._observer_option_families(()),
                    "pre_body": tuple(body), "score_witness": []}
            if candidate:
                receipt['refresh']='UNFUNDED';receipt['total_work']=asdict(budget.work);info['dev_personal_transition']=receipt
            return None, None, budget.work, info
        cycles, horizon, miss = capacities(body, self.n_base, self.h_max)
        inv = self.perceive(cap, miss)
        if candidate:
            receipt['refresh']='PAID';receipt['memory']=self._paid_refresh_memory(budget)
        opts = self.options(inv, body, horizon)
        if candidate:receipt['target']='TARGET_OFFERED_NOT_SCORED' if any(o[0]==TARGET for o in opts) else 'TARGET_NOT_OFFERED'
        observer_offered = len(opts)
        observer_families = (self._observer_option_families(o[0] for o in opts)
                             if self.observer_decision_diagnostics else None)
        # No privileged default when the budget covers only a subset.
        self._budget_rng.shuffle(opts)
        p_water, p_food = self._sources(inv)
        phi_now = self.feats(body)
        self._drift = self.drift()
        # Anticipated need: distress of channels without a known source, on the
        # body projected over the longest value horizon (capped at 255 steps).
        reach = min(255, int(1.0 / (1.0 - self.gammas[2])))
        ahead = [min(100.0, max(0.0, body[c] + reach * self._drift[0][c])) for c in range(5)]
        phi_ahead = self.feats(ahead)
        need_w = self.w[W] * phi_ahead[1 + W] * (1.0 - p_water)
        need_f = self.w[F] * phi_ahead[1 + F] * (1.0 - p_food)
        urgency = self.kappa0 + need_w + need_f
        # Personal base rate of resources per perceived cell (Laplace).
        seen = [c for c in self.map.values() if c is not None]
        p_res = (sum(1 for c in seen if c[0] or c[1]) + 1.0) / (len(seen) + 2.0)
        scored = []
        score_witness = [] if self.observer_decision_diagnostics else None
        sim_steps = 0
        for oid, plan, _ in opts:
            try:
                j, steps, u = self.simulate(body, plan, horizon, budget)
                first_forecast = (self._observer_first_forecast
                                  if self.observer_decision_diagnostics else None)
                sim_steps += steps
                if oid in self._presence:
                    # A plan is usable only when both branches were funded.
                    pr, travel = self._presence[oid]
                    j_fail, steps_fail, _ = self.simulate(body, travel, horizon, budget)
                    sim_steps += steps_fail
                    if candidate and oid==TARGET:
                        # Actual native branch simulation must reach the terminal
                        # resource step; shorter/dead prefix is not a consumer.
                        chunks=(len(travel)+horizon-1)//horizon
                        if ORIGIN in self.visible or self._origin_stamp is None:
                            receipt['target']='NOT_NONVISIBLE_KNOWN_ORIGIN'
                        elif steps<=chunks or steps_fail<chunks:
                            receipt['target']='RESOURCE_SIMULATION_UNREACHED'
                        else:
                            pr,q=self._paid_branch_estimate(budget,pr,phi_now[1+W]);q['success_return']=j;q['failure_return']=j_fail;q['baseline_mixed_return']=q['baseline_p']*j+(1.-q['baseline_p'])*j_fail;q['content_applied']=q['delivered_p'] is not None;receipt['target']='BRANCH_MIX_WITH_OPTIONAL_DISPOSITION';receipt['optional']=q
                    j = pr * j + (1.0 - pr) * j_fail
                    if candidate and oid==TARGET and receipt['target']=='BRANCH_MIX_WITH_OPTIONAL_DISPOSITION':receipt['optional']['consumed_mixed_return']=j
            except CognitiveFundingError:
                break  # Partial computation stays paid; no uncomputed score.
            # Need-relevant curiosity: only what could answer an unmet need is
            # boosted by that need; other uncertainty gets general curiosity.
            if oid.startswith("explorer:"):
                # Expected chance that the cells revealed there hold a resource.
                u = min(1.0, self._unknown[oid] * p_res)
                relevance = urgency
            elif any(k[0] == "boire" for k in plan):
                relevance = self.kappa0 + need_w
            elif any(k[0] == "manger" for k in plan):
                relevance = self.kappa0 + need_f
            else:
                relevance = self.kappa0
            # Both original addends are genuinely computed under the
            # unchanged funded decision loop, even when a P5c intervention
            # discards one AFTER computation, before action competition.
            curiosity = self.beta_u * u * relevance
            risk_penalty = 0.0
            if any(k[0] == "manger" for k in plan):
                # Prudence scales with the vulnerability of the threatened
                # channel: an unknown meal matters more when integrity is low.
                risk_penalty = -self.lambda_r * u * (
                    self.w[I] * phi_now[1 + I] + self.kappa0)
            use_curiosity = self.score_addend_mode not in (
                "discard_curiosity_bonus", "discard_both_bonus_terms")
            use_risk = self.score_addend_mode not in (
                "discard_risk_penalty", "discard_both_bonus_terms")
            bonus = (curiosity if use_curiosity else 0.0) + (
                risk_penalty if use_risk else 0.0)
            scored.append((oid, j + bonus))
            if self.observer_decision_diagnostics:
                # Audit values computed in the ORIGINAL paid score path.
                # Suppressed addends remain visible but not effective.
                score_witness.append({
                    "option": oid, "base_return": j,
                    "curiosity_bonus_computed": curiosity,
                    "risk_penalty_computed": risk_penalty,
                    "curiosity_bonus_applied": curiosity if use_curiosity else 0.0,
                    "risk_penalty_applied": risk_penalty if use_risk else 0.0,
                    "curiosity_risk_bonus": bonus, "total_score": j + bonus,
                    "uncertainty": u, "first_forecast": first_forecast})
        result=self._finalize_scored_decision(
            body=body, inv=inv, opts=opts, scored=scored,
            score_witness=score_witness, cycles=cycles, budget=budget,
            horizon=horizon, urgency=urgency,
            observer_offered=observer_offered,
            observer_families=observer_families)
        if candidate:receipt['total_work']=asdict(budget.work);result[3]['dev_personal_transition']=receipt
        return result
