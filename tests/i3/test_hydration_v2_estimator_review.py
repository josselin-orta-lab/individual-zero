import hashlib
import tempfile
import unittest
from pathlib import Path
from tools.i3_hydration_v2_estimator_review import read,summarize,canonical
class QualityTest(unittest.TestCase):
    def test_empty_labels_are_undefined(self):
        s=summarize([])
        self.assertEqual(s['labels'],0)
        self.assertIsNone(s['mean'])
        self.assertEqual(s['empirical_boundary_wrong'],0)
    def test_same_row_errors_and_boundaries(self):
        rows=[{'external_same_tick_origin_bit':True,'empirical_q':0.,'squared_errors':{'baseline_p':.25,'empirical_q':1.,'support_shrunk_q':.5625}},
              {'external_same_tick_origin_bit':False,'empirical_q':0.,'squared_errors':{'baseline_p':.25,'empirical_q':0.,'support_shrunk_q':.0625}}]
        s=summarize(rows)
        self.assertEqual(s['labels'],2);self.assertEqual(s['wet'],1)
        self.assertEqual(s['empirical_boundary_count'],2);self.assertEqual(s['empirical_boundary_wrong'],1)
        self.assertEqual(s['mean'],{'baseline_p':.25,'empirical_q':.5,'support_shrunk_q':.3125})
        self.assertEqual(s['vs_baseline_row_sign_counts']['empirical_q'],{'higher':1,'lower':1})
    def test_pins_and_canonical_bytes(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'test.json';raw=canonical({'a':1});p.write_bytes(raw)
            self.assertEqual(read(p,hashlib.sha256(raw).hexdigest()),{'a':1})
            p.write_bytes(raw[:-1])
            with self.assertRaisesRegex(ValueError,'SHA differs'):read(p,hashlib.sha256(raw).hexdigest())
            with self.assertRaisesRegex(ValueError,'not canonical'):read(p,hashlib.sha256(raw[:-1]).hexdigest())
if __name__=='__main__':unittest.main()
