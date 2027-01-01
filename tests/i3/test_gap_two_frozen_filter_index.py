"""Reproduce the exact historical filter index, no native or new score."""
import hashlib,json,tempfile,unittest
from pathlib import Path
from tools import i3_gap_two_frozen_filter_index as G
ROOT=Path(__file__).resolve().parents[2]/'docs/research/studies'
SOURCE=ROOT/'i3-internal-thirty-four-cohort-three-stops-ledger-20270101/COHORT_LEDGER.json'
INDEX=ROOT/'i3-dev-gap-two-frozen-filter-index-20270101/FILTER_INDEX.json'
class FrozenFilters(unittest.TestCase):
    def setUp(self):
        raw=INDEX.read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),'fd06a5a1d1782d813adbb42ff2fbc4c6e83e10a97075b30511208c7ac6824243')
        self.r=json.loads(raw)
    def test_exact_source_and_reproducibility(self):
        self.assertEqual(G.read(SOURCE),self.r)
        self.assertEqual(self.r['ledger_sha256'],G.PIN)
    def test_filter_dispositions_and_block_counts(self):
        expected=[(0,8,0,0),(5,8,1,4),(6,8,4,2),(4,20,0,4)]
        self.assertEqual([(x['passed'],x['required'],x['blocks'][0]['passed'],x['blocks'][1]['passed']) for x in self.r['studies']],expected)
        for x in self.r['studies']:
            self.assertEqual(x['covered'],x['required'])
            self.assertEqual(sum(b['passed'] for b in x['blocks']),x['passed'])
            self.assertIn('NO_ACTIVATION',x['status'])
    def test_no_pooled_effect_or_verdict(self):
        self.assertEqual(self.r['activation'],'NOT_AUTHORIZED')
        self.assertEqual(self.r['scientific_verdict'],'NOT_ISSUED')
        self.assertIn('NO_POOLED_COMPARISON',self.r['scope'])
        self.assertNotIn('combined_score',self.r)
    def test_altered_source_refused(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'source.json';p.write_bytes(SOURCE.read_bytes()+b'\n')
            with self.assertRaises(ValueError):G.read(p)
if __name__=='__main__':unittest.main()
