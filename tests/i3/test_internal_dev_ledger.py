"""Synthetic integrity falsifiers; no fixture starts a native engine."""
from pathlib import Path
from tempfile import TemporaryDirectory
import copy,unittest
from tools import i3_internal_dev_ledger as L

class LedgerContracts(unittest.TestCase):
 def temp(self):
  t=TemporaryDirectory();self.addCleanup(t.cleanup);return Path(t.name)
 def build(self,extra=False):
  root=self.temp();names=L.expected_members(1);files=[]
  for name in sorted(names):
   p=root/name;p.parent.mkdir(parents=True,exist_ok=True);b=('fixture:'+name+'\n').encode();p.write_bytes(b);files.append({'path':name,'bytes':len(b),'sha256':L.h(b),'git_blob_sha1':L.blob(b)})
  total=sum(x['bytes'] for x in files);raw=L.canon({'schema':'FIXTURE','files':files,'total_bytes':total,'scientific_verdict':'NOT_ISSUED'});(root/'CUSTODY_INVENTORY.json').write_bytes(raw)
  if extra:(root/'REMOTE_COLD_RECHECK.json').write_bytes((root/'COLD_REPORT.json').read_bytes())
  return root,{'assigned':1,'inventory_sha256':L.h(raw),'local_extra_report_permitted':extra,'files':len(files)+1,'total_bytes':total+len(raw)}
 def test_exact_custody_and_optional_local_only_recheck(self):
  for extra in (False,True):
   root,s=self.build(extra);proof=L.check_inventory(root,s);self.assertEqual(proof['files'],s['files']);self.assertEqual(proof['bytes'],s['total_bytes']);self.assertEqual(proof['local_only_recheck'],extra)
 def test_altered_member_and_wrong_inventory_digest(self):
  root,s=self.build();(root/'unit-00/ORIGINAL.json.gz').write_bytes(b'changed');self.assertRaises(PermissionError,L.check_inventory,root,s)
  root,s=self.build();self.assertRaises(PermissionError,L.check_inventory,root,s|{'inventory_sha256':'0'*64})
 def test_no_missing_or_extra_files_dirs(self):
  for how in ('missing','extra','directory','symlink'):
   root,s=self.build();p=root/'unit-00/RECEIPT.json'
   if how=='missing':p.unlink()
   if how=='extra':(root/'unexpected.txt').write_text('fixture')
   if how=='directory':(root/'unit-01').mkdir()
   if how=='symlink':p.unlink();p.symlink_to(root/'PLAN.json')
   self.assertRaises(PermissionError,L.check_inventory,root,s)
 def test_sidecar_is_not_a_remote_original(self):
  root,s=self.build(True);(root/'REMOTE_COLD_RECHECK.json').write_bytes(b'other');self.assertRaises(PermissionError,L.check_inventory,root,s)
  root,s=self.build(True);self.assertRaises(PermissionError,L.check_inventory,root,s|{'local_extra_report_permitted':False})
 def test_coordinates_are_disjoint_positive_256bit(self):
  p={'units':[{'unit':'a','index':(1<<255)+1,'seed':(1<<255)+2},{'unit':'b','index':(1<<255)+3,'seed':(1<<255)+4}]};seen=set();self.assertEqual(L.coords(p,seen),4);self.assertRaises(PermissionError,L.coords,p,seen)
  for v in (1,-(1<<255),1<<256,True,p['units'][0]['seed']):
   q=copy.deepcopy(p);q['units'][0]['index']=v;self.assertRaises(PermissionError,L.coords,q,set())
 def test_duplicate_keys_and_noncanonical(self):
  self.assertRaises(PermissionError,L.strict,b'{"k":1,"k":1}\n');self.assertRaises(PermissionError,L.strict,b'{"k": 1}\n')
 def test_registry_and_source_not_substitutable(self):
  root=self.temp();registry=root/'reg.json';registry.write_bytes(L.canon({'schema':'fixture'}));self.assertRaises(PermissionError,L.audit,root,registry,root/'roots.json')
  module='tools.i3_fake_dev';folder=root/'tools/i3_fake_dev';folder.mkdir(parents=True);pins={}
  for n in ('__init__.py','verify.py','cold.py'):
   (folder/n).write_bytes(b'fixture');pins['tools/i3_fake_dev/'+n]=L.h(b'fixture')
  pins['tools/i3_fake_dev/cold.py']='0'*64;self.assertRaises(PermissionError,L.bind_source,root,{'module':module,'source_pins':pins})
if __name__=='__main__':unittest.main()
