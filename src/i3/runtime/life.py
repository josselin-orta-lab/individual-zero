"""Run one I3 life: (code, genome, world spec, life seed) -> one exact history.

No retry, no reset, no action after death. The per-step trace is laboratory
custody (spec 'traceability'), hashed in a chain; the mind never reads it.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import asdict
from hashlib import sha256
import json
import time

from i3.modules.body import CognitiveBudget, CognitiveWork
from i3.modules.genome import digest as genome_digest
from i3.runtime.provenance import build_manifest, digest
from i3.modules.mind import Mind
from i3.modules.world import World, WorldSpec

from i3.runtime.personal_transition_admission import POLICIES as PRIVATE_TRANSITION_POLICIES, TRUTH_MASKED_POLICY, ARRIVAL_TRUTH_MASKED_POLICY
from i3.runtime.personal_temporal_admission import POLICIES as TEMPORAL_POLICIES, TRUTH_MASKED_POLICY as TEMPORAL_TRUTH_POLICY, PROTOCOL as TEMPORAL_PROTOCOL
from i3.runtime.personal_marginal_admission import POLICIES as MARGINAL_POLICIES, TRUTH_MASKED_POLICY as MARGINAL_TRUTH_POLICY, PROTOCOL as MARGINAL_PROTOCOL
from i3.runtime.personal_feedback_admission import POLICIES as FEEDBACK_POLICIES, TRUTH_MASKED_POLICY as FEEDBACK_TRUTH_POLICY, PROTOCOL as FEEDBACK_PROTOCOL
from i3.runtime.personal_perceptual_feedback_admission import POLICIES as PERCEPTUAL_FEEDBACK_POLICIES, TRUTH_MASKED_POLICY as PERCEPTUAL_FEEDBACK_TRUTH_POLICY, PROTOCOL as PERCEPTUAL_FEEDBACK_PROTOCOL

REPLAY_GATE_POLICIES = {"p13_replay_gate_v1": "gate",
                        "p13_replay_gate_zero_perceived_cost_v1": "zero_perceived_cost",
                        "p13_replay_gate_random_equal_mean_v1": "random_equal_mean",
                        "p13_replay_gate_random_content_v1": "gate_random_content"}


def run_life(genome: dict, spec: WorldSpec, life_seed: int, horizon: int,
             *, keep_trace: bool = False,
             protocol: str = "UNREGISTERED_ENGINEERING",
             learning_mode: str = "normal",
             observer_mind_digest: bool = False,
             effect_readout: str = "full",
             observer_decision_diagnostics: bool = False,
             score_addend_mode: str = "normal",
             observer_resource_acquisition: bool = False,
             observer_full_competition: bool = False,
             observer_replay_water: bool = False,
             observer_realstate_content_fork: bool = False,
             observer_next_decision_replay: bool = False,
             decision_policy: str = "reference",
             admission=None) -> dict:
    started = time.perf_counter()
    if decision_policy not in (
            "reference", "local_information_v1", "reference_branch_memory_v1",
            "reference_opportunity_memory_v1",
            "reference_frontier_information_v1",
            "genomic_omega_frontier_information_v1",
            "personal_recurrence_candidate_g_v1",
            "personal_relevance_candidate_h_v1",
            "personal_shared_prior_candidate_i_v1",
            "personal_shared_prior_candidate_i_omega0_ablation_v1",
            "candidate_f_shadow_upper_cost_reference_controller_v1",
            *REPLAY_GATE_POLICIES, *PRIVATE_TRANSITION_POLICIES, *TEMPORAL_POLICIES, *MARGINAL_POLICIES, *FEEDBACK_POLICIES, *PERCEPTUAL_FEEDBACK_POLICIES):
        raise ValueError("unknown decision policy")
    if protocol==TEMPORAL_PROTOCOL and decision_policy not in TEMPORAL_POLICIES:
        raise PermissionError("temporal DEV protocol requires a guarded temporal policy")
    if protocol==MARGINAL_PROTOCOL and decision_policy not in MARGINAL_POLICIES:
        raise PermissionError("marginal DEV protocol requires a guarded marginal policy")
    if protocol==FEEDBACK_PROTOCOL and decision_policy not in FEEDBACK_POLICIES:
        raise PermissionError("feedback DEV protocol requires a guarded feedback policy")
    if protocol==PERCEPTUAL_FEEDBACK_PROTOCOL and decision_policy not in PERCEPTUAL_FEEDBACK_POLICIES:
        raise PermissionError("perceptual feedback DEV protocol requires a guarded perceptual feedback policy")
    admission_receipt = None
    if decision_policy in REPLAY_GATE_POLICIES:
        # ADR-0017/ADR-0019: a replay-gate life runs only with a guard-minted
        # ticket bound to this exact World; scientific cohorts fail closed in
        # the guard until an explicit owner lift.
        from i3.runtime.admission import verify as verify_admission
        admission_receipt = verify_admission(admission, spec)
    elif decision_policy in PRIVATE_TRANSITION_POLICIES:
        from i3.runtime.personal_transition_admission import Ticket, PROTOCOL as PRIVATE_PROTOCOL
        if type(admission) is not Ticket or protocol != PRIVATE_PROTOCOL:
            raise PermissionError("private DEV policy requires exact prospective admission")
        if keep_trace is not True or observer_decision_diagnostics is not True or observer_full_competition is not True:
            raise PermissionError("private DEV policy requires complete native and competition trace")
        if any((observer_resource_acquisition, observer_replay_water,
                observer_realstate_content_fork, observer_next_decision_replay)):
            raise PermissionError("private DEV policy forbids other observer interventions")
    elif decision_policy in TEMPORAL_POLICIES:
        from i3.runtime.personal_temporal_admission import Ticket as TemporalTicket
        if type(admission) is not TemporalTicket or protocol != TEMPORAL_PROTOCOL:
            raise PermissionError("temporal DEV policy requires exact prospective admission")
        if keep_trace is not True or observer_decision_diagnostics is not True or observer_full_competition is not True or observer_mind_digest is not True:
            raise PermissionError("temporal DEV policy requires full native trace and postmortem state digests")
        if any((observer_resource_acquisition, observer_replay_water, observer_realstate_content_fork, observer_next_decision_replay)):
            raise PermissionError("temporal DEV policy forbids other observer interventions")
    elif decision_policy in MARGINAL_POLICIES:
        from i3.runtime.personal_marginal_admission import Ticket as MarginalTicket
        if type(admission) is not MarginalTicket or protocol != MARGINAL_PROTOCOL:
            raise PermissionError("marginal DEV policy requires exact prospective admission")
        if keep_trace is not True or observer_decision_diagnostics is not True or observer_full_competition is not True or observer_mind_digest is not True:
            raise PermissionError("marginal DEV policy requires full native trace and postmortem state digests")
        if any((observer_resource_acquisition, observer_replay_water,
                observer_realstate_content_fork, observer_next_decision_replay)):
            raise PermissionError("marginal DEV policy forbids other observer interventions")
    elif decision_policy in FEEDBACK_POLICIES:
        from i3.runtime.personal_feedback_admission import Ticket as FeedbackTicket
        if type(admission) is not FeedbackTicket or protocol != FEEDBACK_PROTOCOL:
            raise PermissionError("feedback DEV policy requires exact prospective admission")
        if keep_trace is not True or observer_decision_diagnostics is not True or observer_full_competition is not True or observer_mind_digest is not True:
            raise PermissionError("feedback DEV policy requires full native trace and postmortem state digests")
        if any((observer_resource_acquisition, observer_replay_water,
                observer_realstate_content_fork, observer_next_decision_replay)):
            raise PermissionError("feedback DEV policy forbids other observer interventions")
    elif decision_policy in PERCEPTUAL_FEEDBACK_POLICIES:
        from i3.runtime.personal_perceptual_feedback_admission import Ticket as PerceptualFeedbackTicket
        if type(admission) is not PerceptualFeedbackTicket or protocol != PERCEPTUAL_FEEDBACK_PROTOCOL:
            raise PermissionError("perceptual feedback DEV policy requires exact prospective admission")
        if keep_trace is not True or observer_decision_diagnostics is not True or observer_full_competition is not True or observer_mind_digest is not True:
            raise PermissionError("perceptual feedback DEV policy requires full native trace and postmortem state digests")
        if any((observer_resource_acquisition, observer_replay_water,
                observer_realstate_content_fork, observer_next_decision_replay)):
            raise PermissionError("perceptual feedback DEV policy forbids other observer interventions")
    elif admission is not None:
        raise ValueError("admission tickets are only defined for guarded policies")
    if decision_policy != "reference" and (
            learning_mode != "normal" or effect_readout != "full" or
            score_addend_mode != "normal"):
        raise ValueError("experimental policy does not implement historical ablation modes")
    if learning_mode not in (
            "normal", "shadow_discard", "discard_effects",
            "discard_values", "discard_replay"):
        raise ValueError("unknown P4b/P5a learning intervention")
    if type(observer_mind_digest) is not bool:
        raise TypeError("observer_mind_digest must be bool")
    if type(observer_decision_diagnostics) is not bool:
        raise TypeError("observer_decision_diagnostics must be bool")
    if type(observer_resource_acquisition) is not bool:
        raise TypeError("observer_resource_acquisition must be bool")
    if type(observer_full_competition) is not bool:
        raise TypeError("observer_full_competition must be bool")
    if type(observer_replay_water) is not bool:
        raise TypeError("observer_replay_water must be bool")
    if type(observer_realstate_content_fork) is not bool:
        raise TypeError("observer_realstate_content_fork must be bool")
    if type(observer_next_decision_replay) is not bool:
        raise TypeError("observer_next_decision_replay must be bool")
    if observer_next_decision_replay and (
            decision_policy!="p13_replay_gate_random_content_v1"
            or learning_mode!="normal" or effect_readout!="full"
            or score_addend_mode!="normal" or observer_replay_water
            or observer_realstate_content_fork):
        raise PermissionError("next-decision replay observer requires isolated random-content GATE")
    if observer_realstate_content_fork and (
            decision_policy != "p13_replay_gate_random_content_v1"
            or learning_mode != "normal"
            or effect_readout != "full"
            or score_addend_mode != "normal"
            or observer_replay_water):
        raise PermissionError("realstate fork requires isolated random-content GATE")
    if observer_replay_water and decision_policy not in (
            "p13_replay_gate_v1", "p13_replay_gate_random_content_v1"):
        raise PermissionError("replay-water observer only on matched GATE content policies")
    if observer_replay_water and (
            learning_mode != "normal" or effect_readout != "full" or
            score_addend_mode != "normal"):
        raise PermissionError("replay-water observer forbids learning/decision ablations")
    if effect_readout not in (
            "full", "blind_predictions", "blind_action_predictions",
            "blind_sleep_forecast", "blind_sources", "blind_all",
            "action_agnostic_prior"):
        raise ValueError("unknown P5b effect readout")
    if score_addend_mode not in (
            "normal", "discard_curiosity_bonus", "discard_risk_penalty",
            "discard_both_bonus_terms"):
        raise ValueError("unknown P5c score addend intervention")
    if type(horizon) is not int or horizon < 1:
        raise ValueError("positive integer horizon required")
    manifest = build_manifest(genome, spec, life_seed, horizon, protocol)
    if decision_policy in PRIVATE_TRANSITION_POLICIES:
        from i3.runtime.personal_transition_admission import enter as enter_private
        admission_receipt = enter_private(admission, manifest, decision_policy)
        manifest["experimental_policy"] = {
            "name": decision_policy, "mode": PRIVATE_TRANSITION_POLICIES[decision_policy],
            "scope": "INTERNAL_DEV_NO_SCIENTIFIC_ADMISSION",
            "admission": admission_receipt}
        if decision_policy in (TRUTH_MASKED_POLICY, ARRIVAL_TRUTH_MASKED_POLICY):
            manifest["experimental_policy"]["truth_observer"] = "ORIGIN_PREDECISION_WORLD_BIT_EXTERNAL_ONLY_V1"
        if decision_policy == ARRIVAL_TRUTH_MASKED_POLICY:
            manifest["experimental_policy"]["arrival_observer"] = "FUNDED_ORIGIN_TRAVEL_OFFSET_EXTERNAL_ONLY_V1"

    if decision_policy in TEMPORAL_POLICIES:
        from i3.runtime.personal_temporal_admission import enter as enter_temporal, PULSE_LAW
        admission_receipt=enter_temporal(admission,manifest,decision_policy)
        manifest["experimental_policy"]={"name":decision_policy,"mode":TEMPORAL_POLICIES[decision_policy],"scope":"INTERNAL_DEV_NO_SCIENTIFIC_ADMISSION","admission":admission_receipt,"pulse_law":PULSE_LAW}
        if decision_policy==TEMPORAL_TRUTH_POLICY:
            manifest["experimental_policy"]["truth_observer"]="ORIGIN_PREDECISION_WORLD_BIT_EXTERNAL_ONLY_V1"
    if decision_policy in MARGINAL_POLICIES:
        from i3.runtime.personal_marginal_admission import enter as enter_marginal, PULSE_LAW
        admission_receipt=enter_marginal(admission,manifest,decision_policy)
        manifest["experimental_policy"]={"name":decision_policy,"mode":MARGINAL_POLICIES[decision_policy],"scope":"INTERNAL_DEV_NO_SCIENTIFIC_ADMISSION","admission":admission_receipt,"pulse_law":PULSE_LAW}
        if decision_policy==MARGINAL_TRUTH_POLICY:
            manifest["experimental_policy"]["truth_observer"]="ORIGIN_PREDECISION_WORLD_BIT_EXTERNAL_ONLY_V1"
    if decision_policy in FEEDBACK_POLICIES:
        from i3.runtime.personal_feedback_admission import enter as enter_feedback, PULSE_LAW
        admission_receipt=enter_feedback(admission,manifest,decision_policy)
        manifest["experimental_policy"]={"name":decision_policy,"mode":FEEDBACK_POLICIES[decision_policy],"scope":"INTERNAL_DEV_NO_SCIENTIFIC_ADMISSION","admission":admission_receipt,"pulse_law":PULSE_LAW}
        if decision_policy==FEEDBACK_TRUTH_POLICY:
            manifest["experimental_policy"]["truth_observer"]="ORIGIN_PREDECISION_WORLD_BIT_EXTERNAL_ONLY_V1"
    if decision_policy in PERCEPTUAL_FEEDBACK_POLICIES:
        from i3.runtime.personal_perceptual_feedback_admission import enter as enter_perceptual_feedback, PULSE_LAW, DEADLINE_LAW
        admission_receipt=enter_perceptual_feedback(admission,manifest,decision_policy)
        manifest["experimental_policy"]={"name":decision_policy,"mode":PERCEPTUAL_FEEDBACK_POLICIES[decision_policy],"scope":"INTERNAL_DEV_NO_SCIENTIFIC_ADMISSION","admission":admission_receipt,"pulse_law":PULSE_LAW,"deadline_law":DEADLINE_LAW}
        if decision_policy==PERCEPTUAL_FEEDBACK_TRUTH_POLICY:
            manifest["experimental_policy"]["truth_observer"]="ORIGIN_PREDECISION_WORLD_BIT_EXTERNAL_ONLY_V1"
    if decision_policy in REPLAY_GATE_POLICIES:
        manifest["experimental_policy"] = {
            "name": decision_policy, "mode": REPLAY_GATE_POLICIES[decision_policy],
            "protocol": "STAGE2_REPLAY_GATE", "admission": admission_receipt}
    if decision_policy == "local_information_v1":
        manifest["experimental_policy"] = {
            "name": decision_policy, "unknown": "stationary_zero_delta_v1",
            "episodic_partition": "half_td_half_effect_v1"}
    elif decision_policy == "reference_branch_memory_v1":
        manifest["experimental_policy"] = {
            "name": decision_policy,
            "score": "P1.3_reference_unchanged",
            "branch_memory": "global18_recent_personal_effects_v1",
            "td_memory": "P1.3_unchanged"}
    elif decision_policy == "reference_opportunity_memory_v1":
        manifest["experimental_policy"] = {
            "name": decision_policy,
            "score": "P1.3_reference_unchanged",
            "branch_memory": "global18_recent_personal_effects_v1",
            "opportunity_memory": "generic_onset_recurrence_latest3_v1",
            "opportunity_use": "STORAGE_ONLY_NOT_READ_BY_DECISION",
            "td_memory": "P1.3_unchanged"}
    elif decision_policy == "reference_frontier_information_v1":
        manifest["experimental_policy"] = {
            "name": decision_policy,
            "score": "predicted_distress_with_paid_frontier_water_information_v1",
            "old_addends": "curiosity_relevance_prudence_removed",
            "branch_memory": "global18_recent_personal_effects_v1",
            "td_memory": "P1.3_unchanged",
            "frontier_belief": "i3-frontier-actionable-belief/v1",
            "frontier_scope": "one_generic_new_cell_water_only",
            "food_information": "NOT_IMPLEMENTED",
            "multi_cell_joint_outcomes": "NOT_IMPLEMENTED"}
    elif decision_policy == "genomic_omega_frontier_information_v1":
        manifest["experimental_policy"] = {
            "name": decision_policy,
            "score": "candidate_f_genomic_omega_first_contact_then_personal_frontier_v1",
            "old_addends": "curiosity_relevance_prudence_removed",
            "simulation_mode": "candidate_f",
            "projection_accounting": "event_local_quadratic4",
            "first_contact_expectation": "genome_v4_omega_recent_rms_v1",
            "first_contact_kernel": "one_future_water_opportunity_v1",
            "post_contact": "personal_frontier_information_omega_free_v1",
            "branch_memory": "global18_recent_personal_effects_v1",
            "td_memory": "P1.3_unchanged",
            "frontier_scope": "one_generic_new_cell_water_only",
            "food_information": "NOT_IMPLEMENTED",
            "multi_cell_joint_outcomes": "NOT_IMPLEMENTED"}
    elif decision_policy == "personal_recurrence_candidate_g_v1":
        manifest["experimental_policy"] = {
            "name": decision_policy,
            "scope": "DEVELOPMENT_PILOT_NOT_STAGE1_GATE",
            "score":
                "personal_recurrence_information_with_decision_local_candidate_f_projection_v1",
            "old_addends": "curiosity_relevance_prudence_removed",
            "persistent_simulation_mode": "reference",
            "persistent_projection_accounting": "chunk_end",
            "active_simulation_mode": "candidate_f",
            "active_projection_accounting": "event_local_quadratic4",
            "first_contact_expectation":
                "paid_personal_onset_recurrence_omega0",
            "post_contact": "personal_frontier_information_omega_free_v1",
            "branch_memory": "global18_recent_personal_effects_v1",
            "opportunity_memory": "generic_onset_recurrence_latest3_v1",
            "omega_use": "NONE",
            "td_memory": "P1.3_unchanged",
            "frontier_scope": "one_generic_new_cell_water_only",
            "food_information": "NOT_IMPLEMENTED",
            "multi_cell_joint_outcomes": "NOT_IMPLEMENTED"}
    elif decision_policy == "personal_relevance_candidate_h_v1":
        manifest["experimental_policy"] = {
            "name": decision_policy,
            "scope": "DEVELOPMENT_PILOT_NOT_STAGE1_GATE",
            "architecture":
                "paid_relevance_probe_then_complete_final_decision_v1",
            "stage_a":
                "detached_personal_relevance_probe_fully_paid",
            "relevant_final":
                "complete_candidate_f_geometry_from_post_probe_body",
            "fallback_final":
                "complete_P1.3_from_post_probe_body",
            "score_sharing": "NONE_DOUBLE_COMPUTATION_INTENTIONAL",
            "persistent_simulation_mode": "reference",
            "persistent_projection_accounting": "chunk_end",
            "first_contact":
                "personal_recurrence_strict_relevance_omega0",
            "post_contact":
                "personal_actionable_belief_top_effect_relevance",
            "omega_use": "NONE",
            "branch_memory": "global18_recent_personal_effects_v1",
            "opportunity_memory": "generic_onset_recurrence_latest3_v1",
            "td_memory": "P1.3_unchanged",
            "frontier_scope": "one_generic_new_cell_water_only",
            "food_information": "NOT_IMPLEMENTED",
            "multi_cell_joint_outcomes": "NOT_IMPLEMENTED"}
    elif decision_policy == "personal_shared_prior_candidate_i_v1":
        manifest["experimental_policy"] = {
            "name": decision_policy,
            "scope": "DEVELOPMENT_SOFTWARE_GATE_NOT_STAGE1_LIVE_GATE",
            "architecture":
                "shared_prior_relevance_then_shared_competition_control_v1",
            "first_contact_prior":
                "genome_v4_omega_recent_personal_rms_v1",
            "perceived_first_contact":
                "all_unsupported_direct_resource_trials_common_candidate_f_matrix_v1",
            "imagined_first_contact":
                "personal_recurrence_water_future_opportunity_shared_omega_v1",
            "relevant_final":
                "shared_P1.3_competition_action_control_over_candidate_f_scores",
            "fallback_final":
                "complete_P1.3_base_scores_discard_both_bonus_terms",
            "post_contact":
                "candidate_h_1163_semantics_unchanged",
            "persistent_simulation_mode": "reference",
            "persistent_projection_accounting": "chunk_end",
            "branch_memory": "global18_recent_personal_effects_v1",
            "opportunity_memory": "generic_onset_recurrence_latest3_v1",
            "omega_use": "UNSUPPORTED_FIRST_CONTACT_ONLY",
            "td_memory": "P1.3_unchanged",
            "motor_authority": "P1.3_COMPETITION_AND_ACTION_CONTROL",
        }
    elif decision_policy == "personal_shared_prior_candidate_i_omega0_ablation_v1":
        manifest["experimental_policy"] = {
            "name": decision_policy,
            "scope": "DEVELOPMENT_60_61_SAME_GENOME_OMEGA0_CONTROL",
            "architecture":
                "shared_prior_relevance_then_shared_competition_control_v1",
            "candidate_class": "PersonalSharedPriorCandidateIMind",
            "native_genome_omega": genome["genes"]["omega"],
            "applied_first_contact_omega": 0.0,
            "omega_source": "SAME_GENOME_SOFTWARE_ABLATION",
            "omega_use": "UNSUPPORTED_FIRST_CONTACT_ONLY",
            "only_allowed_difference": "first_contact_omega_override_0.0",
            "fallback_final":
                "complete_P1.3_base_scores_discard_both_bonus_terms",
            "post_contact": "candidate_h_1163_semantics_unchanged",
            "persistent_simulation_mode": "reference",
            "persistent_projection_accounting": "chunk_end",
            "motor_authority": "P1.3_COMPETITION_AND_ACTION_CONTROL"}
    elif decision_policy == "candidate_f_shadow_upper_cost_reference_controller_v1":
        manifest["experimental_policy"] = {
            "name": decision_policy,
            "scope": "DEVELOPMENT_CAUSAL_FALSIFIER_NOT_STAGE1_GATE",
            "motor_authority": "P1.3_REFERENCE_ONLY",
            "decision_cost": "CANDIDATE_F_SHADOW_PLUS_P1.3_REFERENCE",
            "learning_cost":
                "P1.3_REFERENCE_PLUS_CANDIDATE_PRIVATE_STORE_IF_FUNDED",
            "cost_matching_claim": "UPPER_COST_NOT_EXACT_MATCH",
            "shadow_policy": "genomic_omega_frontier_information_v1",
            "shadow_common_state": "REALIGNED_TO_ACTUAL_P1.3_BEFORE_EACH_DECISION",
            "shadow_private_memory": "global18_recent_actual_P1.3_effects_v1",
            "reference_score": "P1.3_reference_unchanged"}
    manifest_id = digest(manifest)
    evidence_head = manifest_id
    totals = {c: {k: 0.0 for k in ("requested", "paid", "unpaid")}
              for c in ("energy", "vigilance")}
    shortfall_steps = 0
    private_transition_chain = None
    if decision_policy in PRIVATE_TRANSITION_POLICIES:
        from i3.runtime.personal_transition_observer import SettlementChain
        private_transition_chain = SettlementChain(manifest_id, admission_receipt)
    temporal_chain=None
    if decision_policy in TEMPORAL_POLICIES:
        from i3.runtime.personal_temporal_native_observer import TemporalSettlementChain
        temporal_chain=TemporalSettlementChain(manifest_id,admission_receipt)
    elif decision_policy in MARGINAL_POLICIES:
        from i3.runtime.personal_marginal_native_observer import MarginalSettlementChain
        temporal_chain=MarginalSettlementChain(manifest_id,admission_receipt)
    elif decision_policy in FEEDBACK_POLICIES:
        from i3.runtime.personal_feedback_native_observer import FeedbackSettlementChain
        temporal_chain=FeedbackSettlementChain(manifest_id,admission_receipt)
    elif decision_policy in PERCEPTUAL_FEEDBACK_POLICIES:
        from i3.runtime.personal_perceptual_feedback_native_observer import PerceptualFeedbackSettlementChain
        temporal_chain=PerceptualFeedbackSettlementChain(manifest_id,admission_receipt,spec.spawn)
    world = World(spec)
    origin_truth_observer = None
    if decision_policy in (TRUTH_MASKED_POLICY, ARRIVAL_TRUTH_MASKED_POLICY, TEMPORAL_TRUTH_POLICY, MARGINAL_TRUTH_POLICY, FEEDBACK_TRUTH_POLICY, PERCEPTUAL_FEEDBACK_TRUTH_POLICY):
        from i3.runtime.personal_transition_truth_observer import DetachedTruthObserver
        origin_truth_observer = DetachedTruthObserver({
            "manifest_id": manifest_id,
            "admission_receipt_sha256": digest(admission_receipt),
            "world_sha256": manifest["world_sha256"],
            "origin_world": list(spec.spawn)})
    arrival_observer = None
    if decision_policy == ARRIVAL_TRUTH_MASKED_POLICY:
        from i3.runtime.personal_transition_arrival_observer import DetachedArrivalObserver
        arrival_observer = DetachedArrivalObserver({
            "manifest_id": manifest_id,
            "admission_receipt_sha256": digest(admission_receipt),
            "world_sha256": manifest["world_sha256"],
            "origin_world": list(spec.spawn), "horizon": horizon})
    replay_water_observer = None
    if observer_replay_water:
        from i3.runtime.replay_water_observer import ReplayWaterObserver
        replay_water_observer = ReplayWaterObserver()
    resource_observer = None
    if observer_resource_acquisition:
        from i3.runtime.resource_observer import ResourceObserver
        resource_observer = ResourceObserver()
    mind_type = Mind
    mind_kwargs = {}
    if decision_policy == "local_information_v1":
        from i3.modules.information_mind import InformationMind
        mind_type = InformationMind
    elif decision_policy == "reference_branch_memory_v1":
        from i3.modules.reference_memory_mind import ReferenceBranchMemoryMind
        mind_type = ReferenceBranchMemoryMind
    elif decision_policy == "reference_opportunity_memory_v1":
        from i3.modules.reference_opportunity_memory_mind import (
            ReferenceOpportunityMemoryMind)
        mind_type = ReferenceOpportunityMemoryMind
    elif decision_policy == "reference_frontier_information_v1":
        from i3.modules.reference_frontier_information_mind import (
            ReferenceFrontierInformationMind)
        mind_type = ReferenceFrontierInformationMind
    elif decision_policy == "genomic_omega_frontier_information_v1":
        from i3.archive.stage1.modules.genomic_omega_frontier_information_mind import (
            GenomicOmegaFrontierInformationMind)
        mind_type = GenomicOmegaFrontierInformationMind
    elif decision_policy == "personal_recurrence_candidate_g_v1":
        from i3.archive.stage1.modules.personal_recurrence_candidate_g_mind import (
            PersonalRecurrenceCandidateGMind)
        mind_type = PersonalRecurrenceCandidateGMind
    elif decision_policy == "personal_relevance_candidate_h_v1":
        from i3.archive.stage1.modules.personal_relevance_candidate_h_mind import (
            PersonalRelevanceCandidateHMind)
        mind_type = PersonalRelevanceCandidateHMind
    elif decision_policy in (
            "personal_shared_prior_candidate_i_v1",
            "personal_shared_prior_candidate_i_omega0_ablation_v1"):
        from i3.archive.stage1.modules.personal_shared_prior_candidate_i_mind import (
            PersonalSharedPriorCandidateIMind)
        mind_type = PersonalSharedPriorCandidateIMind
        if decision_policy == (
                "personal_shared_prior_candidate_i_omega0_ablation_v1"):
            mind_kwargs["first_contact_omega_override"] = 0.0
    elif decision_policy == "candidate_f_shadow_upper_cost_reference_controller_v1":
        from i3.archive.stage1.modules.candidate_f_upper_cost_reference_controller import (
            CandidateFUpperCostReferenceController)
        mind_type = CandidateFUpperCostReferenceController
    elif decision_policy in PRIVATE_TRANSITION_POLICIES:
        from i3.modules.personal_transition_dev_mind import PersonalTransitionDevMind
        mind_type = PersonalTransitionDevMind
        mind_kwargs["mode"] = PRIVATE_TRANSITION_POLICIES[decision_policy]
    elif decision_policy in TEMPORAL_POLICIES:
        from i3.modules.personal_temporal_dev_mind import PersonalTemporalDevMind
        mind_type=PersonalTemporalDevMind
        mind_kwargs["mode"]=TEMPORAL_POLICIES[decision_policy]
    elif decision_policy in MARGINAL_POLICIES:
        from i3.modules.personal_marginal_dev_mind import PersonalMarginalDevMind
        mind_type=PersonalMarginalDevMind
        mind_kwargs["mode"]=MARGINAL_POLICIES[decision_policy]
    elif decision_policy in FEEDBACK_POLICIES:
        from i3.modules.personal_feedback_dev_mind import PersonalFeedbackDevMind
        mind_type=PersonalFeedbackDevMind
        mind_kwargs["mode"]=FEEDBACK_POLICIES[decision_policy]
    elif decision_policy in PERCEPTUAL_FEEDBACK_POLICIES:
        from i3.modules.personal_perceptual_feedback_dev_mind import PersonalPerceptualFeedbackDevMind
        mind_type=PersonalPerceptualFeedbackDevMind
        mind_kwargs["mode"]=PERCEPTUAL_FEEDBACK_POLICIES[decision_policy]
    elif decision_policy in REPLAY_GATE_POLICIES:
        from i3.modules.p13_replay_gate_mind import P13ReplayGateMind
        mind_type = P13ReplayGateMind
        mind_kwargs["mode"] = REPLAY_GATE_POLICIES[decision_policy]
    mind = mind_type(genome, life_seed, effect_readout=effect_readout,
                observer_decision_diagnostics=(observer_decision_diagnostics or
                                               observer_resource_acquisition or
                                               observer_full_competition),
                observer_full_competition=observer_full_competition,
                score_addend_mode=score_addend_mode,
                **mind_kwargs)
    realstate_fork_observer = None
    if observer_realstate_content_fork:
        from i3.runtime.realstate_content_fork_observer import (
            RealStateContentForkObserver)
        realstate_fork_observer = RealStateContentForkObserver(mind)
    next_decision_observer = None
    if observer_next_decision_replay:
        from i3.runtime.next_decision_replay_observer import (
            NextDecisionReplayObserver)
        next_decision_observer = NextDecisionReplayObserver(mind)
    head = sha256(json.dumps([genome_digest(genome), spec.name, life_seed, horizon],
                             separators=(",", ":")).encode()).hexdigest()
    trace = []
    competition_trace = [] if observer_full_competition else None
    actions: Counter = Counter()
    drinks = meals = 0
    first_drink = None
    elapsed = 0.0
    learning_updates = replays_done = inactive_steps = 0
    observer_counts = {
        "no_processing_budget": 0, "no_funded_score": 0,
        "control_rejected": 0, "action_admitted": 0,
        "offered_options": 0, "scored_options": 0,
        "rejected_controls": 0,
        "offered_families": {k: 0 for k in
            ("resource", "movement", "exploration", "rest")},
        "scored_families": {k: 0 for k in
            ("resource", "movement", "exploration", "rest")}}
    while world.t < horizon and not world.dead:
        t0 = time.perf_counter()
        allowance = CognitiveBudget(world.body, world.laws)
        capture = world.capture()
        if private_transition_chain is not None:
            private_transition_chain.before_decision(mind, world, capture)
        if temporal_chain is not None:
            temporal_chain.before_decision(mind,world,capture)
        if origin_truth_observer is not None:
            # Observer-only primitive, never added to capture or sent to Mind.
            truth_chain=temporal_chain if temporal_chain is not None else private_transition_chain
            origin_truth_observer.before(world, world.t + 1, truth_chain.pre)
        if next_decision_observer is not None:
            next_decision_observer.before_decision(capture,world.laws)
        action, param, work, info = mind.decide(capture, allowance)
        if private_transition_chain is not None:
            private_transition_chain.after_decision(mind, info)
        if temporal_chain is not None:
            temporal_chain.after_decision(mind,info)
        if arrival_observer is not None:
            # Observer-only offset from the already funded, scored plan. No
            # extra decision, capture, random draw, future state or policy input.
            arrival_observer.after_decision(mind, info, world.t + 1,
                                            private_transition_chain.pre)
        if next_decision_observer is not None:
            next_decision_observer.after_decision(action,param,work,info)
        if competition_trace is not None:
            from i3.runtime.competition_observer import capture_competition
            competition_trace.append(capture_competition(
                info=info, action=action, param=param, work=work,
                allowed=allowance, capture=capture))
        if replay_water_observer is not None:
            replay_water_observer.prepare(
                mind=mind, cap=capture, info=info, action=action, param=param)
        pending_resource = (resource_observer.prepare(
            cap=capture, mind=mind, info=info, action=action, param=param)
            if resource_observer is not None else None)
        if observer_decision_diagnostics:
            diagnostic = info["observer"]
            observer_counts[diagnostic["decision_outcome"]] += 1
            for item in ("offered_options", "scored_options", "rejected_controls"):
                observer_counts[item] += diagnostic[item]
            for kind in ("offered_families", "scored_families"):
                for family, value in diagnostic[kind].items():
                    observer_counts[kind][family] += value
        if work != allowance.work:
            raise ValueError("declared decision bill does not match consumed allowance")
        result = world.step(action, param, work)
        if temporal_chain is not None:
            # A settled physical turn advances the local passive pulse once.
            # Learning debits below do not advance it; no World time is passed.
            mind.after_temporal_body_settlement()
            temporal_chain.after_body(mind,world,result)
        if next_decision_observer is not None:
            next_decision_observer.after_outcome(result)
        before_learning = result["body"]
        learning = CognitiveBudget(before_learning, world.laws)
        replay_limit = None
        if not result["dead"] and mind.last is not None:
            # Included in the prepaid control block, not in a learning ablation.
            mind.observe_outcome(result)
            replay_limit = mind.prepare_learning(result, learning)
        if replay_limit is not None:
            post_audit = world.pay_cognition(learning.work)
            result["body"] = world.body
            # P4b: run exactly the prepaid outcome-model computation on
            # a detached mind, then discard its new learned state. The actual
            # mind still keeps ordinary perception, spatial beliefs and the
            # paid sensorimotor orientation update. No fictitious cognition
            # is billed: the shadow computation really executes.
            if learning_mode == "shadow_discard":
                from copy import deepcopy
                target = deepcopy(mind)
            else:
                target = mind
            # Development-only selective ablations: run the normal prepaid
            # computation first and restore only one targeted state component.
            # Costs are not manually adjusted, and paid sensorimotor/spatial
            # state is not rolled back.
            if learning_mode == "discard_effects":
                from copy import deepcopy
                preserved = deepcopy(mind.effects)
            elif learning_mode == "discard_values":
                preserved = [v[:] for v in mind.values]
            else:
                preserved = None
            if replay_water_observer is not None:
                replays = target.learn_from_outcome(
                    result, replay_limit=replay_limit,
                    replay_retention=True,
                    replay_observer=replay_water_observer.replay)
            elif realstate_fork_observer is not None or next_decision_observer is not None:
                # Explicit opt-in only. Legacy Minds keep the old call ABI.
                callback=(realstate_fork_observer.replay
                          if realstate_fork_observer is not None
                          else next_decision_observer.replay)
                replays = target.learn_from_outcome(
                    result, replay_limit=replay_limit,
                    replay_retention=True,
                    replay_observer=callback)
            else:
                replays = target.learn_from_outcome(
                    result, replay_limit=replay_limit,
                    replay_retention=(learning_mode != "discard_replay"))
            if learning_mode == "discard_effects":
                mind.effects = preserved
            elif learning_mode == "discard_values":
                mind.values = preserved
            if replays != replay_limit:
                raise RuntimeError("executed replay count differs from prepaid count")
            if next_decision_observer is not None:
                next_decision_observer.after_learning()
            learning_updates += 1
            replays_done += replays
        else:
            post_audit = {c: {k: 0.0 for k in ("requested", "paid", "unpaid")}
                          for c in totals}
        phases = {
            "decision": {"work": asdict(work), "accounting": result["cognitive_accounting"],
                         "body_before": list(allowance.body),
                         "body_after_debit": list(allowance.remaining)},
            "learning": {"work": asdict(learning.work), "accounting": post_audit,
                         "body_before": list(before_learning),
                         "body_after_debit": list(world.body)},
        }
        if replay_water_observer is not None:
            replay_water_observer.commit(
                mind=mind, world=world, result=result,
                replay_limit=replay_limit, post_audit=post_audit)
        if resource_observer is not None:
            resource_observer.commit(
                pending_resource, world=world, physical_body=before_learning,
                dead=result["dead"], phases=phases)
        accounting = {c: {k: result["cognitive_accounting"][c][k] + post_audit[c][k]
                           for k in totals[c]} for c in totals}
        work = CognitiveWork(*(getattr(work, k) + getattr(learning.work, k)
                               for k in ("cycles", "simulated_steps", "memory_items", "replays")))
        shortfall_steps += any(accounting[c]["unpaid"] > 1e-12 for c in totals)
        for channel in totals:
            for key in totals[channel]:
                totals[channel][key] += accounting[channel][key]
        elapsed += time.perf_counter() - t0
        actions[action if action is not None else "physical_inactivity"] += 1
        inactive_steps += action is None
        if action == "boire":
            drinks += 1
            first_drink = first_drink or world.t
        elif action == "manger":
            meals += 1
        record = {"t": world.t, "action": action, "param": param,
                  "option": info["option"], "body": list(result["body"]),
                  "pos": list(world.pos), "dead": list(result["dead"])}
        head = sha256((head + json.dumps(record, separators=(",", ":"),
                                         sort_keys=True)).encode()).hexdigest()
        evidence_head = digest({"previous": evidence_head, "record": record,
                                "work": asdict(work), "accounting": accounting,
                                "funding_phases": phases})
        if private_transition_chain is not None:
            private_transition_chain.after_settlement(mind, world, info, world.t, evidence_head)
        if temporal_chain is not None:
            temporal_chain.after_settlement(mind,world,info,world.t,evidence_head)
        if origin_truth_observer is not None:
            truth_chain=temporal_chain if temporal_chain is not None else private_transition_chain
            origin_truth_observer.after(truth_chain.rows[-1], world.t)
        if arrival_observer is not None:
            arrival_observer.after(private_transition_chain.rows[-1], world.t)
        if keep_trace:
            record["cognitive_work"] = asdict(work)
            record["cognitive_accounting"] = accounting
            record["funding_phases"] = phases
            record["info"] = info
            trace.append(record)
    steps = world.t
    out = {
        "manifest": manifest, "manifest_id": manifest_id,
        "evidence_head": evidence_head,
        "cognitive_accounting": {"schema": "i3-cognitive-funding/v2",
                                 "totals": totals, "shortfall_steps": shortfall_steps,
                                 "pending_replays": 0, "pending_energy": 0.0,
                                 "pending_vigilance": 0.0,
                                 "learning_updates": learning_updates,
                                 "replays_executed": replays_done,
                                 "inactive_steps": inactive_steps,
                                 "status": "SETTLED_FOR_DECLARED_WORK"},
        "world": spec.name, "life_seed": life_seed, "horizon": horizon,
        "genome": genome_digest(genome),
        "steps_lived": steps,
        "terminal": "dead" if world.dead else "censored",
        "death_causes": list(world.dead),
        "drinks": drinks, "meals": meals, "first_drink_step": first_drink,
        "actions": dict(sorted(actions.items())),
        "final_body": [round(x, 6) for x in world.body],
        "mean_step_ms": round(1000.0 * elapsed / max(1, steps), 4),
        "trace_head": head,
    }
    if decision_policy in REPLAY_GATE_POLICIES:
        r_hat, m_hat, horizon_of_use = mind.gate_inputs()
        out["experimental_policy"] = dict(manifest["experimental_policy"])
        out["admission"] = dict(admission_receipt)
        out["replay_gate"] = {
            "mode": mind.replay_gate_mode,
            "decisions_total": mind.decisions_total,
            "audited_decisions": mind.audited_decisions,
            "relevant_decisions": mind.relevant_decisions,
            "sleep_steps_seen_by_gate": mind.sleep_steps,
            "final_r_hat": r_hat, "final_m_hat": m_hat, "final_H": horizon_of_use,
            "last_gate": mind.last_gate,
        }
        if decision_policy == "p13_replay_gate_random_content_v1":
            out["replay_gate"]["random_content"] = {
                "policy": "i3-stage2-1-gate-count-random-content-v1",
                "count_rule": "EXACT_ORIGINAL_GATE",
                "selection_rule": "LIFE_SEEDED_UNIFORM_HMAC_MEMORY_INDICES",
                "lived_sleep_ordinals": mind.content_sleep_ordinal,
                "paid_replay_opportunities": mind.content_replay_opportunities,
                "selected_replays_paid": mind.content_replays_executed,
                "distinct_from_priority_subsets":
                    mind.content_subsets_distinct_from_priority,
            }
        if decision_policy == "p13_replay_gate_random_equal_mean_v1":
            out["replay_gate"]["random_schedule"] = {
                "policy": "i3-stage2-1-random-equal-mean-v1",
                "draws_funded": mind.random_schedule_draws,
                "nominal_replays_scheduled": mind.random_nominal_replays,
                "eligible_replays_scheduled": mind.random_eligible_replays,
                "actual_replays_paid": replays_done,
                "lived_sleep_ordinals": mind._random_sleep_ordinal,
                "mean_numerator": 5532,
                "mean_denominator": 867,
            }
    if decision_policy == "local_information_v1":
        out["experimental_policy"] = dict(manifest["experimental_policy"])
        out["personal_effect_memory"] = {
            "capacity": mind.personal._samples.maxlen,
            "retained": len(mind.personal._samples),
            "recorded": mind.personal_records,
            "td_capacity": mind.m_max,
            "td_retained": len(mind.buffer)}
        if observer_mind_digest:
            out["personal_outcomes_sha256"] = digest(
                [asdict(s) for s in mind.personal._samples])
    elif decision_policy in (
            "reference_branch_memory_v1", "reference_opportunity_memory_v1",
            "reference_frontier_information_v1",
            "genomic_omega_frontier_information_v1",
            "personal_recurrence_candidate_g_v1",
            "personal_relevance_candidate_h_v1",
            "personal_shared_prior_candidate_i_v1",
            "personal_shared_prior_candidate_i_omega0_ablation_v1",
            "candidate_f_shadow_upper_cost_reference_controller_v1"):
        out["experimental_policy"] = dict(manifest["experimental_policy"])
        out["branch_effect_memory"] = {
            "capacity": mind.branch_memory._samples.maxlen,
            "retained": len(mind.branch_memory._samples),
            "recorded": mind.branch_records,
            "td_capacity": mind.m_max,
            "td_retained": len(mind.buffer)}
        if decision_policy == "reference_opportunity_memory_v1":
            out["opportunity_recurrence_memory"] = {
                "schema": "i3-opportunity-recurrence-runtime-summary/v1",
                "recorded": mind.opportunity_records,
                "snapshot": mind.opportunity_memory.snapshot(),
                "decision_use": "STORAGE_ONLY_NOT_READ_BY_DECISION"}
        if decision_policy == "personal_recurrence_candidate_g_v1":
            if hasattr(mind, "first_contact_omega"):
                raise RuntimeError(
                    "Candidate-G runtime pilot acquired genomic omega")
            if (mind.simulation_mode, mind.projection_accounting) != (
                    "reference", "chunk_end"):
                raise RuntimeError(
                    "Candidate-G persistent projector leaked")
            out["opportunity_recurrence_memory"] = {
                "schema": "i3-opportunity-recurrence-runtime-summary/v1",
                "recorded": mind.opportunity_records,
                "snapshot": mind.opportunity_memory.snapshot(),
                "decision_use": "FIRST_CONTACT_PERSONAL_SUPPORT_ONLY"}
            out["frontier_information"] = {
                "scope": "one_generic_new_cell_water_only",
                "belief_queries": mind.frontier_belief_queries,
                "actionable_water_queries": mind.actionable_water_queries,
                "frontier_options_scored": mind.frontier_options_scored,
                "positive_information_options":
                    mind.positive_information_options,
                "first_contact_queries": mind.first_contact_queries,
                "first_contact_options_scored":
                    mind.first_contact_options_scored,
                "positive_first_contact_options":
                    mind.positive_first_contact_options,
                "post_contact_queries": mind.post_contact_queries,
                "recurrence_supported_decisions":
                    mind.recurrence_supported_decisions,
                "information_active_decisions":
                    mind.information_active_decisions,
                "reference_only_decisions":
                    mind.reference_only_decisions,
                "persistent_simulation_mode": mind.simulation_mode,
                "persistent_projection_accounting":
                    mind.projection_accounting,
                "omega_source": "NONE_PERSONAL_RECURRENCE_ONLY",
                "food_information": "NOT_IMPLEMENTED",
                "multi_cell_joint_outcomes": "NOT_IMPLEMENTED"}
        if decision_policy == "personal_relevance_candidate_h_v1":
            if hasattr(mind, "first_contact_omega"):
                raise RuntimeError(
                    "Candidate-H runtime pilot acquired genomic omega")
            if (mind.simulation_mode, mind.projection_accounting) != (
                    "reference", "chunk_end"):
                raise RuntimeError(
                    "Candidate-H persistent projector leaked")
            out["opportunity_recurrence_memory"] = {
                "schema": "i3-opportunity-recurrence-runtime-summary/v1",
                "recorded": mind.opportunity_records,
                "snapshot": mind.opportunity_memory.snapshot(),
                "decision_use":
                    "FIRST_CONTACT_RELEVANCE_SUPPORT_ONLY"}
            out["candidate_h_relevance"] = {
                "schema": "i3-candidate-h-runtime-summary/v1",
                "probes": mind.relevance_probes,
                "probe_unfunded": mind.relevance_probe_unfunded,
                "candidate_f_final": mind.relevance_candidate_final,
                "p13_final": mind.relevance_reference_final,
                "persistent_simulation_mode": mind.simulation_mode,
                "persistent_projection_accounting":
                    mind.projection_accounting,
                "omega_source": "NONE_PERSONAL_ONLY",
                "score_sharing":
                    "NONE_DOUBLE_COMPUTATION_INTENTIONAL"}
        if decision_policy in (
                "personal_shared_prior_candidate_i_v1",
                "personal_shared_prior_candidate_i_omega0_ablation_v1"):
            if (mind.simulation_mode, mind.projection_accounting) != (
                    "reference", "chunk_end"):
                raise RuntimeError(
                    "Candidate-I persistent projector leaked")
            out["opportunity_recurrence_memory"] = {
                "schema": "i3-opportunity-recurrence-runtime-summary/v1",
                "recorded": mind.opportunity_records,
                "snapshot": mind.opportunity_memory.snapshot(),
                "decision_use":
                    "IMAGINED_FIRST_CONTACT_SUPPORT_AND_POSTCONTACT_STORAGE"}
            out["candidate_i"] = {
                "schema": "i3-candidate-i-runtime-summary/v1",
                "first_contact_decisions":
                    mind.candidate_i_first_contact_decisions,
                "relevant_final":
                    mind.candidate_i_relevant_final,
                "base_fallback_final":
                    mind.candidate_i_base_fallback_final,
                "probe_unfunded":
                    mind.candidate_i_probe_unfunded,
                "first_contact_omega":
                    mind.first_contact_omega,
                "omega_source":
                    mind.first_contact_omega_source,
                "persistent_simulation_mode":
                    mind.simulation_mode,
                "persistent_projection_accounting":
                    mind.projection_accounting,
                "post_contact":
                    "CANDIDATE_H_1163_UNCHANGED",
                "motor_authority":
                    "P1.3_COMPETITION_AND_ACTION_CONTROL"}
            if decision_policy == (
                    "personal_shared_prior_candidate_i_omega0_ablation_v1"):
                if mind.first_contact_omega != 0.0:
                    raise RuntimeError(
                        "Candidate-I omega0 runtime control leaked native omega")
                out["candidate_i"].update({
                    "native_genome_omega": genome["genes"]["omega"],
                    "applied_first_contact_omega": 0.0,
                    "omega_source": "SAME_GENOME_SOFTWARE_ABLATION",
                    "omega_ablation": "FIRST_CONTACT_ONLY_SAME_GENOME"})
        if decision_policy == "reference_frontier_information_v1":
            out["frontier_information"] = {
                "scope": "one_generic_new_cell_water_only",
                "belief_queries": mind.frontier_belief_queries,
                "actionable_water_queries": mind.actionable_water_queries,
                "frontier_options_scored": mind.frontier_options_scored,
                "positive_information_options": mind.positive_information_options,
                "food_information": "NOT_IMPLEMENTED",
                "multi_cell_joint_outcomes": "NOT_IMPLEMENTED"}
        if decision_policy == "genomic_omega_frontier_information_v1":
            out["frontier_information"] = {
                "scope": "one_generic_new_cell_water_only",
                "belief_queries": mind.frontier_belief_queries,
                "actionable_water_queries": mind.actionable_water_queries,
                "frontier_options_scored": mind.frontier_options_scored,
                "positive_information_options": mind.positive_information_options,
                "first_contact_queries": mind.first_contact_queries,
                "first_contact_options_scored": mind.first_contact_options_scored,
                "positive_first_contact_options":
                    mind.positive_first_contact_options,
                "post_contact_queries": mind.post_contact_queries,
                "first_contact_omega": mind.first_contact_omega,
                "omega_use": "FIRST_CONTACT_ONLY_UNSUPPORTED_DRINK",
                "simulation_mode": mind.simulation_mode,
                "projection_accounting": mind.projection_accounting,
                "food_information": "NOT_IMPLEMENTED",
                "multi_cell_joint_outcomes": "NOT_IMPLEMENTED"}
        if decision_policy == "candidate_f_shadow_upper_cost_reference_controller_v1":
            out["candidate_f_cost_control"] = {
                "schema": "candidate_f_shadow_upper_cost_reference_controller_v1",
                "motor_authority": "P1.3_REFERENCE_ONLY",
                "decision_cost":
                    "CANDIDATE_F_SHADOW_PLUS_P1.3_REFERENCE",
                "learning_cost":
                    "P1.3_REFERENCE_PLUS_CANDIDATE_PRIVATE_STORE_IF_FUNDED",
                "cost_matching_claim": "UPPER_COST_NOT_EXACT_MATCH",
                "decisions": mind.decisions,
                "shadow_branch_commits": mind.shadow_branch_commits,
                "shadow_branch_retained": len(mind.branch_memory._samples),
                "shadow_first_contact_omega": mind.first_contact_omega,
                "shadow_first_contact_queries": mind.shadow.first_contact_queries,
                "shadow_frontier_options_scored":
                    mind.shadow.frontier_options_scored,
                "shadow_positive_information_options":
                    mind.shadow.positive_information_options,
                "common_state_authority": "P1.3_REFERENCE",
                "shadow_motor_authority": False}
        if observer_mind_digest:
            out["branch_outcomes_sha256"] = digest(
                [asdict(s) for s in mind.branch_memory._samples])
            if decision_policy in (
                    "reference_opportunity_memory_v1",
                    "personal_recurrence_candidate_g_v1",
                    "personal_relevance_candidate_h_v1",
                    "personal_shared_prior_candidate_i_v1"):
                out["opportunity_recurrence_sha256"] = digest(
                    mind.opportunity_memory.snapshot())
    if effect_readout != "full" or observer_decision_diagnostics:
        out["effect_readout"] = effect_readout
    if score_addend_mode != "normal" or observer_decision_diagnostics:
        out["score_addend_mode"] = score_addend_mode
    if observer_decision_diagnostics:
        out["observer_decision_diagnostics"] = dict(observer_counts)
    if resource_observer is not None:
        out["observer_resource_acquisition"] = resource_observer.report()
    if replay_water_observer is not None:
        out["observer_replay_water"] = replay_water_observer.report()
    if realstate_fork_observer is not None:
        out["observer_realstate_content_fork"] = (
            realstate_fork_observer.report())
    if next_decision_observer is not None:
        out["observer_next_decision_replay"] = (
            next_decision_observer.report())
    if competition_trace is not None:
        out["observer_full_competition"] = {
            "schema": "i3-p5e-full-paid-competition/v1",
            "status": "DEVELOPMENT_ONLY_EXTERNAL_WITNESS",
            "steps": competition_trace}
    if learning_mode != "normal" or observer_mind_digest:
        out["learning_intervention"] = learning_mode
        # Component ablations retain the base outcome pipeline and discard
        # only one declared learned substate; only full shadow_discard drops
        # the entire outcome update. This counter is pipeline executions,
        # NOT proof each individual learned component survived.
        out["retained_outcome_learning_updates"] = (
            learning_updates if learning_mode != "shadow_discard" else 0)
        out["shadow_discarded_outcome_updates"] = (
            learning_updates if learning_mode == "shadow_discard" else 0)
    if observer_mind_digest:
        # Observer-only postmortem/life-end signature. Never enters Mind.decide.
        # Tokens and locations are internal, relative to this individual's
        # first-person history; no external world schedule is exposed.
        effects = [[list(k), v] for k, v in
                   sorted(mind.effects.stats.items(), key=lambda item: repr(item[0]))]
        spatial = [[list(pos), hist] for pos, hist in sorted(mind.hist.items())]
        out["outcome_model_sha256"] = digest({
            "values": mind.values, "effects": effects,
            "buffer": list(mind.buffer)})
        out["spatial_beliefs_sha256"] = digest({
            "hist": spatial,
            "map": [[list(pos), cell] for pos, cell in sorted(mind.map.items())]})
        out["observer_internal_position"] = list(mind.pos)
    out["evidence_head"] = digest({"previous": evidence_head,
                                   "terminal": out["terminal"],
                                   "accounting": out["cognitive_accounting"]})
    if private_transition_chain is not None:
        out["experimental_policy"] = dict(manifest["experimental_policy"])
        out["private_transition_settlement"] = private_transition_chain.finish(
            out["evidence_head"], out["terminal"], steps)
    if temporal_chain is not None:
        out["experimental_policy"]=dict(manifest["experimental_policy"])
        temporal_key="private_perceptual_feedback_settlement" if decision_policy in PERCEPTUAL_FEEDBACK_POLICIES else ("private_feedback_settlement" if decision_policy in FEEDBACK_POLICIES else ("private_marginal_settlement" if decision_policy in MARGINAL_POLICIES else "private_temporal_settlement"))
        out[temporal_key]=temporal_chain.finish(out["evidence_head"],out["terminal"],steps)
    if origin_truth_observer is not None:
        truth_key=("private_perceptual_feedback_truth_witness" if decision_policy in PERCEPTUAL_FEEDBACK_POLICIES else ("private_feedback_truth_witness" if decision_policy in FEEDBACK_POLICIES else ("private_marginal_truth_witness" if decision_policy in MARGINAL_POLICIES else "private_temporal_truth_witness"))) if temporal_chain is not None else "private_origin_truth_witness"
        out[truth_key] = origin_truth_observer.finish(
            out["evidence_head"], out["terminal"], steps)
    if arrival_observer is not None:
        out["private_origin_arrival_witness"] = arrival_observer.finish(
            out["evidence_head"], out["terminal"], steps)
    if keep_trace:
        out["trace"] = trace
    out["run_elapsed_ms"] = round(1000.0 * (time.perf_counter() - started), 4)
    return out
