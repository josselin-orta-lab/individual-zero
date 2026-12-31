"""Pinned retrospective support report; no native execution or policy gain."""
import hashlib,json,unittest
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]
DOC=REPO/'docs/research/studies/i3-personal-temporal-memory-dev-20261231/ELAPSED_SUPPORT_AUDIT.json'
class SupportAudit(unittest.TestCase):
    def test_exact_published_support_and_hypothetical_denominators(self):
        raw=DOC.read_bytes();self.assertEqual(hashlib.sha256(raw).hexdigest(),'be8681a1ae39e5471143a939b83f1485e806015311cbb00fdf51aa5a291f2e71');r=json.loads(raw);c=r['counts'];rows=r['rows']
        self.assertEqual(len(rows),167);self.assertEqual(c['settled_ticks'],1536);self.assertEqual(c['old_current_support'],75);self.assertEqual(c['physical_current_support'],75);self.assertEqual(c['physical_arrival_support'],0);self.assertEqual(c['physical_arrival_zero_support'],165);self.assertEqual(c['physical_arrival_one_support'],2)
        self.assertEqual(sum(x['hypothetical_eight_stamp_history_support']>=2 for x in rows),65);self.assertEqual(sum(x['counts'].get('hypothetical_eight_stamp_history_support',0)>0 for x in r['cells']),15)
        self.assertTrue(all(x['planned_arrival_gap']==x['physical_elapsed_gap']+x['planned_moves'] and x['physical_arrival_projection_support']<2 and x['retrospective_arrival_q'] is None for x in rows));self.assertEqual(r['scientific_verdict'],'NOT_ISSUED');self.assertIn('UNPAID_HYPOTHETICAL',r['scope'])
if __name__=='__main__':unittest.main()
