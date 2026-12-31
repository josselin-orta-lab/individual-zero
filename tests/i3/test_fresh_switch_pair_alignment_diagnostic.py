import unittest
from fractions import Fraction as F
from tools.i3_fresh_switch_pair_alignment_diagnostic import stats,cell,audit
def row(pair,p,y):
    return dict(pair=pair,label=y,source_truth_external=True,prediction=dict(p=p,subjective_bit=True,support=2),full_agreement='1/2',native_reference=.5,oldest_disjoint='1/2')
class PairAlignment(unittest.TestCase):
    def test_exact_identity(self):
        x=stats([row('a','3/4',True),row('a','3/4',False)])
        self.assertEqual(x['dispersion'],F(1,16));self.assertEqual(x['alignment'],0);self.assertEqual(x['newest_mse'],F(5,16))
    def test_weights_and_loo(self):
        x=cell([row('a','3/4',True)]*3+[row('b','3/4',False)])
        self.assertEqual(F(x['equal_pair']['newest_mse']['exact']),F(5,16));self.assertEqual(F(x['row_weighted']['newest_mse']['exact']),F(3,16))
        self.assertEqual(x['leave_one_pair_out_delta_vs_constant']['negative_count'],1);self.assertEqual(x['leave_one_pair_out_delta_vs_constant']['positive_count'],1)
    def test_zero_support_is_not_excluded(self):
        x=stats([row('a','1/2',True)]);self.assertEqual(x['newest_mse'],F(1,4));self.assertEqual(x['ties'],1)
    def test_reject_invalid(self):
        with self.assertRaises(ValueError):stats([row('a','5/4',True)])
        with self.assertRaises(ValueError):stats([row('a','1/2',1)])
    def test_exact_frozen_diagnostic(self):
        import hashlib,json
        from pathlib import Path
        from tools import i3_fresh_switch_pair_alignment_diagnostic as D
        root=Path(D.__file__).resolve().parents[1]
        s=root/'docs/research/studies/i3-internal-twenty-eight-cohort-three-stops-ledger-20261231'
        b=(s/'FRESH_SWITCH_AGREEMENT_READOUT.json').read_bytes();pin=hashlib.sha256(b).hexdigest()
        self.assertEqual(pin,'a4d4ce44b20fe22fd69b79515de31aabfb963d0f475dd8a4c7e13d2f9079b0d8')
        r=audit(json.loads(b));r['source_sha256']=pin
        actual=json.dumps(r,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()+b'\n'
        self.assertEqual(actual,(s/'PAIR_ALIGNMENT_DIAGNOSTIC.json').read_bytes())
        self.assertEqual(hashlib.sha256(actual).hexdigest(),'1799ad19ad0d32e6d2526f44c116c1364f12054c528ef6a37d91e3330b88c308')
if __name__=='__main__':unittest.main()
