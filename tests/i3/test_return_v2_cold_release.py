"""Synthetic immutable release/cold readback boundary; no external calls or life."""
import io,json,pathlib,unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch,MagicMock
from urllib.error import HTTPError
from email.message import Message
from tools import i3_return_v2_cold_release as C
from tools import i3_return_v2_custody_packet as P
from tools import i3_return_v2_custody_release as R
from tools import i3_return_v2_launch as L
class Response(io.BytesIO):
 def __init__(self,url,body):super().__init__(body);self.url=url;self.status=200
 def geturl(self):return self.url
class ColdRelease(unittest.TestCase):
 def test_no_bearer_on_storage_and_exact_readback(self):
    body=b'fixture raw';desthost='https://example.blob.core.windows.net/signed?fictional';opener=MagicMock();calls=[]
    def respond(req,timeout):
      calls.append(req)
      if len(calls)==1:
        self.assertEqual(req.get_header('Authorization'),'Bearer read-token');self.assertEqual(req.get_header('Accept'),'application/octet-stream');hdr=Message();hdr['Location']=desthost;raise HTTPError(req.full_url,302,'fixture',hdr,io.BytesIO())
      self.assertIsNone(req.get_header('Authorization'));return Response(desthost,body)
    opener.open.side_effect=respond
    with TemporaryDirectory() as d:
      out=pathlib.Path(d)/'raw';res=C.download_release_asset('read-token',1,out,len(body),C.h(body),opener);self.assertEqual(out.read_bytes(),body);self.assertEqual(res,{'id':1,'bytes':len(body),'sha256':C.h(body)})
      with self.assertRaises(PermissionError):C.download_release_asset('read-token',1,out,len(body),C.h(body),opener)
    self.assertEqual(len(calls),2)
 def test_foreign_redirect_and_hash_mismatch(self):
    raw=b'raw';opener=MagicMock()
    def foreign(req,timeout):hdr=Message();hdr['Location']='https://evil.invalid/foo';raise HTTPError(req.full_url,302,'fixture',hdr,io.BytesIO())
    opener.open.side_effect=foreign
    with TemporaryDirectory() as d:
      out=pathlib.Path(d)/'raw';self.assertRaises(PermissionError,C.download_release_asset,'read-token',1,out,len(raw),C.h(raw),opener);self.assertFalse(out.exists());self.assertEqual(opener.open.call_count,1)
    opener.open.side_effect=lambda req,timeout:Response(req.full_url,b'bad')
    with TemporaryDirectory() as d:
      out=pathlib.Path(d)/'raw';self.assertRaises(PermissionError,C.download_release_asset,'read-token',1,out,len(raw),C.h(raw),opener);self.assertFalse(out.exists());self.assertTrue(out.with_name('raw.part').exists())
 def test_exact_raw_release_roster_and_marker_scope(self):
    target='a'*40;rid=99;raws={name:(name+' fixture').encode() for name in R.ASSETS};listed=[{'id':i,'name':k,'size':len(v),'digest':'sha256:'+C.h(v),'state':'uploaded'} for i,(k,v) in enumerate(sorted(raws.items()),1)];rel={'id':rid,'tag_name':R.TAG,'target_commitish':target,'draft':False,'immutable':True};m={'allocation':{'sha256':'a'*64},'local_reservation':{'commitment_sha256':'b'*64},'source':{'engine_and_native_transport_commit':'c'*40}};reader=MagicMock()
    def get(path):
      if path=='':return {'full_name':L.REPO,'id':C.A.REPO_ID}
      if path.startswith('/git/ref/tags/'):return {'object':{'type':'commit','sha':target}}
      return rel
    reader.get.side_effect=get
    def download(aid,p,size,digest):
      a=next(x for x in listed if x['id']==aid);b=raws[a['name']];p.write_bytes(b);return {'id':aid,'bytes':len(b),'sha256':C.h(b)}
    with TemporaryDirectory() as d,patch.object(L,'all_pages',return_value=listed),patch.object(R,'bound_packet',return_value=({'commit':target},b'fixture-marker')) as bound,patch.object(R,'verify_consumption') as verify:
      out=pathlib.Path(d)/'raw';assets,receipt,claim=C.fetch_raw(reader,download,out,m);self.assertEqual(assets,raws);self.assertEqual(receipt['target'],target);self.assertTrue(receipt['remote_consumed_marker_verified']);verify.assert_called_once_with(reader,{'commit':target},b'fixture-marker');bound.assert_called_once()
    rel['immutable']=False
    with TemporaryDirectory() as d:
      out=pathlib.Path(d)/'raw';self.assertRaises(PermissionError,C.fetch_raw,reader,download,out,m);self.assertFalse(out.exists())
 def test_anchor_duplicate_invalidates_both_and_one_valid_is_detached(self):
    run=321;head='a'*40;claim={'claim':{'run_id':run,'launcher_commit':head}};ids=[C.P.LABELS[0],C.P.LABELS[1]]
    with TemporaryDirectory() as d:
      root=pathlib.Path(d);rows=[{'unit':u} for u in C.P.LABELS]
      for n,u in enumerate(ids):
        receipt=P.canonical({'native_head':'b'*64});p=root/('units/'+u+'/RECEIPT.json');p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(receipt);anchor={'unit':u,'run_id':run,'native_head':'b'*64,'receipt_sha256':C.h(receipt)};p=root/('anchors/'+u+'.json');p.parent.mkdir(parents=True,exist_ok=True);raw=P.canonical(anchor);p.write_bytes(raw);rows[n].update(anchor=anchor,custody='ANCHOR_ACKNOWLEDGED',acknowledgment={'artifact_id':8,'run_id':run,'run_attempt':1,'unit':u,'downloaded_anchor_sha256':C.h(raw),'artifact_zip_sha256':'c'*64})
      disp=root/'DISPOSITIONS.json';disp.write_bytes(P.canonical(rows));reader=MagicMock();reader.get.return_value={'size_in_bytes':100}
      with patch.object(C.A,'verify_uploaded') as verify:
        expected,states=C.verified_anchors(reader,root,claim);self.assertEqual(expected,{});self.assertEqual(len(states),16);verify.assert_not_called()
      rows[1]={'unit':ids[1]};disp.write_bytes(P.canonical(rows))
      with patch.object(C.A,'verify_uploaded',side_effect=lambda api,**kw:(8,C.h(kw['expected']),'c'*64)) as verify:
        expected,states=C.verified_anchors(reader,root,claim);self.assertEqual(set(expected),{ids[0]});self.assertEqual(states[0]['status'],'REMOTE_ANCHOR_VERIFIED');verify.assert_called_once()
 def test_cold_reader_never_trusts_mutated_restore(self):
    from tools import i3_dev_native_archive as archive
    with TemporaryDirectory() as d:
      root=pathlib.Path(d);p=root/'batch';p.mkdir();f=p/'test';f.write_bytes(b'copy');restore={'status':'STOPPED_RAW_RESTORATION_BYTES_ONLY','files':{'batch/test':{'bytes':4,'sha256':C.h(b'copy')}}};m={'allocation':{'sha256':'a'*64},'local_reservation':{'commitment_sha256':'b'*64}}
      with patch.object(archive,'read_archived_return_batch',return_value={'gate':{'disposition':'INCOMPLETE_DEV_COVERAGE'}}) as cold:
        r=C.reduce_stopped(root,b'fixture',m,{},[],restore);self.assertEqual(r['scientific_verdict'],'NOT_ISSUED');cold.assert_called_once()
      with patch.object(archive,'read_archived_return_batch',side_effect=lambda *a,**kw:(f.write_bytes(b'bad'),{} )[1]):
        with self.assertRaises(PermissionError):C.reduce_stopped(root,b'fixture',m,{},[],restore)
 def test_cold_composition_preserves_incomplete_without_inventing_gate(self):
    with TemporaryDirectory() as d:
      root=pathlib.Path(d);out=root/'cold';m={'custody':{'cold_assets':['COLD_REPORT.json','COLD_LOG.txt','RESTORATION_REPORT.json','INPUT_SHA256.json']}};manifest=root/'fixture';manifest.write_bytes(b'fake');rows=[{'unit':u,'status':'ANCHOR_NOT_VERIFIED'} for u in P.LABELS];remote={'release_id':8,'target':'a'*40}
      def restore_bound(assets,claim,remote,evidence,restored,m):
        restored.mkdir();(restored/'INPUT_SHA256.json').write_bytes(b'fixture input');return {'files':{}},b'fixture allocation'
      with patch.object(C.F,'MANIFEST',manifest),patch.object(C.F,'read_manifest',return_value=m),patch.object(C,'fetch_raw',return_value=({},remote,{})),patch.object(C,'fetch_prereg_evidence',return_value=b'fixture'),patch.object(C,'restore_bound',side_effect=restore_bound),patch.object(C,'verified_anchors',return_value=({},rows)),patch.object(C,'reduce_stopped',side_effect=PermissionError('fixture invalid batch')):
        res=C.prepare_cold(MagicMock(),MagicMock(),out);self.assertEqual(res['status'],'RETURN_V2_COLD_BATCH_UNVERIFIED');self.assertEqual(res['remote_anchor_count'],0);self.assertEqual(res['assigned'],16);self.assertEqual(res['publication_authority'],'NONE');report=json.loads((out/'cold-assets/COLD_REPORT.json').read_bytes());self.assertIsNone(report['result']);self.assertEqual(len(report['remote_anchors']),16);self.assertEqual(set(res['cold_assets']),set(m['custody']['cold_assets']))
if __name__=='__main__':unittest.main()
