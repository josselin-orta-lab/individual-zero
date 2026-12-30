import os,sys,subprocess,tempfile,pathlib,unittest,json
from i3.modules.body import CognitiveBudget,BodyLaws
from tools.i3_optional_acquisition_dev.optional_gate import Offer,Prior
from tools.i3_optional_acquisition_dev.bound_gate import Occurrence,digest
from tools.i3_optional_acquisition_dev.durable_gate import DurableGate,Journal,inspect,key

def occ(arm='fixture-a'):
 return Occurrence('a'*64,'b'*64,arm,5,'PERSONAL_RETURN_INFORMATION_CANDIDATE',3)
def build(root,o=None,mode='visible'):
 o=o or occ();b=CognitiveBudget((100.,60.,45.,90.,100.),BodyLaws());return o,b,DurableGate(root,o,b,Offer(True,True),Prior(.5,1.),mode)
class Durable(unittest.TestCase):
 def temp(self):
  x=tempfile.TemporaryDirectory();self.addCleanup(x.cleanup);return pathlib.Path(x.name)
 def child_env(self):
  env=os.environ.copy();env['PYTHONPATH']=os.pathsep.join([str(pathlib.Path(__file__).resolve().parent),str(pathlib.Path(__file__).resolve().parents[2]),env.get('PYTHONPATH','')]);return env
 def child(self,root,script):
  return subprocess.run([sys.executable,'-B','-c',script,str(root)],env=self.child_env(),capture_output=True,timeout=10)
 def test_complete_reopen_and_duplicate_rejected(self):
  root=self.temp();o,b,g=build(root);self.assertEqual(g.run(lambda:.7)['consumer_value'],.7);r=inspect(root,o,digest(g.context));self.assertEqual(r['status'],'COMPLETE_FIXTURE_VERIFIED');self.assertTrue(r['context_externally_supplied']);self.assertEqual(inspect(root,o)['status'],'COMPLETE_FIXTURE_SELF_BOUND_ONLY');self.assertRaises(ValueError,inspect,root,o,'0'*64);self.assertTrue(r['source_entered_marker']);self.assertFalse(r['may_retry']);_,_,h=build(root,o,'masked');self.assertRaises(FileExistsError,h.run,lambda:.3)
 def test_supplier_crash_real_process_and_no_retry(self):
  root=self.temp();code='''import os,sys\nfrom test_i3_optional_durable import build\nfrom pathlib import Path\no,b,g=build(Path(sys.argv[1]));g.run(lambda:os._exit(77))''';p=self.child(root,code);self.assertEqual(p.returncode,77,p.stderr);r=inspect(root,occ());self.assertEqual(r['status'],'CLAIMED_PARTIAL_STOP_NO_RETRY');self.assertTrue(r['source_entered_marker']);self.assertEqual(r['source_completion'],'UNKNOWN_OR_UNSEALED');self.assertEqual(r['event_count'],7);o,b,g=build(root);called=[];self.assertRaises(FileExistsError,g.run,lambda:called.append(1) or .1);self.assertEqual(called,[])
 def test_crash_after_claim_before_appraisal(self):
  root=self.temp();code='''import os,sys\nfrom test_i3_optional_durable import build\nfrom tools.i3_optional_acquisition_dev.durable_gate import Journal\nfrom pathlib import Path\no,b,g=build(Path(sys.argv[1]));j=Journal(g.root,o,g.context);os._exit(78)''';p=self.child(root,code);self.assertEqual(p.returncode,78,p.stderr);r=inspect(root,occ());self.assertEqual(r['status'],'CLAIMED_PARTIAL_STOP_NO_RETRY');self.assertFalse(r['source_entered_marker']);self.assertEqual(r['event_count'],0);o,b,g=build(root);self.assertRaises(FileExistsError,g.run,lambda:.1)
 def test_empty_claim_directory_burns(self):
  root=self.temp();(root/key(occ())).mkdir(mode=0o700);self.assertEqual(inspect(root,occ())['status'],'CLAIM_DIRECTORY_ONLY_STOP_NO_RETRY');o,b,g=build(root);self.assertRaises(FileExistsError,g.run,lambda:.1)
 def test_concurrent_process_only_one_enters_supplier(self):
  root=self.temp();code='''import sys\nfrom pathlib import Path\nfrom test_i3_optional_durable import build\no,b,g=build(Path(sys.argv[1]));\ntry:g.run(lambda:print('supplier',flush=True) or .7)\nexcept FileExistsError:sys.exit(2)''';ps=[subprocess.Popen([sys.executable,'-B','-c',code,str(root)],env=self.child_env(),stdout=subprocess.PIPE,stderr=subprocess.PIPE) for _ in range(2)];out=[p.communicate(timeout=10) for p in ps];self.assertEqual(sorted(p.returncode for p in ps),[0,2]);self.assertEqual(sum(a.count(b'supplier') for a,b in out),1);self.assertEqual(inspect(root,occ())['status'],'COMPLETE_FIXTURE_SELF_BOUND_ONLY')
 def test_changed_event_or_gap_refused(self):
  root=self.temp();o,b,g=build(root);g.run(lambda:.7);p=root/key(o)/'EVENT-0003.json';raw=json.loads(p.read_bytes());raw['event']['work']['cycles']=99;p.write_text(json.dumps(raw,sort_keys=True,separators=(',',':'))+'\n');self.assertRaises(ValueError,inspect,root,o)
 def test_masked_receipt_and_private_permissions(self):
  root=self.temp();o,b,g=build(root,mode='masked');self.assertIsNone(g.run(lambda:.7)['consumer_value']);r=inspect(root,o,digest(g.context));self.assertTrue(r['verification']['accepted']);self.assertTrue(r['context_externally_supplied']);p=root/key(o);self.assertEqual(p.stat().st_mode&0o777,0o700);self.assertTrue(all(f.stat().st_mode&0o777==0o600 for f in p.iterdir()))
if __name__=='__main__':unittest.main()
