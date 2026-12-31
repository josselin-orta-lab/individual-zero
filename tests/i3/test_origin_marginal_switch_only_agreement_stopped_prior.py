import json,unittest,hashlib,copy
from pathlib import Path
from tools.i3_origin_marginal_switch_only_agreement_dev import stopped_prior as S
ROOT=Path(__file__).resolve().parents[2]
DOC=ROOT/'docs/research/studies/i3-internal-twenty-seven-cohort-three-stops-ledger-20261231'
class T(unittest.TestCase):
 def test_exact_extension_and_frozen_ledger(self):
  r=S.registry(DOC/'STOP_REGISTRY.json');b=(DOC/'COORDINATE_EXTENSION.json').read_bytes()
  self.assertEqual(hashlib.sha256(b).hexdigest(),'166d87bc45db15607ee2725118f20ee04ca90c8f95a88413c158bc70e331261c')
  v=json.loads(b);old=(ROOT/'docs/research/studies/i3-internal-twenty-seven-cohort-ledger-20261231/COHORT_LEDGER.json').read_bytes()
  self.assertEqual(hashlib.sha256(old).hexdigest(),v['prior_ledger_sha256']);self.assertEqual(json.loads(old)['known_consumed_coordinates']+r['consumed_coordinates'],v['known_consumed_coords'])
  self.assertEqual(v['known_consumed_coords'],4464);self.assertEqual(v['third_stop']['native_lives'],0);self.assertEqual(v['third_stop']['motor_ticks'],0);self.assertEqual(v['scientific_verdict'],'NOT_ISSUED')
  self.assertEqual(len(r['files']),24);self.assertEqual(sum(f['bytes'] for f in r['files'].values()),v['third_stop']['stored_bytes'])
 def test_wrong_stop_bytes_fail_closed_without_mutating_known(self):
  r=S.registry(DOC/'STOP_REGISTRY.json');before={7};seen=set(before)
  with self.assertRaises((ValueError,RuntimeError)):S.verify(lambda _:b'not exact',seen,r)
  self.assertEqual(seen,before)
 def test_unsafe_root_rejected(self):
  r=S.registry(DOC/'STOP_REGISTRY.json')
  with self.assertRaises((ValueError,RuntimeError)):S.local_stop(Path('relative'),r)
if __name__=='__main__':unittest.main()
