"""Synthetic stopped archive readback: no World, Mind, SQLite or network."""
import io,tarfile,gzip,unittest,pathlib
from tempfile import TemporaryDirectory
from tools import i3_return_v2_cold_restore as C
from tools import i3_return_v2_custody_packet as P
class ColdRestore(unittest.TestCase):
 def fixture(self,extra=None,wrong_inventory=False,unclassified=False):
  files={k:(k+' fixture\n').encode() for k in ('OPERATIONAL_MANIFEST_V1.json','ALLOCATION_V2.json','INPUT_SHA256.json','RUN_BINDING.json','REMOTE_RECEIPT.json','ANCHORS.json','batch/i3_dev_batch_reservations.sqlite3')};meta={k:{'bytes':len(v),'sha256':C.h(v)} for k,v in files.items()}
  if wrong_inventory:meta['ALLOCATION_V2.json']['sha256']='0'*64
  inv=P.canonical({'data_files':meta,'unclassified':['fixture error'] if unclassified else []});buf=io.BytesIO()
  with tarfile.open(fileobj=buf,mode='w:gz') as t:
   for name,b in [*files.items(),('SNAPSHOT_INVENTORY.json',inv)]:P.tar_put(t,name,b)
   if extra:
    name,mode=extra
    if mode=='link':m=tarfile.TarInfo(name);m.type=tarfile.SYMTYPE;m.linkname='/tmp/foreign';t.addfile(m)
    else:P.tar_put(t,name,b'foreign')
  raw=buf.getvalue();receipt=P.canonical({'status':'LOCAL_SNAPSHOT_READBACK_ONLY','originals_sha256':C.h(raw),'originals_bytes':len(raw),'inventory_sha256':C.h(inv)});return raw,receipt,files,inv
 def test_exact_isolated_restore_and_no_reuse(self):
  raw,receipt,files,inv=self.fixture()
  with TemporaryDirectory() as d:
   root=pathlib.Path(d)/'restored';res=C.restore(raw,receipt,root);self.assertEqual(res['status'],'STOPPED_RAW_RESTORATION_BYTES_ONLY');self.assertEqual(res['remote_authority'],'NONE');self.assertEqual(len(res['files']),len(files)+1)
   for k,v in files.items():self.assertEqual((root/k).read_bytes(),v)
   self.assertEqual((root/'SNAPSHOT_INVENTORY.json').read_bytes(),inv)
   with self.assertRaises(PermissionError):C.restore(raw,receipt,root)
 def test_no_traversal_links_duplicates_unclassified_or_false_digest(self):
  for args in ({'extra':('../foreign','file')},{'extra':('ALLOCATION_V2.json','file')},{'extra':('units/primary/corridor/b3/p0/RECEIPT.json','link')},{'extra':('other.txt','file')},{'wrong_inventory':True},{'unclassified':True}):
   with self.subTest(args=args),TemporaryDirectory() as d:
    raw,receipt,_,_=self.fixture(**args);root=pathlib.Path(d)/'restored'
    with self.assertRaises(PermissionError):C.restore(raw,receipt,root)
    self.assertFalse(root.exists())
 def test_wrong_outer_digest_and_existing_symlink(self):
  raw,receipt,_,_=self.fixture()
  with TemporaryDirectory() as d:
   root=pathlib.Path(d)/'restored'
   with self.assertRaises(PermissionError):C.restore(raw+b'wrong',receipt,root)
   root.symlink_to(pathlib.Path(d)/'missing')
   with self.assertRaises(PermissionError):C.restore(raw,receipt,root)
if __name__=='__main__':unittest.main()
