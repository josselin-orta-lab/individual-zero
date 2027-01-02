"""Static structural-only validation, no native allocation or engine call."""
import copy
import json
from pathlib import Path
import unittest
from tools import i3_structural_capacity_preview as P

ROOT=Path(__file__).resolve().parents[2]
PREVIEW=ROOT/"docs/research/studies/i3-dev-structural-capacity-preview-20270102/STRUCTURAL_PREVIEW.json"

class PreviewTests(unittest.TestCase):
    def fixture(self):
        return json.loads(PREVIEW.read_bytes())

    def test_exact_frozen_structural_preview(self):
        p=self.fixture()
        seen=P.verify(p)
        self.assertEqual(len(seen),320)
        self.assertEqual(P.H.set_sha(seen),P.CANDIDATE_SHA)
        self.assertEqual(p["known_origin_sequences"],1991)
        self.assertEqual(p["hypothetical_pairs_per_cell"],32)
        self.assertEqual(p["hypothetical_two_arm_units"],640)
        self.assertEqual(p["rejected_structural_attempts"],3)
        self.assertEqual(p["activation"],"NOT_AUTHORIZED")

    def test_scope_and_nonuniform_or_altered_profile_refused(self):
        p=self.fixture()
        for bad in (dict(p,status="AUTHORIZED"),dict(p,cells=p["cells"][:-1]),
                    dict(p,known_origin_sequences=1415)):
            with self.assertRaises(ValueError):
                P.verify(bad)
        q=copy.deepcopy(p)
        q["cells"][0]["origin_profiles"]["stable-low-prevalence"][0]^=1
        with self.assertRaises(ValueError):
            P.verify(q)

    def test_nonexact_historical_set_and_alternative_refused(self):
        p=self.fixture()
        with self.assertRaises(ValueError):
            P.verify(p,set())
        p["cells"][0]["alternative_capture_bits"][0]^=1
        with self.assertRaises(ValueError):
            P.verify(p)
