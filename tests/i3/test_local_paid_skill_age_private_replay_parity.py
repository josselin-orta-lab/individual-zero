"""Parity against the existing explicit synthetic physical-event chain.

The frozen paired reader and supplied-age roster see the same synthetic
receipts. No World.step or native life; no policy or frozen source change.
"""
import copy
import unittest
from unittest.mock import patch
from fractions import Fraction
from i3.modules.world import World
from test_personal_perceptual_feedback_native_chain_draft import fixture, END
from tools.i3_local_skill_dev_fixture import shadow_skill_age_roster as A
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev import paired_shadow as P


def events(w, trace):
    return tuple((i,q["feedback"],q["storage"],q["query"],q["refresh"],
                  q["total_work"],x["relative_position"])
                 for i,(r,x) in enumerate(zip(trace,w["rows"]),1)
                 for q in (r["info"]["dev_personal_perceptual_feedback"],))


def compare(old, new):
    assert old["registered"] == new["registered_including_duplicates"]
    assert old["duplicates"] == new["registration_dispositions"][A.DUPLICATE]
    assert old["selected_pending"] == new["pending_at_supplied_boundary"]
    assert len(old["selected"]) == new["selected"]
    for x,y in zip(old["selected"],new["selected_roster"]):
        r,o,age = y["registration"],y["outcome"],y["prior_age_audit"]
        assert all(x[k] == r[k] for k in ("token","issue","target","pre_tick_witness",
                                         "native_probability","shadow_probability","shadow_status"))
        status = "TERMINAL_PENDING_NO_PERSONAL_SCORE" if o["status"] == A.PENDING else o["status"]
        assert x["personal_status"] == status
        assert x["personal_bit"] is o["actual_paid_bit"]
        assert age["before_tick"] == x["issue"]
        assert all(z["settlement_tick"] < x["issue"] for z in age["recent"])


class TestParity(unittest.TestCase):
    def both(self, **kw):
        with patch.object(World,"step",side_effect=AssertionError("not a native run")):
            w,t,h,truth,ctx = fixture(external=True,**kw)
        old = P.replay(w,w["context"],t,h,END,"censored",len(t))
        new = A.review(events(w,t),len(t))
        compare(old,new)
        return w,t,h,old,new

    def test_rich_supplied_chain_parity(self):
        _,_,_,old,new = self.both(rich=True)
        self.assertGreaterEqual(old["registered"],1)
        self.assertGreaterEqual(new["settled"],1)
        self.assertFalse(new["native_payment_established"])
        self.assertFalse(new["native_terminal_established"])

    def test_empty_and_unfunded_parity(self):
        for kw in ({},{"unfunded":True}):
            with self.subTest(kw=kw):
                _,_,_,old,new = self.both(**kw)
                self.assertEqual(old["registered"],0)
                self.assertEqual(new["selected_roster"],[])

    def test_external_join_never_rewrites_private_rows_or_age(self):
        _,_,_,old,new = self.both(rich=True)
        before = copy.deepcopy(new)
        xs = [{"t":z["issue"],"perceptual_target":z["target"],
               "perceptual_gap":z["gap"],"arrival_target":z["arrival_target"],
               "support":z["support"],"elapsed_gap":z["issue"]-z["source"],
               "wet":int(Fraction(z["native_probability"])*(z["support"]+2))-1,
               "actual_future_bit":False} for z in old["selected"] if z["target"]<=48]
        a=P.attach_external(old,xs,48)
        b=P.attach_external(old,[dict(x,actual_future_bit=True) for x in xs],48)
        c=P.attach_external(old,[dict(x,actual_future_bit=None) for x in xs],48)
        for joined in (a,b,c):
            self.assertEqual([{k:v for k,v in x.items() if k!="external_bit"} for x in joined],
                             old["selected"])
        self.assertEqual(new,before)
        self.assertTrue(all(x["external_bit"] is None for x in c))


if __name__ == "__main__":
    unittest.main()
