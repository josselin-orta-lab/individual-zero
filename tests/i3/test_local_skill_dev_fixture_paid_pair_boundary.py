import copy,unittest
from tools.i3_local_skill_dev_fixture import paid_pair_boundary as M
def arm(a='VISIBLE'):
    w={'cycles':1,'simulated_steps':0,'memory_items':5,'replays':0}
    return {'pair':'p','occurrence':'t:3','arm':a,'status':M.PAID,'before':{'energy':'1','vigilance':'1'},'after':{'energy':'979/1000','vigilance':'19/20'},'declared_work':w,'actual_work':dict(w),'events':['QUOTE','DEBIT','COMPUTE','REVEAL' if a=='VISIBLE' else 'DISCARD'],'computed_digest':'a'*64,'visible_digest':'a'*64 if a=='VISIBLE' else None}
def unpaid(status,a='VISIBLE',before=None):
    r=arm(a);b=before or {'energy':'1','vigilance':'1'}
    r.update(status=status,before=b,after=dict(b),actual_work=None,computed_digest=None,visible_digest=None,events=[])
    if status==M.NO_OFFER:r['declared_work']=None
    else:r['events']=['QUOTE','REFUSE']
    return r
class Boundary(unittest.TestCase):
    def test_paid_matched_visibility(self):
        r=M.review_pair([arm(),arm('MASKED')])
        self.assertEqual(r['status'],'SYNTHETIC_MATCHED_PAID_CONTENT_ONLY')
        self.assertEqual(r['arm_dispositions']['VISIBLE']['charge'],{'energy':'21/1000','vigilance':'1/20'})
        self.assertFalse(r['native_payment_established']);self.assertFalse(r['motor_effect_established'])
    def test_refusal_affordable(self):
        r=M.review_pair([unpaid(M.REFUSAL),unpaid(M.REFUSAL,'MASKED')])
        self.assertTrue(r['arm_dispositions']['VISIBLE']['affordable'])
        self.assertEqual(r['status'],'NO_MATCHED_PAID_CONTENT_WITNESS')
    def test_no_offer(self):
        r=M.review_pair([unpaid(M.NO_OFFER),unpaid(M.NO_OFFER,'MASKED')])
        self.assertIsNone(r['arm_dispositions']['VISIBLE']['affordable'])
    def test_either_currency_unaffordable(self):
        for before in ({'energy':'0','vigilance':'1'},{'energy':'1','vigilance':'0'}):
            r=M.review_arm(unpaid(M.UNAFFORDABLE,before=before))
            self.assertFalse(r['affordable'])
    def test_wrong_refusal_disposition(self):
        for r in (unpaid(M.UNAFFORDABLE),unpaid(M.REFUSAL,before={'energy':'0','vigilance':'1'})):
            with self.assertRaises(ValueError):M.review_arm(r)
    def test_one_paid_one_declined_not_matched(self):
        r=M.review_pair([arm(),unpaid(M.REFUSAL,'MASKED')])
        self.assertEqual(r['status'],'NO_MATCHED_PAID_CONTENT_WITNESS')
    def test_reveal_or_compute_before_debit_refuses(self):
        for events in (['QUOTE','COMPUTE','DEBIT','REVEAL'],['QUOTE','REVEAL','DEBIT','COMPUTE'],['QUOTE','DEBIT','REVEAL','COMPUTE']):
            with self.assertRaises(ValueError):M.review_arm(arm()|{'events':events})
    def test_no_reveal_masked_and_no_substitute(self):
        for r in (arm('MASKED')|{'visible_digest':'a'*64},arm()|{'visible_digest':'b'*64},arm()|{'visible_digest':None}):
            with self.assertRaises(ValueError):M.review_arm(r)
    def test_exact_cost_and_work(self):
        for r in (arm()|{'after':{'energy':'1','vigilance':'1'}},arm()|{'after':{'energy':'979/1000','vigilance':'1'}},arm()|{'actual_work':{'cycles':1,'simulated_steps':0,'memory_items':4,'replays':0}}):
            with self.assertRaises(ValueError):M.review_arm(r)
    def test_refused_no_hidden_work_or_payload(self):
        for r in (unpaid(M.REFUSAL)|{'computed_digest':'a'*64},unpaid(M.NO_OFFER)|{'events':['QUOTE']},unpaid(M.REFUSAL)|{'after':{'energy':'0','vigilance':'1'}}):
            with self.assertRaises(ValueError):M.review_arm(r)
    def test_content_mismatch_not_equal_paid_content(self):
        r=M.review_pair([arm(),arm('MASKED')|{'computed_digest':'b'*64}])
        self.assertEqual(r['status'],'NO_MATCHED_PAID_CONTENT_WITNESS')
    def test_differing_budget_not_matched(self):
        b=arm('MASKED')|{'before':{'energy':'2','vigilance':'1'},'after':{'energy':'1979/1000','vigilance':'19/20'}}
        self.assertEqual(M.review_pair([arm(),b])['status'],'NO_MATCHED_PAID_CONTENT_WITNESS')
    def test_actual_zero_work_and_bool_refused(self):
        for w in ({'cycles':0,'simulated_steps':0,'memory_items':0,'replays':0},{'cycles':True,'simulated_steps':0,'memory_items':5,'replays':0}):
            with self.assertRaises(ValueError):M.cost(w)
    def test_identity_mismatch(self):
        with self.assertRaises(ValueError):M.review_pair([arm(),arm()])
        with self.assertRaises(ValueError):M.review_pair([arm(),arm('MASKED')|{'occurrence':'t:4'}])
    def test_equal_bills_different_work_not_matched(self):
        w={'cycles':0,'simulated_steps':20,'memory_items':0,'replays':0}
        z={'cycles':0,'simulated_steps':0,'memory_items':100,'replays':4}
        self.assertEqual(M.cost(w),M.cost(z))
        a=arm()|{'declared_work':w,'actual_work':w,'after':{'energy':'24/25','vigilance':'24/25'}}
        b=arm('MASKED')|{'declared_work':z,'actual_work':z,'after':{'energy':'24/25','vigilance':'24/25'}}
        r=M.review_pair([a,b])
        self.assertFalse(r['same_declared_work'])
        self.assertEqual(r['status'],'NO_MATCHED_PAID_CONTENT_WITNESS')
    def test_exact_budget_boundary(self):
        a=arm()|{'before':{'energy':'21/1000','vigilance':'1/20'},'after':{'energy':'0','vigilance':'0'}}
        self.assertTrue(M.review_arm(a)['paid'])
if __name__=='__main__':unittest.main()
