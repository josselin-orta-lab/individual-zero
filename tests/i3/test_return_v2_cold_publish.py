"""Synthetic exact cold publication paths; no external writes or native run."""
import pathlib,unittest,copy
from tempfile import TemporaryDirectory
from unittest.mock import patch,MagicMock
from tools import i3_return_v2_cold_publish as C
from tools import i3_return_v2_custody_packet as P
from tools import i3_return_v2_custody_release as R
from tools import i3_return_v2_launch as L
from tools import i3_return_v2_operational_manifest as F

class ColdPublish(unittest.TestCase):
 def setUp(self):
    self.m={'allocation':{'sha256':'a'*64},'local_reservation':{'commitment_sha256':'b'*64},'custody':{'cold_assets':sorted(C.ASSETS),'input_bundle_sha256':'c'*64,'input_bundle_bytes':123}};self.target='e'*40;self.raw={'release_id':8,'target':self.target,'assets':[{'name':name,'id':i,'bytes':3,'sha256':'d'*64} for i,name in enumerate(sorted(R.ASSETS),1)],'remote_consumed_marker_verified':True,'scope':'INTERNAL_IMMUTABLE_RAW_READBACK_ONLY'};rows=[{'unit':u,'status':'ANCHOR_NOT_VERIFIED'} for u in P.LABELS]
    self.report={'status':'RETURN_V2_COLD_BATCH_UNVERIFIED','remote_anchors':rows,'result':None,'scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED','raw_release':self.raw,'manifest_sha256':F.MANIFEST_SHA256,'assigned':16,'publication_authority':'NONE'};self.restoration={'status':'INDEPENDENT_PROCESS_LOCAL_BYTES_READBACK_ONLY','raw_release':self.raw,'restoration':{'status':'STOPPED_RAW_RESTORATION_BYTES_ONLY','originals_sha256':'d'*64,'originals_bytes':3},'remote_anchor_count':0};self.inputs={'manifest_sha256':F.MANIFEST_SHA256,'allocation_sha256':'a'*64,'expected_input_bundle_sha256':'c'*64,'expected_input_bundle_bytes':123,'bundle_status':'EXACT_BYTES_ONLY_RECHECK_REQUIRED'}
 def assets(self):
    return {'COLD_REPORT.json':P.canonical(self.report),'RESTORATION_REPORT.json':P.canonical(self.restoration),'INPUT_SHA256.json':P.canonical(self.inputs),'COLD_LOG.txt':b'RETURN_V2_COLD_READBACK_ONLY\nRaw release ID: 8\nVerified detached anchors: 0 / 16\nStatus: RETURN_V2_COLD_BATCH_UNVERIFIED\nScientific verdict: NOT_ISSUED\n'}
 def permit(self,root,assets):
    def prepare(reader,download,out):
      c=out/'cold-assets';c.mkdir(parents=True)
      for n,b in assets.items():(c/n).write_bytes(b)
      return {'publication_authority':'NONE','cold_assets':{n:{'sha256':C.h(b),'bytes':len(b)} for n,b in assets.items()}}
    with patch.object(C.C,'prepare_cold',side_effect=prepare):return C.prepare_readback_once(MagicMock(),MagicMock(),root)
 def test_valid_incomplete_is_retained_and_falsifiers(self):
    self.assertEqual(C.cold_payload(self.assets(),self.m),self.raw)
    for key,value in [('scientific_verdict','ISSUED'),('assigned',15),('result',{'gate':'invented'})]:
      assets=self.assets();old=self.report[key];self.report[key]=value
      with self.assertRaises(PermissionError):C.cold_payload(self.assets(),self.m)
      self.report[key]=old
    assets=self.assets();assets['COLD_LOG.txt']=b'arbitrary';self.assertRaises(PermissionError,C.cold_payload,assets,self.m)
 def mock_api(self,assets):
    api=MagicMock();writer=MagicMock();status={'published':False};ids={};target=self.target
    def get(path,**kw):
      if path=='/immutable-releases':return {'enabled':True}
      if path=='/git/ref/tags/'+C.TAG:
        if not status['published']:raise L.RemoteError(path,404)
        return {'object':{'type':'commit','sha':target}}
      if path=='/git/ref/tags/'+R.TAG:return {'object':{'type':'commit','sha':target}}
      if path=='/releases/9':return {'id':9,'tag_name':C.TAG,'target_commitish':target,'draft':not status['published'],'immutable':status['published']}
      raise AssertionError(path)
    api.get.side_effect=get
    def listed(path):
      if path=='/releases':return [{'tag_name':R.TAG}]
      if path=='/releases/9/assets':return [{'id':ids[n],'name':n,'state':'uploaded','size':len(assets[n]),'digest':'sha256:'+C.h(assets[n])} for n in ids]
      raise AssertionError(path)
    api.list_all.side_effect=listed;api.verify_asset.side_effect=lambda aid,size,sha:{'id':aid,'bytes':size,'sha256':sha};writer.create_draft.return_value={'id':9}
    def upload(rid,name,b):
      self.assertEqual(rid,9);self.assertEqual(b,assets[name]);ids[name]=len(ids)+50;return {'id':ids[name],'name':name,'state':'uploaded','size':len(b),'digest':'sha256:'+C.h(b)}
    writer.upload_asset.side_effect=upload;writer.publish_draft_once.side_effect=lambda rid:status.update(published=True) or {'id':rid};return api,writer
 def test_fresh_composition_and_no_retry(self):
    assets=self.assets();api,writer=self.mock_api(assets);journal=MagicMock();factory=MagicMock(return_value=writer)
    with TemporaryDirectory() as d,patch.object(C,'verify_raw') as raw:
      current,permit=self.permit(pathlib.Path(d)/'cold',assets);pub=C.ColdPublisher(api,factory,journal,self.m);res=pub.run(current,permit);self.assertEqual(res['status'],'IMMUTABLE_COLD_READBACK_ONLY');self.assertEqual(set(res['assets']),C.ASSETS);self.assertEqual(res['scientific_verdict'],'NOT_ISSUED');raw.assert_called_once();writer.create_draft.assert_called_once();self.assertEqual(writer.upload_asset.call_count,4);writer.publish_draft_once.assert_called_once();factory.assert_called_once_with(self.target)
      with self.assertRaises(PermissionError):pub.run(current,permit)
      with self.assertRaises(PermissionError):C.ColdPublisher(api,factory,journal,self.m).run(current,permit)
 def test_no_forged_or_mutated_lease_and_failed_absence(self):
    assets=self.assets();api,writer=self.mock_api(assets);factory=MagicMock(return_value=writer)
    with TemporaryDirectory() as d,patch.object(C,'verify_raw') as raw:
      forged=C._ColdPermit(0,pathlib.Path(d),{})
      with self.assertRaises(PermissionError):C.ColdPublisher(api,factory,MagicMock(),self.m).run(assets,forged)
      raw.assert_not_called();current,permit=self.permit(pathlib.Path(d)/'cold',assets);current['COLD_LOG.txt']=b'changed'
      with self.assertRaises(PermissionError):C.ColdPublisher(api,factory,MagicMock(),self.m).run(current,permit)
      raw.assert_not_called();current,permit=self.permit(pathlib.Path(d)/'cold2',assets);api.list_all.side_effect=None;api.list_all.return_value=[{'tag_name':C.TAG}]
      with self.assertRaises(PermissionError):C.ColdPublisher(api,factory,MagicMock(),self.m).run(current,permit)
      factory.assert_not_called();writer.create_draft.assert_not_called()
 def test_raw_release_marker_and_five_byte_readbacks(self):
    import base64,hashlib
    marker=P.canonical({'fixture':'consumed'});blob=hashlib.sha1(b'blob '+str(len(marker)).encode()+b'\0'+marker).hexdigest();receipt=P.canonical({'commit':self.target,'ref':R.REF,'claim':{'fixture':'consumed'},'marker_sha256':C.h(marker),'marker_blob':blob});assets={n:(n+' fixture').encode() for n in R.ASSETS};assets['REMOTE_RECEIPT.json']=receipt;rows=[{'id':i,'name':n,'bytes':len(b),'sha256':C.h(b)} for i,(n,b) in enumerate(sorted(assets.items()),1)];raw=self.raw|{'assets':rows};api=MagicMock();expected={r['id']:r for r in rows};rid=raw['release_id']
    def get(path,**kw):
      if path=='':return {'full_name':L.REPO,'id':C.REPO_ID}
      if path==f'/releases/{rid}':return {'id':rid,'tag_name':R.TAG,'target_commitish':self.target,'immutable':True,'draft':False}
      if path=='/git/ref/tags/'+R.TAG:return {'object':{'type':'commit','sha':self.target}}
      if path=='/git/ref/heads/'+R.REF.removeprefix('refs/heads/'):return {'ref':R.REF,'object':{'type':'commit','sha':self.target}}
      if path=='/contents/'+R.MARKER+'?ref='+self.target:return {'encoding':'base64','sha':blob,'content':base64.b64encode(marker).decode()}
      if path.startswith('/releases/assets/'):return assets[expected[int(path.rsplit('/',1)[1])]['name']]
      raise AssertionError(path)
    api.get.side_effect=get;api.list_all.return_value=[{'id':r['id'],'name':r['name'],'size':r['bytes'],'digest':'sha256:'+r['sha256'],'state':'uploaded'} for r in rows];api.verify_asset.side_effect=lambda aid,size,sha:{'id':aid,'bytes':size,'sha256':sha};C.verify_raw(api,raw);self.assertEqual(api.verify_asset.call_count,5)
    api.list_all.return_value[0]['digest']='sha256:'+'0'*64
    with self.assertRaises(PermissionError):C.verify_raw(api,raw)
 def test_narrow_cold_writer_denies_raw_names(self):
    writer=C.NarrowColdWriter('fictional-token',self.target)
    payload={'tag_name':R.TAG,'target_commitish':self.target,'name':R.TAG,'draft':True,'prerelease':True,'make_latest':'false','generate_release_notes':False}
    with patch.object(writer,'_mutate') as transport:
      with self.assertRaises(PermissionError):writer.create_draft(payload)
      transport.assert_not_called()
    writer=C.NarrowColdWriter('fictional-token',self.target);writer.started=True;writer.rid=9
    with patch.object(writer,'_mutate') as transport:
      with self.assertRaises(PermissionError):writer.upload_asset(9,'ORIGINALS.tar.gz',b'raw')
      transport.assert_not_called()
if __name__=='__main__':unittest.main()
