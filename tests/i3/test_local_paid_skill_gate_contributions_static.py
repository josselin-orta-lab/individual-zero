"""Static synthetic gate contribution identities; no native evidence."""
import unittest
from fractions import Fraction as F
from tools.i3_local_skill_dev_fixture import shadow_gate_contributions as M
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev import reduce_shadow as R


def row(t,p,gate,personal=False,external=False):
    return {"token":f"{t}:{t+1}","issue":t,"target":t+1,"pre_tick_witness":gate,
            "native_probability":p,"shadow_probability":p if gate==R.FAVORABLE else "1/2",
            "shadow_status":"NATIVE_P" if gate==R.FAVORABLE else "ANALYST_CONSTANT_ON_REFUSAL",
            "source":t-1,"arrival_target":t+2,"gap":2,"support":2,
            "personal_status":"PERSONAL_PAID_TARGET_SETTLED" if personal is not None else "SELECTED_TARGET_DUE_NO_PERSONAL_SCORE:NOT_RUN",
            "personal_bit":personal,"external_bit":external}


class GateContributions(unittest.TestCase):
    def test_opposing_refusal_contributions_keep_full_pair_weights(self):
        # A has three labels; B has one. Each pair gets half total weight.
        rows=[("A",row(15,"3/4",R.NEGATIVE)),("A",row(17,"0",R.INSUFFICIENT)),
              ("A",row(19,"0",R.FAVORABLE)),("B",row(15,"0",R.INSUFFICIENT))]
        o=M.contribution(rows,"personal_bit");g=o["gates"]
        self.assertEqual(g[R.NEGATIVE]["shadow_minus_native_contribution"],"-5/96")
        self.assertEqual(g[R.INSUFFICIENT]["shadow_minus_native_contribution"],"1/6")
        self.assertEqual(g[R.FAVORABLE]["shadow_minus_native_contribution"],"0")
        self.assertEqual(o["full_equal_pair_shadow_minus_native"],"11/96")
        self.assertEqual(o["full_equal_pair_shadow_minus_constant"],"-1/24")
        self.assertEqual(g[R.INSUFFICIENT]["full_weight_mass"],"2/3")
        self.assertEqual(g[R.FAVORABLE]["full_weight_mass"],"1/6")
        self.assertEqual(o,M.contribution(list(reversed(rows)),"personal_bit"))

    def test_label_families_independent(self):
        rows=[("A",row(15,"3/4",R.NEGATIVE, None,False)),
              ("A",row(17,"0",R.INSUFFICIENT,False,False))]
        p=M.contribution(rows,"personal_bit");e=M.contribution(rows,"external_bit")
        self.assertEqual((p["observed_labels"],p["unobserved_selected_occurrences"]),(1,1))
        self.assertEqual((e["observed_labels"],e["unobserved_selected_occurrences"]),(2,0))
        self.assertEqual(p["full_equal_pair_shadow_minus_native"],"1/4")
        self.assertEqual(e["full_equal_pair_shadow_minus_native"],"-1/32")

    def test_absent_gate_zero_mass_but_no_labels_undefined(self):
        a=M.contribution([("A",row(15,"0",R.FAVORABLE))],"personal_bit")
        self.assertEqual(a["gates"][R.NEGATIVE]["full_weight_mass"],"0")
        self.assertEqual(a["full_equal_pair_shadow_minus_native"],"0")
        b=M.contribution([("A",row(15,"0",R.FAVORABLE,None))],"personal_bit")
        self.assertIsNone(b["full_equal_pair_shadow_minus_native"])
        self.assertTrue(all(g["full_weight_mass"] is None for g in b["gates"].values()))

    def test_bad_family_or_duplicate_refused(self):
        a=("A",row(15,"0",R.FAVORABLE))
        for rows,label in (([a,a],"personal_bit"),([a],"other")):
            with self.assertRaises(ValueError):M.contribution(rows,label)

    def test_full_roster_diagnostic_preserves_fixed_gate(self):
        pairs=[]
        for b in R.BLOCKS:
            for profile in R.PROFILES:
                for j in range(4):
                    selected=[row(15,"3/4",R.NEGATIVE),row(17,"3/4",R.NEGATIVE)]
                    selected += [row(t,"0",R.INSUFFICIENT) for t in (19,21,23,25)]
                    pairs.append({"pair":f"{b}/{profile}/{j}","block":b,"profile":profile,
                                  "registered":len(selected),"duplicates":0,"selected":selected})
        o=M.review(pairs,4)
        self.assertEqual((o["fixed_covered_comparisons"],o["fixed_passed_comparisons"]),(20,0))
        self.assertEqual(o["activation"],"NOT_AUTHORIZED")
        for c in o["cells"]:
            self.assertEqual(c["full_equal_pair_shadow_minus_native"],"1/16")
            self.assertEqual(c["gates"][R.NEGATIVE]["shadow_minus_native_contribution"],"-5/48")
            self.assertEqual(c["gates"][R.INSUFFICIENT]["shadow_minus_native_contribution"],"1/6")


if __name__=="__main__":
    unittest.main()
