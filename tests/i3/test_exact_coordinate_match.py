"""Synthetic literal, overlap, binary and fallback cases only."""
import random,unittest,hashlib
from tools.i3_exact_coordinate_match import CoordinateMatcher,patterns
def nums(n):
 return sorted({(1<<255)|int.from_bytes(hashlib.sha256(f'coordinate-test/{i}'.encode()).digest(),'big') for i in range(n)})
class Match(unittest.TestCase):
 def setUp(self):
  self.ns=nums(24);self.m=CoordinateMatcher(self.ns)
 def same(self,b):self.assertEqual(self.m.matches(b),self.m.naive(b))
 def test_empty_and_ascii(self):
  self.same(b'');self.same(b'abc123'*1000);self.same(b'\x00'*1000)
 def test_embedded_overlapping_and_case(self):
  for n in self.ns:
   for p in patterns(n):
    self.same(b'1234567890ABCdef'+p+b'1234567890ABCdef')
    self.same(p+p[1:]+p)
 def test_binary_sparse_and_dense(self):
  rnd=random.Random(107)
  for n in self.ns:
   for p in (n.to_bytes(32,'big'),n.to_bytes(32,'little')):
    self.same(b'X'*10000+p+b'Z'*10000)
    self.same(rnd.randbytes(30000)+p+rnd.randbytes(30000))
 def test_random_buffers_and_insertions(self):
  rnd=random.Random(17);allp=sorted({p for n in self.ns for p in patterns(n)})
  for i in range(250):
   b=bytearray(rnd.randbytes(rnd.randrange(0,2000)))
   for j in range(i%5):
    q=rnd.choice(allp);k=rnd.randrange(len(b)+1);b[k:k]=q
   self.same(bytes(b))
 def test_long_text_run_fallback(self):
  n=self.ns[0];b=b'A'*15000+format(n,'064X').encode()+b'0'*15000+str(n).encode()+b'1'*15000
  self.same(b)
 def test_palindromic_binary_and_mixed_representations(self):
  b=bytes([0xAA])*32;n=int.from_bytes(b,'big');m=CoordinateMatcher([n]);self.assertEqual(m.matches(b*2),m.naive(b*2))
 def test_numeric_extremes_and_string_boundaries(self):
  ns=sorted({1<<255,10**77, (1<<256)-1});m=CoordinateMatcher(ns)
  self.assertEqual({len(str(n)) for n in ns},{77,78})
  for n in ns:
   for pat in patterns(n):
    for raw in (pat,b'0'+pat+b'0',b'F'*64+pat+b'F'*64,b'\x00'+pat+b'\xff'):
     self.assertEqual(m.matches(raw),m.naive(raw))
 def test_exact_case_not_casefolded(self):
  n=nums(1)[0];m=CoordinateMatcher([n]);v=format(n,'064x').encode();mixed=b''.join(bytes([b-32 if i%2==0 and 97<=b<=102 else b]) for i,b in enumerate(v))
  if mixed not in patterns(n):self.assertEqual(m.matches(mixed),{})
  self.assertEqual(m.matches(v),m.naive(v))
 def test_malformed_rejected(self):
  for a in ([],[1],[self.ns[0],self.ns[0]],[self.ns[1],self.ns[0]]):
   with self.assertRaises(ValueError):CoordinateMatcher(a)
if __name__=='__main__':unittest.main()
