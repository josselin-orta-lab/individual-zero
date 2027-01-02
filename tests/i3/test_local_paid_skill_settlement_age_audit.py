"""Synthetic pre-tick settlement ages and fixed score parity."""
from dataclasses import replace
from fractions import Fraction as F
import unittest
from tools.i3_local_skill_dev_fixture import settled_skill as S
from tools.i3_local_skill_dev_fixture import settled_skill_age_audit as A


def paid(a,i,p=F(1),y=True):
    a=A.issue(a,i,f"{i}:{i+1}",i+1,p,True)
    return A.settle(a,i+1,f"{i}:{i+1}",y,True)


class AgeAudit(unittest.TestCase):
    def test_exact_history_and_age_not_policy(self):
        a=A.AuditState()
        for i in (0,2,4,6):
            a=paid(a,i)
        o=A.inspect_before(a,8)
        self.assertEqual(o["witness"],S.witness(a.local))
        self.assertEqual([x["age_ticks"] for x in o["recent"]],[7,5,3,1])
        self.assertEqual(o["activation"],"NOT_AUTHORIZED")
        self.assertFalse(o["age_applied_to_policy"])
        late=A.inspect_before(A.advance(a,29),30)
        self.assertEqual(late["witness"],o["witness"])
        self.assertEqual((late["oldest_age_ticks"],late["newest_age_ticks"]),(29,23))
        self.assertFalse(late["native_payment_established"])

    def test_same_tick_settlement_is_not_pre_tick(self):
        a=A.AuditState()
        for i in (0,2,4):
            a=paid(a,i)
        a=A.issue(a,6,"6:7",7,F(1),True)
        pre=A.inspect_before(a,7)
        self.assertEqual(len(pre["recent"]),3)
        self.assertEqual(pre["witness"],"INSUFFICIENT_PERSONALLY_SETTLED_DISTINCT_TARGETS_REFUSE")
        a=A.settle(a,7,"6:7",True,True)
        with self.assertRaises(ValueError):
            A.inspect_before(a,7)
        self.assertEqual(len(A.inspect_before(a,8)["recent"]),4)

    def test_expired_and_unfunded_never_add_identity(self):
        a=paid(A.AuditState(),0)
        a=A.issue(a,2,"2:3",3,F(1),True)
        with self.assertRaises(ValueError):
            A.settle(a,3,"2:3",True,False)
        with self.assertRaises(ValueError):
            A.advance(a,3)
        a=A.advance(a,3,("2:3",))
        self.assertEqual([x["token"] for x in A.inspect_before(a,4)["recent"]],["0:1"])

    def test_bounded_rollover_exact_relative_loss_parity(self):
        a=A.AuditState()
        for i,p,y in ((0,F(1),True),(2,F(0),False),(4,F(1),False),
                      (6,F(1,2),True),(8,F(1),True)):
            a=paid(a,i,p,y)
        self.assertEqual([x.token for x in a.recent],["2:3","4:5","6:7","8:9"])
        self.assertEqual(tuple(x.relative_loss for x in a.recent),a.local.recent)
        self.assertEqual(A.inspect_before(a,10)["witness"],S.witness(a.local))

    def test_tampered_identity_loss_and_missing_roster_refused(self):
        a=paid(A.AuditState(),0)
        b=a.recent[0]
        cases=(replace(a,recent=()),replace(a,recent=(replace(b,relative_loss=F(1,4)),)),
               replace(a,recent=(replace(b,token="forged"),)),
               replace(a,recent=(replace(b,settlement_tick=2,token="0:2"),)))
        for x in cases:
            with self.assertRaises(ValueError):
                A.inspect_before(x,2)

    def test_empty_ages_undefined_and_pre_tick_type(self):
        a=A.AuditState();r=A.inspect_before(a,0)
        self.assertIsNone(r["oldest_age_ticks"])
        self.assertIsNone(r["newest_age_ticks"])
        self.assertEqual(r["recent"],[])
        with self.assertRaises(ValueError):A.inspect_before(a,False)
        with self.assertRaises(ValueError):A.inspect_before(a,2)


if __name__=="__main__":
    unittest.main()
