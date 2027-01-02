"""Cross-report invariants of the frozen DEV #35 evidence bridge, no new run."""
import hashlib
import json
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[2] / "docs/research/studies"
PINS = {
    "support": ("i3-dev-frozen-four-settlement-support-20270102/SUPPORT_READBACK.json", "6f469d8749366c8f9fe93306a7e200fa38f5346248266b74af85c9550310fe34"),
    "age": ("i3-dev-frozen-four-settlement-age-20270102/AGE_REPORT.json", "3d32958b155941a94ebe70484866a6ff2face397baa96646381d72a97850118b"),
    "funnel": ("i3-dev-frozen-four-settlement-funnel-20270102/FUNNEL_REPORT.json", "db7eb3bc49a1e21de67bb07d4db7329cca1db7d45ed4b8cc0df15557d302f8e7"),
    "disposition": ("i3-dev-frozen-four-settlement-dispositions-20270102/DISPOSITION_REPORT.json", "2179283a9ed078f726af3d8fc8a7f306fe4399e101b6d0782840a951722e3f79"),
    "work": ("i3-dev-retained-paid-frozen-coverage-load-20270102/COVERAGE_LOAD.json", "30ded1c37a8ce6a4740381d5a12891a809246e1c3724aafe8b88ec192f6f30b0"),
    "stop": ("i3-internal-thirty-four-cohort-five-stops-ledger-20270101/STOP_REGISTRY.json", "0e89a968b8063b2fa7e23b8a55ca46aa864d89ff39a46baa5b3d57403b62d6f9"),
}
METHOD = "i3-native-personal-perceptual-local-paid-skill-distinct-post-stop-dev-20270101/READOUT_METHOD.md"


def cells(report):
    result = {(x["block"], x["profile"]):x for x in report["cells"]}
    if len(result) != len(report["cells"]) or len(result) != 10:
        raise ValueError("exact ten unique cell margins")
    return result


class EvidenceBridge(unittest.TestCase):
    def setUp(self):
        self.v = {}
        for k,(p,pin) in PINS.items():
            raw = (BASE / p).read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(),pin)
            value = json.loads(raw)
            self.v[k] = value["report"] if k in ("support","disposition") else value

    def test_exact_common_source_and_scope(self):
        s,a,f,d,w = (self.v[k] for k in ("support","age","funnel","disposition","work"))
        self.assertEqual(s["source_sha256"],d["source_sha256"])
        self.assertEqual(a["source_sha256"],PINS["support"][1])
        self.assertEqual(f["source_sha256"],PINS["support"][1])
        self.assertEqual(d["support_sha256"],PINS["support"][1])
        for r in (s,a,f,d,w):
            self.assertEqual(r["scientific_verdict"],"NOT_ISSUED")
            self.assertEqual(r["activation"],"NOT_AUTHORIZED")
        self.assertFalse(w["occurrence_join_established"])
        self.assertFalse(w["future_price_established"])

    def test_all_ten_cell_margins_reconcile(self):
        s,a,f,d,w = (cells(self.v[k]) for k in ("support","age","funnel","disposition","work"))
        self.assertTrue(all(set(x)==set(s) for x in (a,f,d,w)))
        for key,x in s.items():
            ac,fc,dc,wc = a[key],f[key],d[key]["counts"],w[key]
            self.assertEqual(fc["assigned_pairs"],16)
            self.assertEqual(sum(fc["stages"].values()),16)
            self.assertEqual(wc["registered"],x["registered"])
            self.assertEqual(wc["settled"],x["registered_SETTLED_PERSONAL_PAID_CAPTURE"])
            self.assertEqual(sum(y["registered"] for y in dc.values()),x["registered"])
            self.assertEqual(sum(y["selected"] for y in dc.values()),x["earliest_selected_all"])
            self.assertEqual(sum(y["window"] for y in dc.values()),x["window_selected"])
            self.assertEqual(sum(y["supported_window"] for y in dc.values()),x["window_support4"])
            for family in ("external","personal"):
                self.assertEqual(ac[family]["supported_occurrences"],x[f"window_{family}_support4"])
                self.assertEqual(ac[family]["supported_pairs"],x[f"window_{family}_support4_pairs"])
                self.assertEqual(fc[f"{family}_support_pairs"],x[f"window_{family}_support4_pairs"])
        # Registration and settlement margins agree, not a row-level cost join.

    def test_stop_not_evidence_or_replay(self):
        self.assertEqual(self.v["stop"]["status"],"STOPPED_BEFORE_NATIVE_NO_RETRY")
        self.assertEqual(self.v["stop"]["stop_commit"],"19ef0faf42faf486828139ef47cac2f9cc285fbf")
        self.assertEqual(hashlib.sha256((BASE/METHOD).read_bytes()).hexdigest(),
                         "bb09be2fac759c8edcba684035478361f986c35ea6f96bf3301e3a4ae96c7ecf")


if __name__ == "__main__":
    unittest.main()
