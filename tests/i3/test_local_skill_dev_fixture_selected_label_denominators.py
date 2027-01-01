import copy,unittest
from tools.i3_local_skill_dev_fixture import selected_label_denominators as M
def witness(pair='a',i=2,t=4,storage='PAID_STAMP_STORED',paid=False,sett='SETTLED_PERSONAL_PAID_CAPTURE',token='2:4',personal=False,external='OBSERVED_EXTERNAL_CAPTURE',ext=True,h=12,n=10):
    return {'pair':pair,'issue':i,'target':t,'horizon':h,'terminal':n,'storage':storage,'paid_bit':paid,'settlement':sett,'settlement_token':token,'personal_bit':personal,'external':external,'external_bit':ext}
def boundary(t):
    return witness(t=t,storage=M.BOUNDARY,paid=None,sett=M.BOUNDARY,token=None,personal=None,external=M.BOUNDARY,ext=None)
class TestDenominators(unittest.TestCase):
    def test_paid_dry_external_wet_not_substituted(self):
        r=M.partition([witness()],['a','b'])
        out=r['rows'][0]['labels'];self.assertIs(out['personally_paid_bit']['bit'],False);self.assertIs(out['external_bit']['bit'],True)
        self.assertEqual(r['denominators']['personally_paid_bit']['no_selected_pairs'],1)
    def test_external_only_when_offer_refused(self):
        r=M.partition([witness(storage='AFFORDABLE_REFUSED',paid=None,sett='NOT_SETTLED',token=None,personal=None)],['a'])
        self.assertEqual(r['denominators']['external_bit']['counts'][M.OBS],1)
        self.assertEqual(r['denominators']['personally_paid_bit']['counts'][M.UNAVAILABLE],1)
        self.assertIsNone(r['rows'][0]['labels']['personally_paid_bit']['bit'])
    def test_no_payment_reasons_remain_distinct(self):
        for status in ('NO_OFFER','OFFER_UNAFFORDABLE','AFFORDABLE_REFUSED','OFFER_FUNDING_UNVERIFIED'):
            r=M.partition([witness(storage=status,paid=None,sett='NOT_SETTLED',token=None,personal=None)],['a'])
            self.assertEqual(r['rows'][0]['labels']['personally_paid_bit']['reason'],status)
            self.assertEqual(r['denominators']['personally_paid_bit']['counts'][M.UNAVAILABLE],1)
    def test_storage_without_settlement_no_label(self):
        r=M.partition([witness(sett='NOT_SETTLED',token=None,personal=None)],['a'])
        self.assertEqual(r['rows'][0]['labels']['personally_paid_bit']['reason'],'PAID_STAMP_WITHOUT_SELECTED_SETTLEMENT')
    def test_beyond_terminal_and_horizon(self):
        for t,why in ((11,'BEYOND_NATIVE_TERMINAL'),(13,'OUTSIDE_HORIZON')):
            r=M.partition([boundary(t)],['a'])
            self.assertEqual(r['rows'][0]['labels']['external_bit']['reason'],why)
            self.assertEqual(r['denominators']['personally_paid_bit']['counts'][M.UNDEFINED],1)
    def test_no_life_not_an_observation(self):
        with self.assertRaises(ValueError):M.partition([witness(n=1)],['a'])
        r=M.partition([],['a']);self.assertEqual(r['denominators']['external_bit']['no_selected_pairs'],1)
    def test_unavailable_external_distinct(self):
        r=M.partition([witness(external='EXTERNAL_CAPTURE_UNAVAILABLE',ext=None)],['a'])
        self.assertEqual(r['denominators']['external_bit']['observed_pairs'],0)
        self.assertEqual(r['denominators']['personally_paid_bit']['observed_pairs'],1)
    def test_never_unpaid_or_undefined_false(self):
        for r in (witness(storage='AFFORDABLE_REFUSED'),witness(external='EXTERNAL_CAPTURE_UNAVAILABLE',ext=False),boundary(11)|{'paid_bit':False},witness(sett='NOT_SETTLED',token=None,personal=False)):
            with self.assertRaises(ValueError):M.partition([r],['a'])
    def test_wrong_settlement_or_bit(self):
        for r in (witness(token='1:4'),witness(personal=True),witness(personal=0)):
            with self.assertRaises(ValueError):M.partition([r],['a'])
    def test_duplicate_issue_or_target(self):
        for r in (witness(t=5,token='2:5'),witness(i=3,token='3:4')):
            with self.assertRaises(ValueError):M.partition([witness(),r],['a'])
    def test_drifting_terminal_or_unknown_pair(self):
        with self.assertRaises(ValueError):M.partition([witness(),witness(i=3,t=5,n=9,token='3:5')],['a'])
        with self.assertRaises(ValueError):M.partition([witness(pair='x')],['a'])
    def test_conservation_separate_reasons(self):
        r=M.partition([witness(),boundary(11)|{'pair':'b'},witness(pair='c',storage='PAID_WITHOUT_STAMP',paid=None,sett='NOT_SETTLED',token=None,personal=None,external='EXTERNAL_CAPTURE_UNAVAILABLE',ext=None)],['a','b','c','d'])
        for d in r['denominators'].values():
            self.assertEqual(sum(d['counts'].values()),3);self.assertEqual(d['no_selected_pairs'],1)
            self.assertEqual(d['observed_pairs'],1);self.assertEqual(d['selected_pairs_with_no_observed_label'],2)
    def test_no_automatic_completion_or_verdict(self):
        r=M.partition([witness(storage='NO_OFFER',paid=None,sett='NOT_SETTLED',token=None,personal=None)],['a'])
        self.assertEqual(r['rows'][0]['labels']['personally_paid_bit']['state'],M.UNAVAILABLE)
        self.assertEqual(r['scientific_verdict'],'NOT_ISSUED');self.assertEqual(r['activation'],'NOT_AUTHORIZED')
    def test_sensitivity_adapter_keeps_unavailable_unscored(self):
        from tools.i3_local_skill_dev_fixture import missing_label_error_bounds as B
        w=[witness(storage='AFFORDABLE_REFUSED',paid=None,sett='NOT_SETTLED',token=None,personal=None)]
        p=[{'pair':'a','occurrence':'2:4','reference_p':'1/2','candidate_p':'3/4'}]
        e=M.supplied_sensitivity_rows(w,['a'],'external_bit',p)
        a=M.supplied_sensitivity_rows(w,['a'],'personally_paid_bit',p)
        self.assertEqual(B.bounds(e,['a'],'external_bit')['observed_pairs'],1)
        self.assertEqual(a[0]['label_state'],B.UNAVAILABLE)
        self.assertEqual(B.bounds(a,['a'],'personally_paid_bit')['hypothetical_full_equal_pair_mse_difference_interval'],[None,None])
    def test_sensitivity_adapter_exact_occurrence_roster(self):
        p={'pair':'a','occurrence':'2:4','reference_p':'1/2','candidate_p':'3/4'}
        for roster in ([],[p,p],[p|{'occurrence':'2:5'}],[p|{'pair':'b'}]):
            with self.assertRaises(ValueError):M.supplied_sensitivity_rows([witness()],['a'],'external_bit',roster)
        with self.assertRaises(ValueError):M.supplied_sensitivity_rows([witness()],['a'],'unknown',[p])
if __name__=='__main__':unittest.main()
