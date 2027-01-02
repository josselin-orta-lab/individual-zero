"""Supplied synthetic physical-event chain with four prior personal scores.

This extends the older explicit fixture, not a native life or observed ecology.
No World.step, reservation, motor, or actual metabolism is executed. The
body, location and stock changes below are deliberately supplied events.
"""
import unittest
from dataclasses import asdict
from unittest.mock import patch
from i3.modules.genome import midpoint
from i3.modules.body import CognitiveBudget, BodyLaws, CognitiveWork
from i3.modules.world import WorldSpec, World, WaterSource
from i3.modules.personal_perceptual_feedback_dev_mind import PersonalPerceptualFeedbackDevMind
from i3.runtime.personal_perceptual_feedback_native_observer import PerceptualFeedbackSettlementChain
from i3.runtime.personal_perceptual_feedback_native_cold import cold_verify
from i3.runtime.provenance import digest, world_snapshot
from i3.runtime.personal_transition_truth_observer import DetachedTruthObserver, cold_verify as verify_truth
from test_local_paid_skill_age_private_replay_parity import events, compare
from tools.i3_local_skill_dev_fixture import shadow_skill_age_roster as A
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev import paired_shadow as P

LAWS=BodyLaws()
MAN="a"*64
END="b"*64
ISSUES=(9,13,17,21,25)
TARGETS=(10,14,18,22,26)


def supplied_chain(dry_due=(), horizon=28, external=True):
    assert set(dry_due)<=set(TARGETS) and horizon in (25,28)
    w=World(WorldSpec("fixture",5,3,(1,1),(100.,)*5,
                      water={(1,1):WaterSource(25.,1,1,0)},
                      changes=tuple((t,"water_stock",(1,1),1) for t in range(1,29))))
    m=PersonalPerceptualFeedbackDevMind(midpoint(),123,observer_decision_diagnostics=True,
                                        observer_full_competition=True)
    admission={"fixture":"not admission"}
    chain=PerceptualFeedbackSettlementChain(MAN,admission,[1,1])
    trace=[]
    heads=[]
    ctx={"manifest_id":MAN,"admission_receipt_sha256":digest(admission),
         "world_sha256":digest(world_snapshot(w.spec)),"origin_world":[1,1]}
    truth=DetachedTruthObserver(ctx) if external else None
    with patch.object(World,"step",side_effect=AssertionError("not a native motor")):
        for t in range(1,horizon+1):
            cap=w.capture()
            b=CognitiveBudget(cap["body"],LAWS)
            chain.before_decision(m,w,cap)
            if truth:
                truth.before(w,t,chain.pre)
            act,param,work,info=m.decide(cap,b)
            chain.after_decision(m,info)
            # Supplied physical event, not action execution. The same geometry
            # is imposed on all variants independently of the shadow witness.
            w.t+=1
            w.body=b.remaining
            m.after_temporal_body_settlement()
            if t+1 in ISSUES:
                w.pos=(3,1)
                m.pos=(2,0)
                m.map={(0,0):(True,()),(1,0):(False,()),(2,0):(False,())}
                m.hist={(0,0):[8,.5,{}],(1,0):[1,0.,{}],(2,0):[1,0.,{}]}
                w.body=(100.,100.,15.,100.,100.)
            if t in ISSUES:
                w.body=(100.,)*5
                w.pos=(2,1)
                m.pos=(1,0)
            if t in TARGETS:
                w.pos=(1,1)
                m.pos=(0,0)
            # The next predecision sees this stock. It is not injected before
            # the previous committed state, nor assigned directly as a label.
            w.water[(1,1)].stock=0 if t+1 in dry_due else 1
            chain.after_body(m,w,{"body":w.body,"dead":w.dead})
            native=digest({"synthetic_only":t})
            chain.after_settlement(m,w,info,t,native)
            if truth:
                truth.after(chain.rows[-1],t)
            trace.append({"t":t,"info":info,"action":act,"param":param,"pos":list(w.pos),
                          "body":list(w.body),"dead":list(w.dead),
                          "funding_phases":{"decision":{"work":asdict(b.work),
                          "body_before":list(b.body),"body_after_debit":list(b.remaining)},
                          "learning":{"work":asdict(CognitiveWork()),"body_before":list(w.body),
                                      "body_after_debit":list(w.body)}}})
            heads.append(native)
    witness=chain.finish(END,"censored",horizon)
    return witness,trace,heads,truth.finish(END,"censored",horizon) if truth else None,ctx


