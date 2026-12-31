import json,hashlib,unittest
from tools.i3_origin_marginal_lag_agreement_dev.schedule_structures import design,PROFILES,old_design,stock_capture_profiles
from tools.i3_origin_marginal_lag_agreement_dev.schedule import stock,PATTERNS
class T(unittest.TestCase):
 def test_new_unique_origin_profiles(self):
  old={tuple(c[k]) for c in old_design()['cells'] for k in ('origin_low_capture_bits','origin_high_capture_bits')};new=design();origin=[tuple(s) for c in new['cells'] for s in c['origin_profiles'].values()];self.assertEqual(len(old),39);self.assertEqual(len(origin),len(set(origin)));self.assertEqual(len(origin),64);self.assertFalse(old&set(origin));self.assertEqual(len(new['cells']),16)
 def test_fixed_design_digest(self):
  b=json.dumps(design(),sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n';self.assertEqual(hashlib.sha256(b).hexdigest(),'26406256c6ba9e0bef03367e9ba230602e699aaa9bda817910ba025eeb47466f')
 def test_segment_structural_matching(self):
  def agree(z,k):return sum(x==y for x,y in zip(z,z[k:]))
  for c in design()['cells']:
   rows=c['origin_profiles'];self.assertEqual(set(rows),set(PROFILES));self.assertEqual(len({(agree(z,1),agree(z,2)) for z in rows.values()}),1)
   for j in range(3):
    p={k:row[j*16:j*16+16] for k,row in rows.items()};self.assertEqual(len({(tuple(v[:3]),tuple(v[-3:]),agree(v,1),agree(v,2)) for v in p.values()}),1)
    for k,v in p.items():self.assertEqual((len(v),sum(v),agree(v,3)),(16,8,3 if PROFILES[k][j]=='L' else 11))
 def test_world_stock_terminal_never_scored(self):
  for c in design()['cells']:
   k=(c['block'],c['root'],c['alternative'],c['replicate']);self.assertEqual(stock_capture_profiles(*k),c)
   for p in PATTERNS:
    for which,bits in [('origin',c['origin_profiles'][p]),('alternative',c['alternative_capture_bits'])]:self.assertEqual(stock(*k,p,which),bits+[bits[-1]])
 def test_unknown_profile_rejected(self):
  with self.assertRaises(ValueError):stock('primary','compact3x2','persistent-alternative',0,'lag3-low','origin')
if __name__=='__main__':unittest.main()
