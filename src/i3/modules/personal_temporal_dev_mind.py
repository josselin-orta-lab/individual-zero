"""Draft internal DEV temporal masked Mind, not registered for native life.

The reference candidate's paid native scoring and competition are retained.
The adjacent-transition private mechanism is replaced rather than charged
in parallel. Only directly perceived origin stamps enter the paid memory.
No external time, future stock, detached witness, or motor intervention.
"""
from dataclasses import asdict
from i3.modules.mind import Mind
from i3.modules.body import CognitiveBudget,CognitiveWork,CognitiveFundingError,capacities,W,F,I
from i3.modules.personal_temporal_memory import PersonalTemporalMemory,add

ORIGIN=(0,0);TARGET='goto-boire:0,0'
# Additional paid base memory access for eligibility: whether a personal
# timestamped stamp exists. No actual clock read until the paid store/scan.
TEMPORAL_ELIGIBILITY=CognitiveWork(memory_items=1)

def need(ok,msg):
    if not ok:raise RuntimeError(msg)

class PersonalTemporalDevMind(Mind):
    def __init__(self,genome,life_seed,*,mode='masked',**kwargs):
        super().__init__(genome,life_seed,**kwargs)
        if mode!='masked' or self.effect_readout!='full' or self.score_addend_mode!='normal' or self.simulation_mode!='reference':
            raise ValueError('isolated masked temporal policy requires reference decision primitives')
        self.dev_mode=mode;self._temporal_memory=PersonalTemporalMemory()

    def _paid_refresh_memory(self,budget):
        before=asdict(budget.work)
        if ORIGIN in self.visible:
            bit=self.map[ORIGIN][0];need(type(bit) is bool,'directly perceived origin bit required')
            status=self._temporal_memory.store_visible(budget,bit)
        else:bit=None;status='NO_VISIBLE_OBSERVATION'
        return {'status':status,'visible_bit':bit,'work_before':before,'work_after':asdict(budget.work)}

    def _paid_branch_estimate(self,budget,pr,urgency,travel):
        before=asdict(budget.work)
        def read_route():
            need(type(travel) is list and 1<=len(travel)<=4096 and all(type(a) is tuple and a==('se_deplacer',) for a in travel),'exact paid target travel primitive required')
            return len(travel)
        result=self._temporal_memory.measure_masked(budget,pr,urgency,read_route)
        return {'status':result.status.name,'work_before':before,'work_after':asdict(budget.work),'baseline_p':result.baseline_p,'used_p':result.used_p,'raw_receipt':asdict(result.raw_receipt) if result.raw_receipt is not None else None}

    @staticmethod
    def _not_offered(budget):
        w=asdict(budget.work)
        return {'status':'NOT_OFFERED','work_before':w,'work_after':w,'baseline_p':None,'used_p':None,'raw_receipt':None}

    def after_temporal_body_settlement(self):
        """For a future authenticated native settlement adapter only."""
        self._temporal_memory.after_body_settlement()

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
        candidate=True
        receipt={'scope':'INTERNAL_DEV_PERSONAL_TEMPORAL_DECISION','mode':self.dev_mode,'refresh':'NOT_RUN','target':'NOT_SCORED','world_settlement':'NOT_ESTABLISHED','body':list(body),'laws':budget.laws.as_dict()} if candidate else None
        base=CognitiveWork(cycles=3,memory_items=slots)
        admitted_bill=add(base,TEMPORAL_ELIGIBILITY) if candidate else base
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
                receipt['refresh']='UNFUNDED';w=asdict(budget.work);receipt['storage']={'status':'NO_PROCESSING_BUDGET','visible_bit':None,'work_before':w,'work_after':w};receipt['query']=self._not_offered(budget);receipt['total_work']=w;info['dev_personal_temporal']=receipt
            return None, None, budget.work, info
        cycles, horizon, miss = capacities(body, self.n_base, self.h_max)
        inv = self.perceive(cap, miss)
        if candidate:
            receipt['refresh']='PAID';receipt['storage']=self._paid_refresh_memory(budget)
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
                        if ORIGIN in self.visible or self._temporal_memory._latest is None:
                            receipt['target']='NOT_NONVISIBLE_KNOWN_ORIGIN'
                        elif steps<=chunks or steps_fail<chunks:
                            receipt['target']='RESOURCE_SIMULATION_UNREACHED'
                        else:
                            q=self._paid_branch_estimate(budget,pr,phi_now[1+W],travel);need(q['used_p']==pr,'masked estimate cannot change branch mix');receipt['target']='BRANCH_MIX_WITH_OPTIONAL_DISPOSITION';receipt['query']=q;receipt['branch_mix']={'success_return':j,'failure_return':j_fail,'baseline_p':pr,'baseline_mixed_return':pr*j+(1.-pr)*j_fail,'content_applied':False,'success_steps':steps,'failure_steps':steps_fail,'travel_chunks':chunks,'simulation_horizon':horizon,'personal_urgency':phi_now[1+W]}
                    j = pr * j + (1.0 - pr) * j_fail
                    if candidate and oid==TARGET and receipt['target']=='BRANCH_MIX_WITH_OPTIONAL_DISPOSITION':receipt['branch_mix']['consumed_mixed_return']=j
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
        if candidate:
            if 'query' not in receipt:receipt['query']=self._not_offered(budget)
            receipt['total_work']=asdict(budget.work);result[3]['dev_personal_temporal']=receipt
        return result