def checked(dry_due=(),horizon=28,external=True):
    w,t,h,truth,ctx=supplied_chain(dry_due,horizon,external)
    cold_verify(w,w["context"],t,h,END,"censored",horizon)
    if external:
        verify_truth(truth,ctx,w["rows"],END,"censored",horizon)
    old=P.replay(w,w["context"],t,h,END,"censored",horizon)
    new=A.review(events(w,t),horizon)
    compare(old,new)
    return w,t,h,new


class FourSupportChain(unittest.TestCase):
    def test_four_earlier_personal_labels_in_both_score_directions(self):
        for dry,gate,prob in (((),"RECENT_LOCAL_SCORE_BETTER_NOT_PERMISSION_TO_ACTIVATE","9/10"),
                              (TARGETS[:4],"NO_RECENT_LOCAL_SKILL_VS_CONSTANT_REFUSE","1/2")):
            with self.subTest(dry=dry):
                _,_,_,r=checked(dry)
                self.assertEqual((r["selected"],r["settled"],r["missing_due"],
                                  r["pending_at_supplied_boundary"]),(5,5,0,0))
                rows=r["selected_roster"]
                self.assertEqual([x["registration"]["issue"] for x in rows],list(ISSUES))
                self.assertEqual([x["outcome"]["actual_paid_bit"] for x in rows],
                                 [t not in dry for t in TARGETS])
                self.assertEqual([len(x["prior_age_audit"]["recent"]) for x in rows],[0,1,2,3,4])
                self.assertEqual([x["age_ticks"] for x in rows[-1]["prior_age_audit"]["recent"]],
                                 [15,11,7,3])
                self.assertEqual(rows[-1]["registration"]["pre_tick_witness"],gate)
                self.assertEqual(rows[-1]["registration"]["shadow_probability"],prob)
                self.assertFalse(r["native_payment_established"])
                self.assertFalse(r["native_terminal_established"])

    def test_future_label_cannot_rewrite_favorable_issue_or_age(self):
        _,_,_,wet=checked()
        _,_,_,dry=checked((26,))
        a,b=wet["selected_roster"][-1],dry["selected_roster"][-1]
        self.assertEqual(a["registration"],b["registration"])
        self.assertEqual(a["prior_age_audit"],b["prior_age_audit"])
        self.assertEqual(a["outcome"]["native_loss"],"1/100")
        self.assertEqual(b["outcome"]["native_loss"],"81/100")
        self.assertFalse(b["outcome"]["actual_paid_bit"])

    def test_observer_off_and_terminal_pending_are_distinct(self):
        a,b,c,full=checked()
        x,y,z,private=checked(external=False)
        self.assertEqual((a,b,c,full),(x,y,z,private))
        _,_,_,pending=checked(horizon=25)
        self.assertEqual((pending["selected"],pending["settled"],pending["missing_due"],
                          pending["pending_at_supplied_boundary"]),(5,4,0,1))
        p=pending["selected_roster"][-1]
        self.assertEqual(p["registration"],full["selected_roster"][-1]["registration"])
        self.assertEqual(p["prior_age_audit"],full["selected_roster"][-1]["prior_age_audit"])
        self.assertEqual(p["outcome"]["status"],A.PENDING)
        self.assertIsNone(p["outcome"]["actual_paid_bit"])
        self.assertIsNone(p["outcome"]["native_loss"])


if __name__=="__main__":
    unittest.main()
