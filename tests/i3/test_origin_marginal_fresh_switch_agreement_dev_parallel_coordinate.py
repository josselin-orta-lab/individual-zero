import gzip,tempfile,unittest,os
from pathlib import Path
from tools.i3_origin_marginal_fresh_switch_agreement_dev.parallel_coordinate import ParallelCoordinateScanner,sha,blob
N=(1<<255)|12345;M=(1<<255)|12346
class Test(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name).resolve();self.raw={'A.json':b'0'+str(N).encode()+b'0'+N.to_bytes(32,'big')+M.to_bytes(32,'little'),'unit-00/ORIGINAL.json.gz':gzip.compress(format(M,'064x').encode()+b' '+format(N,'064X').encode(),mtime=0)}
  self.rows=[]
  for k,b in self.raw.items():
   p=self.root/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);self.rows.append({'path':k,'bytes':len(b),'sha256':sha(b),'git_blob_sha1':blob(b)})
 def tearDown(self):self.tmp.cleanup()
 def test_positive_and_order(self):
  with ParallelCoordinateScanner([N,M],1) as p:serial=p.members(self.root,self.rows)
  with ParallelCoordinateScanner([N,M],2) as p:parallel=p.members(self.root,self.rows);self.assertEqual(p.matches(b'plain'),{})
  self.assertEqual(serial,parallel);self.assertEqual([x['path'] for x in parallel],list(self.raw));self.assertIn(N,parallel[0]['matches']);self.assertIn(M,parallel[1]['decoded_matches'])
 def test_tamper_fails(self):
  (self.root/'A.json').write_bytes(b'tampered')
  with ParallelCoordinateScanner([N,M],2) as p:
   with self.assertRaises((ValueError,TypeError)):p.members(self.root,self.rows)
 def test_rogue_duplicate_symlink_and_lifetime(self):
  with ParallelCoordinateScanner([N,M],1) as p:
   with self.assertRaises(ValueError):p.members(self.root,self.rows+self.rows[:1])
   with self.assertRaises(ValueError):p.members(self.root,[self.rows[0]|{'path':'../escape'}])
   (self.root/'alias').symlink_to('A.json')
   with self.assertRaises(ValueError):p.members(self.root,[self.rows[0]|{'path':'alias'}])
  with self.assertRaises(ValueError):p.members(self.root,self.rows)
 def test_unordered_candidate_and_bound(self):
  with self.assertRaises(ValueError):ParallelCoordinateScanner([M,N])
  with self.assertRaises(ValueError):ParallelCoordinateScanner([N,M],5)
if __name__=='__main__':unittest.main()
