"""One canonical writer/reader protocol; no actual marker or native life."""
import json,os,tempfile,unittest
from pathlib import Path
from tools.i3_hydration_load_v2_dev.marker_handoff import encode,decode,read,writer,expected_from_inputs,verify_inputs
from tools.i3_history_nonperiodic_support_dev.phase_contract import canon,h

class Handoff(unittest.TestCase):
    def setUp(self):
        self.v=expected_from_inputs('a'*40,b'plan',b'binding',b'delta',b'marker')
    def test_exact_canonical_roundtrip(self):
        raw=encode(self.v)
        self.assertEqual(raw,canon(self.v)+b'\n')
        self.assertEqual(decode(raw),self.v)
        self.assertEqual(raw[-1:],b'\n')
    def test_exact_regression_and_other_ambiguous_bytes_refused(self):
        raw=encode(self.v)
        for bad in (raw[:-1],raw+b'\n',b' '+raw,raw.replace(b'"plan_sha256":',b'"plan_sha256":"bad","plan_sha256":',1)):
            with self.subTest(bad=bad[-10:]),self.assertRaises(ValueError):decode(bad)
        for k,v in (('marker_commit','z'*40),('plan_sha256','a'*63)):
            bad=self.v|{k:v}
            with self.assertRaises(ValueError):encode(bad)
    def test_create_only_private_and_input_bound(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td).resolve();p=root/'expected.json'
            self.assertEqual(writer(p,self.v),h(p.read_bytes()))
            self.assertEqual(p.stat().st_mode&0o777,0o600)
            self.assertEqual(verify_inputs(p,'a'*40,b'plan',b'binding',b'delta',b'marker'),self.v)
            with self.assertRaises(ValueError):verify_inputs(p,'b'*40,b'plan',b'binding',b'delta',b'marker')
            with self.assertRaises(ValueError):writer(p,self.v)
            alias=root/'alias';alias.symlink_to(p)
            with self.assertRaises(ValueError):read(alias)
            with self.assertRaises(ValueError):writer(alias,self.v)
            p.chmod(0o644)
            with self.assertRaises(ValueError):read(p)

if __name__=='__main__':unittest.main()
