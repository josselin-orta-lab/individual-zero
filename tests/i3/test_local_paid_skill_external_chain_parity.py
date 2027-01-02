"""Feed the supplied physical-event fixture into the full opportunity guard.

No actual life or motor. The detached observer bit is taken from the linked
supplied truth chain, not inferred from a personal bit or scheduled future.
No frozen #37 source changes or claimed external independence.
"""
from fractions import Fraction
import unittest
from i3.runtime.personal_perceptual_feedback_native_cold import cold_verify
from i3.runtime.personal_transition_truth_observer import cold_verify as verify_truth
from test_local_paid_skill_four_support_chain import supplied_chain, END, TARGETS
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev import paired_shadow as P
from tools.i3_local_skill_dev_fixture import external_opportunity_roster as R


def projected(dry=(),horizon=28):
    w,trace,heads,truth,ctx=supplied_chain(dry,horizon)
    proof=cold_verify(w,w["context"],trace,heads,END,"censored",horizon)
    verify_truth(truth,ctx,w["rows"],END,"censored",horizon)
    private=P.replay(w,w["context"],trace,heads,END,"censored",horizon)
    queries=[]
    ext=[]
    oldext=[]
    for i,(r,s) in enumerate(zip(trace,w["rows"],strict=True),1):
        q=r["info"]["dev_personal_perceptual_feedback"]
        if q["query"]["status"]!="MEASURED":
            continue
        v=q["query"]["raw_receipt"]
        n,wet=v["support"],v["wet"]
        source=i-v["elapsed_gap"]
        arrival=i+v["planned_moves"]
        dist=sum(abs(x) for x in s["relative_position"])
        target=arrival-1 if dist>=2 and v["planned_moves"]==dist else None
        defined=target is not None and n>=2
        p=str(Fraction(wet+1,n+2)) if defined else None
        queries.append({"issue":i,"source":source,"arrival":arrival,"target":target,
                        "support":n,"defined":defined,"native_probability":p,
                        "registration_status":q["feedback"]["register"]["status"]})
        if not defined or target>48:
            continue
        if target>horizon:
            bit,status=None,R.BEYOND_TERMINAL
        else:
            primitive=truth["rows"][target-1]["primitive"]
            assert primitive["t"]==target
            bit=primitive["origin_wet"]
            status=R.OBSERVED if primitive["status"]=="OBSERVED_PREDECISION_WORLD_BIT" else R.UNAVAILABLE
        ext.append({"issue":i,"source":source,"arrival":arrival,"target":target,
                    "support":n,"wet":wet,"actual_future_status":status,"actual_future_bit":bit})
        oldext.append({"t":i,"perceptual_target":target,"perceptual_gap":target-source,
                       "arrival_target":arrival,"support":n,"elapsed_gap":i-source,"wet":wet,
                       "actual_future_bit":bit})
    selected=[{k:r[k] for k in ("issue","target","native_probability","shadow_probability","personal_bit")}
              for r in private["selected"]]
    result=R.review(queries,selected,ext,horizon,48)
    old=P.attach_external(private,oldext,48)
    assert result["registered_including_duplicates"]==proof["feedback_registered"]==private["registered"]
    assert result["duplicate_registered"]==private["duplicates"]
    assert result["earliest_selected"]==len(old)
    for a,b in zip(result["selected_joined"],old,strict=True):
        assert all(a[k]==b[k] for k in ("issue","target","native_probability","shadow_probability",
                                       "personal_bit","external_bit"))
    return result,queries,selected,ext


class ExternalChainParity(unittest.TestCase):
    def test_both_prior_skill_directions(self):
        for dry in ((),TARGETS[:4]):
            with self.subTest(dry=dry):
                r,q,p,e=projected(dry)
                self.assertEqual(r["earliest_selected"],5)
                self.assertEqual(r["external_dispositions"]["SELECTED"],5)
                self.assertEqual([x["external_bit"] for x in r["selected_joined"]],
                                 [t not in dry for t in TARGETS])
                self.assertEqual([x["personal_bit"] for x in r["selected_joined"]],
                                 [t not in dry for t in TARGETS])
                self.assertFalse(r["native_authentication_established"])

    def test_future_only_change_keeps_earlier_selected_probabilities(self):
        a,_,_,_=projected()
        b,_,_,_=projected((26,))
        for k in ("issue","target","native_probability","shadow_probability"):
            self.assertEqual(a["selected_joined"][-1][k],b["selected_joined"][-1][k])
        self.assertIs(a["selected_joined"][-1]["external_bit"],True)
        self.assertIs(b["selected_joined"][-1]["external_bit"],False)

    def test_terminal_and_unavailable_remain_distinct(self):
        r,q,p,e=projected(horizon=25)
        self.assertEqual(r["earliest_selected"],5)
        self.assertEqual(r["selected_joined"][-1]["external_status"],R.BEYOND_TERMINAL)
        self.assertIsNone(r["selected_joined"][-1]["personal_bit"])
        self.assertIsNone(r["selected_joined"][-1]["external_bit"])
        with self.assertRaises(ValueError):
            R.review(q,p,e[:-1],25,48)
        altered=[*e[:-1],dict(e[-1],actual_future_status=R.OBSERVED,actual_future_bit=True)]
        with self.assertRaises(ValueError):
            R.review(q,p,altered,25,48)
