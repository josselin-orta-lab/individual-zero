"""Supplied all-query projection test; no native Life or claimed allocation."""
import copy
import unittest
from tools.i3_local_skill_dev_fixture import external_opportunity_roster as R


def query(i,t,registered=True):
    return {"issue":i,"source":i-1,"target":t,"arrival":t+1,"support":2,
            "defined":True,"registration_status":R.REGISTERED if registered else "WRITE_UNFUNDED_APPRAISAL_PAID",
            "native_probability":"1/2"}


def selected(q,personal=None):
    return {"issue":q["issue"],"target":q["target"],"native_probability":q["native_probability"],
            "shadow_probability":"1/2","personal_bit":personal}


def external(q,label,status=R.OBSERVED):
    return {**{k:q[k] for k in ("issue","source","target","arrival","support")},"wet":1,
            "actual_future_status":status,"actual_future_bit":label}


class ExternalRoster(unittest.TestCase):
    def fixture(self):
        a,b,c,d,e = query(3,6),query(4,6),query(5,7,False),query(7,12),query(8,13,False)
        # One supplied horizon is only eight ticks; design horizon is twelve.
        u={"issue":6,"source":5,"target":None,"arrival":7,"support":2,
            "defined":False,"registration_status":"NOT_UNSEEN_SHORTEST_ROUTE_APPRAISAL_PAID",
            "native_probability":None}
        return [a,b,c,u,d,e],[selected(a,False),selected(d)],[
            external(a,True),external(b,False),external(c,None,R.UNAVAILABLE),
            external(d,None,R.BEYOND_TERMINAL)]

    def test_denominators_and_separate_disagreements(self):
        q,p,e=self.fixture()
        x=R.review(q,p,e,8,12)
        self.assertEqual((x["measured_queries"],x["defined_queries"],x["registered_including_duplicates"],
                          x["earliest_selected"],x["duplicate_registered"],x["defined_unregistered"],
                          x["defined_outside_design_horizon"]),(6,5,3,2,1,2,1))
        self.assertEqual(x["external_dispositions"],{"SELECTED":2,"DUPLICATE_REGISTERED":1,"DEFINED_UNREGISTERED":1})
        self.assertIs(x["selected_joined"][0]["personal_bit"],False)
        self.assertIs(x["selected_joined"][0]["external_bit"],True)
        self.assertIsNone(x["selected_joined"][1]["external_bit"])
        self.assertFalse(x["native_authentication_established"])

    def test_external_changes_leave_private_fixed(self):
        q,p,e=self.fixture()
        before=copy.deepcopy(p)
        for label in (True,False,None):
            a=dict(e[0],actual_future_bit=label,actual_future_status=R.UNAVAILABLE if label is None else R.OBSERVED)
            x=R.review(q,p,[a,*e[1:]],8,12)
            self.assertEqual([{k:v for k,v in row.items() if not k.startswith("external_")}
                              for row in x["selected_joined"]],before)
        self.assertEqual(p,before)

    def test_legitimate_nonselected_external_rows_cannot_disappear(self):
        q,p,e=self.fixture()
        for i in range(len(e)):
            with self.assertRaises(ValueError):
                R.review(q,p,e[:i]+e[i+1:],8,12)
        for bad in (e+[e[0]],e+[dict(e[0],issue=2)],e+[external(q[-1],None,R.BEYOND_TERMINAL)]):
            with self.assertRaises(ValueError):
                R.review(q,p,bad,8,12)

    def test_wrong_identity_status_and_forecast_refused(self):
        q,p,e=self.fixture()
        with self.assertRaises(ValueError):
            R.review([dict(q[0],registration_status="UNKNOWN"),*q[1:]],p,e,8,12)
        for changes in ({"source":1},{"target":8},{"wet":0},{"support":3},{"actual_future_bit":0},
                        {"actual_future_status":R.UNAVAILABLE}):
            with self.assertRaises(ValueError):
                R.review(q,p,[dict(e[0],**changes),*e[1:]],8,12)
        with self.assertRaises(ValueError):
            R.review(q,p,[*e[:-1],dict(e[-1],actual_future_status=R.OBSERVED,actual_future_bit=True)],8,12)

    def test_duplicate_cannot_replace_earliest_or_rewrite_private(self):
        q,p,e=self.fixture()
        for bad in ([selected(q[1]),p[1]],p[:1],[dict(p[0],native_probability="3/4"),p[1]],
                    [dict(p[0],shadow_probability="3/4"),p[1]],
                    [p[0],dict(p[1],personal_bit=False)]):
            with self.assertRaises(ValueError):
                R.review(q,bad,e,8,12)

    def test_registered_target_beyond_design_horizon_explicit(self):
        a=query(47,49)
        x=R.review([a],[selected(a)],[],48,48)
        self.assertEqual(x["external_rows"],0)
        self.assertEqual(x["selected_joined"][0]["external_status"],"OUTSIDE_DESIGN_HORIZON")
        self.assertIsNone(x["selected_joined"][0]["personal_bit"])

    def test_empty_terminal_zero_has_no_rows(self):
        x=R.review([],[],[],0,48)
        self.assertEqual(x["measured_queries"],0)
        self.assertEqual(x["selected_joined"],[])
        self.assertEqual(x["scientific_verdict"],"NOT_ISSUED")
