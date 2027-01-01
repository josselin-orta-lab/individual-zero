import copy,unittest
from tools.i3_local_skill_dev_fixture import interrupted_paid_boundary as I,paid_pair_boundary as M
def interrupted(stage=0,arm='VISIBLE'):
    w={'cycles':1,'simulated_steps':0,'memory_items':5,'replays':0}
    r={'pair':'p','occurrence':'t:3','arm':arm,'status':I.INTERRUPTED,'before':{'energy':'1','vigilance':'1'},'after':None,'declared_work':None,'actual_work':None,'events':[],'computed_digest':None,'visible_digest':None,'retry':False}
    if stage>0:r.update(events=['QUOTE'],declared_work=w)
    if stage==2:r['events']=['QUOTE','DEBIT_INTENT']
    if stage>=3:r.update(events=['QUOTE','DEBIT'],after={'energy':'979/1000','vigilance':'19/20'},actual_work=w.copy())
    if stage==4:r.update(events=['QUOTE','DEBIT','COMPUTE'],computed_digest='a'*64)
    return r
class Interruptions(unittest.TestCase):
    def test_exact_prefix_roster(self):
        names=('NO_OFFER_WITNESS_INTERRUPTED','QUOTE_ONLY_INTERRUPTED','DEBIT_INTENT_UNACKNOWLEDGED','DEBIT_ACK_NO_COMPUTE_ACK','COMPUTED_NO_REVEAL_OR_DISCARD_ACK')
        for n,k in enumerate(names):
            r=I.review_interrupted(interrupted(n))
            self.assertEqual(r['stage'],k);self.assertEqual(r['charge_unresolved'],n<3)
            self.assertEqual(r['result_computed_witness'],n==4)
            self.assertFalse(r['matched_paid_content']);self.assertFalse(r['retry_authorized']);self.assertFalse(r['native_payment_established'])
    def test_known_not_inferred_charge(self):
        self.assertIsNone(I.review_interrupted(interrupted(2))['known_supplied_charge'])
        self.assertEqual(I.review_interrupted(interrupted(3))['known_supplied_charge'],{'energy':'21/1000','vigilance':'1/20'})
    def test_intent_never_zero_or_paid_conclusion(self):
        for r in (interrupted(2)|{'after':{'energy':'1','vigilance':'1'}},interrupted(2)|{'actual_work':{'cycles':0,'simulated_steps':0,'memory_items':0,'replays':0}},interrupted(2)|{'computed_digest':'a'*64}):
            with self.assertRaises(ValueError):I.review_interrupted(r)
    def test_debit_not_balance_or_work_fabrication(self):
        for r in (interrupted(3)|{'after':{'energy':'1','vigilance':'1'}},interrupted(3)|{'actual_work':None},interrupted(3)|{'computed_digest':'a'*64}):
            with self.assertRaises(ValueError):I.review_interrupted(r)
    def test_computed_without_reveal_only(self):
        for r in (interrupted(4)|{'visible_digest':'a'*64},interrupted(4)|{'computed_digest':None},interrupted(4)|{'events':['QUOTE','COMPUTE','DEBIT']},interrupted(4)|{'events':['QUOTE','DEBIT','COMPUTE','REVEAL']}):
            with self.assertRaises(ValueError):I.review_interrupted(r)
    def test_no_retry(self):
        with self.assertRaises(ValueError):I.review_interrupted(interrupted(3)|{'retry':True})
    def test_no_offer_witness_not_zero_paid_claim(self):
        with self.assertRaises(ValueError):I.review_interrupted(interrupted()|{'after':{'energy':'1','vigilance':'1'}})
    def test_incomplete_cost_subtotal(self):
        a,b=interrupted(2),interrupted(3,'MASKED')
        x=I.summarize_supplied([a,b])
        self.assertEqual(x['unresolved_charge_receipts'],1)
        self.assertEqual(x['acknowledged_paid_interrupted_receipts'],1)
        self.assertEqual(x['known_supplied_charge_subtotal'],{'energy':'21/1000','vigilance':'1/20'})
        self.assertFalse(x['all_supplied_charge_dispositions_resolved'])
    def test_duplicate_occurrence_refuses(self):
        with self.assertRaises(ValueError):I.summarize_supplied([interrupted(2),interrupted(3)])
    def test_completed_and_interrupted_conservation(self):
        a=interrupted(3)
        b=interrupted(4,'MASKED');b.pop('retry')
        b.update(status=M.PAID,events=['QUOTE','DEBIT','COMPUTE','DISCARD'])
        r=I.summarize_supplied([a,b]);self.assertEqual(r['completed_paid_receipts'],1);self.assertEqual(r['acknowledged_paid_interrupted_receipts'],1)
        self.assertEqual(r['known_supplied_charge_subtotal'],{'energy':'21/500','vigilance':'1/10'})
        self.assertTrue(r['all_supplied_charge_dispositions_resolved']);self.assertFalse(r['native_payment_established'])
if __name__=='__main__':unittest.main()
