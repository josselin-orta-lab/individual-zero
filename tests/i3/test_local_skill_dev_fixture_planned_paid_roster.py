"""Planned synthetic receipt conservation; no native launch."""
import unittest
from tools.i3_local_skill_dev_fixture import planned_paid_roster as R
from tools.i3_local_skill_dev_fixture import paid_pair_boundary as M, interrupted_paid_boundary as I

P=[{'pair':'p','occurrence':'t:3'}]

def paid(arm='VISIBLE',occ='t:3'):
    w={'cycles':1,'simulated_steps':0,'memory_items':5,'replays':0}
    return {'pair':'p','occurrence':occ,'arm':arm,'status':M.PAID,
            'before':{'energy':'1','vigilance':'1'},'after':{'energy':'979/1000','vigilance':'19/20'},
            'declared_work':w,'actual_work':dict(w),'events':['QUOTE','DEBIT','COMPUTE','REVEAL' if arm=='VISIBLE' else 'DISCARD'],
            'computed_digest':'a'*64,'visible_digest':'a'*64 if arm=='VISIBLE' else None}

def nooffer(arm='VISIBLE'):
    a=paid(arm)
    return a|{'status':M.NO_OFFER,'after':a['before'].copy(),'declared_work':None,'actual_work':None,
              'events':[],'computed_digest':None,'visible_digest':None}

def interrupted(arm='MASKED',ack=False):
    a=paid(arm)
    return a|{'status':I.INTERRUPTED,'events':['QUOTE','DEBIT'] if ack else ['QUOTE','DEBIT_INTENT'],
              'after':a['after'] if ack else None,'actual_work':a['actual_work'] if ack else None,
              'computed_digest':None,'visible_digest':None,'retry':False}

class PlannedRoster(unittest.TestCase):
    def test_missing_arm_not_resolved_by_other_paid_receipt(self):
        r=R.review_roster(P,[paid()])
        self.assertEqual((r['planned_arm_receipts'],r['supplied_arm_receipts'],r['missing_arm_receipts']), (2,1,1))
        self.assertTrue(r['supplied_receipt_summary']['all_supplied_charge_dispositions_resolved'])
        self.assertFalse(r['all_planned_charge_dispositions_resolved'])
        self.assertEqual(r['known_supplied_charge_subtotal'],{'energy':'21/1000','vigilance':'1/20'})
        self.assertIsNone(r['complete_planned_supplied_charge'])
        self.assertEqual(r['pair_dispositions']['MISSING_ARM_WITNESS'],1)
        self.assertEqual(r['synthetic_matched_occurrences'],0)

    def test_both_missing_never_zero_total(self):
        r=R.review_roster(P,[])
        self.assertEqual(r['unresolved_planned_charge_receipts'],2)
        self.assertIsNone(r['complete_planned_supplied_charge'])
        self.assertEqual(r['known_supplied_charge_subtotal'],{'energy':'0','vigilance':'0'})

    def test_both_complete_paid_match(self):
        r=R.review_roster(P,[paid('MASKED'),paid()])
        self.assertEqual(r['synthetic_matched_occurrences'],1)
        self.assertEqual(r['complete_planned_supplied_charge'],{'energy':'21/500','vigilance':'1/10'})
        self.assertTrue(r['all_planned_charge_dispositions_resolved'])
        self.assertFalse(r['native_payment_established'])
        self.assertFalse(r['retry_authorized'])

    def test_resolved_cost_without_completed_pair(self):
        r=R.review_roster(P,[paid(),interrupted(ack=True)])
        self.assertEqual(r['pair_dispositions']['INTERRUPTED_ARM_WITNESS'],1)
        self.assertTrue(r['all_planned_charge_dispositions_resolved'])
        self.assertEqual(r['synthetic_matched_occurrences'],0)
        self.assertEqual(r['complete_planned_supplied_charge'],{'energy':'21/500','vigilance':'1/10'})

    def test_unacknowledged_interruption(self):
        r=R.review_roster(P,[paid(),interrupted()])
        self.assertEqual(r['unresolved_planned_charge_receipts'],1)
        self.assertEqual(r['missing_arm_receipts'],0)
        self.assertIsNone(r['complete_planned_supplied_charge'])
        self.assertEqual(r['pair_dispositions']['INTERRUPTED_ARM_WITNESS'],1)

    def test_only_explicit_no_offer_has_resolved_zero(self):
        r=R.review_roster(P,[nooffer(),nooffer('MASKED')])
        self.assertEqual(r['complete_planned_supplied_charge'],{'energy':'0','vigilance':'0'})
        self.assertEqual(r['pair_dispositions']['COMPLETE_BUT_UNMATCHED'],1)

    def test_mixed_planned_roster_and_unresolved_denominators(self):
        p=P+[{'pair':'p','occurrence':'t:4'},{'pair':'q','occurrence':'t:3'}]
        r=R.review_roster(p,[paid(),interrupted(),paid('MASKED','t:4')])
        self.assertEqual((r['planned_arm_receipts'],r['supplied_arm_receipts'],r['missing_arm_receipts']), (6,3,3))
        self.assertEqual(r['unresolved_planned_charge_receipts'],4)
        self.assertEqual(r['pair_dispositions']['MISSING_ARM_WITNESS'],2)
        self.assertEqual(r['pair_dispositions']['INTERRUPTED_ARM_WITNESS'],1)
        self.assertIsNone(r['complete_planned_supplied_charge'])

    def test_duplicate_unplanned_and_malformed_rejected(self):
        for p,rows in ((P+P,[]),(P,[paid(),paid()]),(P,[paid(occ='t:4')]),
                       (P,[paid()|{'arm':[]}]),([],[]),
                       ([{'pair':'p','occurrence':'t:3','unexpected':True}],[])):
            with self.subTest(p=p,rows=rows):
                with self.assertRaises(ValueError):R.review_roster(p,rows)

if __name__=='__main__':unittest.main()
