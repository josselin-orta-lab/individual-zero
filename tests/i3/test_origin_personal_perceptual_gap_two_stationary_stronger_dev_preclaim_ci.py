import copy,unittest
from urllib.error import HTTPError
from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev.preclaim_source_ci_gate import check,verify_receipt
S={'source_lock':{'ci_run':1,'ci_head':'1'*40,'source_commit':'2'*40,'ci_tree':'3'*40}}
B={'source_commit':'2'*40,'ci_run':2,'ci_head':'4'*40,'prereg_commit':'5'*40}
TREE='6'*40
class T(unittest.TestCase):
 def test_both_exact_before_quota(self):
  calls=[]
  def verify(*a):calls.append(a);return a[-1]
  def quota():calls.append('quota');return 24
  x=check(S,B,TREE,verify,quota);self.assertEqual(calls,[(1,'1'*40,'2'*40,'3'*40),(2,'4'*40,'5'*40,TREE),'quota']);self.assertTrue(x['runner_ci_verification_still_required'])
 def fault(self,run):
  calls=[]
  def verify(*a):
   calls.append(a)
   if a[0]==run:raise HTTPError('https://api.github.com/repos/example/example/actions/runs/'+str(run),403,'Forbidden',{},None)
   return a[-1]
  with self.assertRaises(HTTPError):check(S,B,TREE,verify,lambda:self.fail('quota after denial'))
  self.assertEqual(len(calls),run)
 def test_403_source_no_retry(self):self.fault(1)
 def test_403_publication_no_retry(self):self.fault(2)
 def test_source_mismatch_fails_before_publication(self):
  calls=[]
  def verify(*a):calls.append(a);return '0'*40
  with self.assertRaises(ValueError):check(S,B,TREE,verify,lambda:self.fail('quota after mismatch'))
  self.assertEqual(len(calls),1)
 def test_publication_mismatch_no_continuation(self):
  calls=[]
  def verify(*a):calls.append(a);return a[-1] if a[0]==1 else '0'*40
  with self.assertRaises(ValueError):check(S,B,TREE,verify,lambda:self.fail('quota after mismatch'))
  self.assertEqual(len(calls),2)
 def test_final_quota_insufficient(self):
  with self.assertRaises(ValueError):check(S,B,TREE,lambda *a:a[-1],lambda:19)
 def test_malformed_no_request(self):
  b=copy.deepcopy(B);b['source_commit']='a'*40
  with self.assertRaises(ValueError):check(S,b,TREE,lambda *a:self.fail('unexpected request'),lambda:self.fail('unexpected quota'))
 def test_runner_receipt_must_be_exact(self):
  r=check(S,B,TREE,lambda *a:a[-1],lambda:25)
  self.assertEqual(verify_receipt(S,B,TREE,r),r)
  for key,val in (('remaining_public_core_quota',19),('runner_ci_verification_still_required',False)):
   bad=copy.deepcopy(r);bad[key]=val
   with self.assertRaises(ValueError):verify_receipt(S,B,TREE,bad)
  bad=copy.deepcopy(r);bad['source']['tree']='0'*40
  with self.assertRaises(ValueError):verify_receipt(S,B,TREE,bad)
if __name__=='__main__':unittest.main()
