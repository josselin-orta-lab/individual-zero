"""Static evidence review checks, not a launch gate or authorization source."""
import hashlib
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]
DOC=ROOT/"docs/research/studies"
REVIEW=DOC/"i3-dev-next-distinct-readiness-20270102/READINESS.json"

def read(name,file):
    return json.loads((DOC/name/file).read_bytes())

class ReadinessReview(unittest.TestCase):
    def test_exact_pins_and_history(self):
        r=json.loads(REVIEW.read_bytes())
        self.assertEqual(len(r["evidence_blobs"]),9)
        for path,sha in r["evidence_blobs"].items():
            data=(ROOT/path).read_bytes()
            self.assertEqual(hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest(),sha)
        h=r["historical"]
        ledger=read("i3-internal-thirty-four-cohort-five-stops-ledger-20270101","COHORT_LEDGER.json")
        self.assertEqual((h["completed_cohorts"],h["stopped_reservations"],h["known_coordinates"]),
                         (ledger["totals"]["studies"],len(ledger["stopped_reservations"]),
                          ledger["known_consumed_coordinates"]))
        origin=read("i3-dev-structural-history-readback-20270102","HISTORY_REPORT.json")
        preview=read("i3-dev-structural-capacity-preview-20270102","STRUCTURAL_PREVIEW.json")
        self.assertEqual(h["known_48_capture_origin_schedules"],origin["full_declared_origin_sequences"])
        self.assertEqual(preview["known_origin_set_sha256"],origin["full_sequence_sha256"])
        self.assertEqual(h["structural_preview_sequences"],preview["candidate_origin_sequences"])
        self.assertEqual(h["preview_candidate_digest"],preview["candidate_origin_set_sha256"])
        self.assertEqual(preview["status"],"PREVIEW_ONLY_NO_RESERVATION")

    def test_label_availability_and_no_substitution(self):
        r=json.loads(REVIEW.read_bytes())
        h=r["historical"]
        s=read("i3-dev-frozen-four-settlement-support-20270102","SUPPORT_READBACK.json")["report"]["all"]
        a=read("i3-dev-frozen-label-agreement-20270102","AGREEMENT_REPORT.json")["all"]["window4"]
        self.assertEqual((h["four_prior_external_labels"],h["four_prior_personal_labels"]),
                         (s["window_external_support4"],s["window_personal_support4"]))
        self.assertEqual(h["external_only"],a["external_only"])
        self.assertEqual(h["four_prior_external_labels"]-h["four_prior_personal_labels"],h["external_only"])

    def test_historical_stop_and_hold_remain_distinct(self):
        r=json.loads(REVIEW.read_bytes())
        s=read("i3-internal-thirty-four-cohort-five-stops-ledger-20270101","STOP_REGISTRY.json")
        prior=r["last_stopped"]
        self.assertEqual((prior["commit"],prior["claim_commit"]),(s["stop_commit"],s["claim_commit"]))
        self.assertEqual(s["status"],"STOPPED_BEFORE_NATIVE_NO_RETRY")
        self.assertEqual(s["files"]["stopped-before-native/STOP_RECEIPT.json"]["sha256"],
                         "cb1351aa85dded64708395aff56b7d162a2e081feaf16799e7825208aeff3bf9")
        self.assertEqual((prior["native_lives"],prior["motor_ticks"],prior["postclaim_fetched_refs"]),(0,0,0))
        self.assertFalse(prior["retry"])
        self.assertFalse(prior["future_network_availability_established"])
        self.assertFalse(r["new_reservation_authorized_by_review"])
        self.assertFalse(r["global_freshness_established"])
        self.assertEqual(r["disposition"],"HOLD_BEFORE_NEW_NATIVE_RESERVATION")
        self.assertEqual(r["scientific_verdict"],"NOT_ISSUED")
        states={v["prerequisite"]:v["state"] for v in r["readiness"]}
        self.assertEqual(states["permitted_runner"],"BLOCKED_UNRESOLVED")
        self.assertEqual(states["new_native_plan"],"NOT_PREPARED")
        self.assertEqual(states["postclaim_transport"],"NOT_RUN")
        self.assertEqual(states["native_results_and_audit"],"NOT_RUN")
