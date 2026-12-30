"""Candidate narrow, create-only publication of four *cold* Return V2 assets.

No workflow currently calls this module. It cannot consume a reference, publish
raw/preregistration assets, or start a life. Publication requires exact frozen
raw evidence, an independent cold readback, and immutable-release GET proof.
"""
from hashlib import sha256
from dataclasses import dataclass
from pathlib import Path
from threading import Lock
from weakref import WeakSet
import os
from urllib.parse import urlencode
from tools import i3_return_v2_launch as L
from tools import i3_return_v2_operational_manifest as F
from tools import i3_return_v2_custody_release as R
from tools import i3_return_v2_custody_packet as P
from tools.i3_return_v2_custody_http import NarrowRawWriter,API,UPLOAD,MAX_ASSET
from tools.i3_return_v2_custody_anchor import REPO_ID
from tools import i3_return_v2_cold_release as C
TAG='i3-dev-return-v2-cold-once'
ASSETS={'COLD_REPORT.json','COLD_LOG.txt','RESTORATION_REPORT.json','INPUT_SHA256.json'}
def h(b):return sha256(b).hexdigest()
def need(ok,msg):
    if not ok:raise PermissionError(msg)
def pos(x):return type(x) is int and x>0

def cold_payload(assets,m):
    need(type(assets) is dict and set(assets)==ASSETS==set(m['custody']['cold_assets']) and all(type(b) is bytes and 0<len(b)<=MAX_ASSET for b in assets.values()),'cold asset roster differs')
    report=P._strict(assets['COLD_REPORT.json']);restoration=P._strict(assets['RESTORATION_REPORT.json']);inputs=P._strict(assets['INPUT_SHA256.json'])
    need(assets['COLD_REPORT.json']==P.canonical(report) and assets['RESTORATION_REPORT.json']==P.canonical(restoration) and assets['INPUT_SHA256.json']==P.canonical(inputs),'cold assets not canonical')
    need(report.get('status') in ('RETURN_V2_COLD_INTERNAL_DEVELOPMENT_ONLY','RETURN_V2_COLD_BATCH_UNVERIFIED') and report.get('assigned')==16 and report.get('manifest_sha256')==F.MANIFEST_SHA256 and report.get('scientific_verdict')=='NOT_ISSUED' and report.get('external_independence')=='NOT_ESTABLISHED' and report.get('publication_authority')=='NONE','cold scope differs')
    raw=report['raw_release'];need(raw==restoration.get('raw_release') and raw.get('scope')=='INTERNAL_IMMUTABLE_RAW_READBACK_ONLY' and raw.get('remote_consumed_marker_verified') is True and pos(raw.get('release_id')) and type(raw.get('target')) is str and R.SHA1.fullmatch(raw['target']),'raw release binding differs')
    rows=raw['assets'];need(type(rows) is list and len(rows)==len(R.ASSETS) and {r['name'] for r in rows}==R.ASSETS and len({r['id'] for r in rows})==len(rows),'raw asset scope differs')
    need(all(pos(r['id']) and pos(r['bytes']) and r['bytes']<=MAX_ASSET and type(r['sha256']) is str and R.SHA256.fullmatch(r['sha256']) for r in rows),'raw asset identity differs')
    tar=next(r for r in rows if r['name']=='ORIGINALS.tar.gz');rr=restoration['restoration'];need(restoration.get('status')=='INDEPENDENT_PROCESS_LOCAL_BYTES_READBACK_ONLY' and rr.get('status')=='STOPPED_RAW_RESTORATION_BYTES_ONLY' and rr.get('originals_sha256')==tar['sha256'] and rr.get('originals_bytes')==tar['bytes'],'cold restoration differs')
    need(inputs=={'manifest_sha256':F.MANIFEST_SHA256,'allocation_sha256':m['allocation']['sha256'],'expected_input_bundle_sha256':m['custody']['input_bundle_sha256'],'expected_input_bundle_bytes':m['custody']['input_bundle_bytes'],'bundle_status':'EXACT_BYTES_ONLY_RECHECK_REQUIRED'},'frozen input verification receipt differs')
    anchors=report['remote_anchors'];need(type(anchors) is list and len(anchors)==16 and {a['unit'] for a in anchors}==set(P.LABELS) and all(a['status'] in ('REMOTE_ANCHOR_VERIFIED','ANCHOR_NOT_VERIFIED') for a in anchors),'cold anchor roster differs')
    verified=[a for a in anchors if a['status']=='REMOTE_ANCHOR_VERIFIED'];need(restoration['remote_anchor_count']==len(verified) and len({a['artifact_id'] for a in verified})==len(verified) and all(pos(a['artifact_id']) and R.SHA256.fullmatch(a['receipt_sha256']) for a in verified),'cold anchor identity differs')
    if report['status']=='RETURN_V2_COLD_BATCH_UNVERIFIED':need(report['result'] is None,'unverified cold batch cannot contain a gate')
    else:
        result=report['result'];gate=result['gate'];need(result['provenance']=='LOCAL_ENGINEERING_NOT_INDEPENDENTLY_ATTESTED' and len(result['originals'])==16 and {x['unit'] for x in result['originals']}==set(P.LABELS) and gate['allocation_sha256']==m['allocation']['sha256'] and gate['batch_sha256']==m['local_reservation']['commitment_sha256'] and gate['disposition'] in ('INCOMPLETE_DEV_COVERAGE','DEV_COVERAGE_MET','DEV_COVERAGE_NOT_MET'),'cold gate scope differs')
        if gate['disposition']=='DEV_COVERAGE_MET':need(len(verified)==16 and bool(gate['covered_roots']),'positive coverage without full detached anchors')
    expected_log=('RETURN_V2_COLD_READBACK_ONLY\n'+f"Raw release ID: {raw['release_id']}\nVerified detached anchors: {len(verified)} / 16\nStatus: {report['status']}\nScientific verdict: NOT_ISSUED\n").encode();need(assets['COLD_LOG.txt']==expected_log,'cold log differs')
    return raw

class NarrowColdWriter(NarrowRawWriter):
    """Fixed cold-tag-only HTTP adapter, distinct from raw writer."""
    def create_draft(self,p):
        need(not self.started and not self.stopped,'cold draft already attempted');self.started=True
        expected={'tag_name':TAG,'target_commitish':self.target,'name':TAG,'draft':True,'prerelease':True,'make_latest':'false','generate_release_notes':False}
        try:
            need(p==expected,'cold draft payload differs');r=self._mutate('POST',API+'/releases',R.canonical(p),'application/json',201);rid=r.get('id');need(pos(rid) and r.get('tag_name')==TAG and r.get('target_commitish')==self.target and r.get('draft') is True and r.get('upload_url')==f'{UPLOAD}/releases/{rid}/assets{{?name,label}}','cold draft ACK differs');self.rid=rid;return r
        except BaseException:self.stopped=True;raise
    def upload_asset(self,rid,name,body):
        need(not self.stopped and not self.published,'cold writer stopped')
        try:
            need(pos(rid) and rid==self.rid and name in ASSETS and name not in self.assets and type(body) is bytes and 0<len(body)<=MAX_ASSET,'cold asset scope differs');url=f'{UPLOAD}/releases/{rid}/assets?'+urlencode({'name':name});r=self._mutate('POST',url,body,'application/octet-stream',201);need(pos(r.get('id')) and r['id'] not in self.assets.values() and r.get('name')==name and r.get('state')=='uploaded' and r.get('size')==len(body) and r.get('digest')=='sha256:'+h(body),'cold asset ACK differs');self.assets[name]=r['id'];return r
        except BaseException:self.stopped=True;raise
    def publish_draft_once(self,rid):
        need(not self.stopped and not self.published,'cold publish already attempted or stopped')
        try:
            need(pos(rid) and rid==self.rid and set(self.assets)==ASSETS,'complete cold asset set required');self.published=True;r=self._mutate('PATCH',f'{API}/releases/{rid}',R.canonical({'draft':False,'make_latest':'false'}),'application/json',200);need(r.get('id')==rid and r.get('tag_name')==TAG and r.get('target_commitish')==self.target and r.get('draft') is False and r.get('immutable') is True,'cold publish ACK differs');return r
        except BaseException:self.stopped=True;raise

def tag_commit(api,tag):
    ref=api.get('/git/ref/tags/'+tag)['object']
    if ref.get('type')=='tag':ref=api.get('/git/tags/'+ref['sha'])['object']
    need(ref.get('type')=='commit' and type(ref.get('sha')) is str and R.SHA1.fullmatch(ref['sha']),'tag commit differs');return ref['sha']
def eligible(api,rid,target,draft):
    x=api.get(f'/releases/{rid}');need(x.get('id')==rid and x.get('tag_name')==TAG and x.get('target_commitish')==target and x.get('draft') is draft and (draft or x.get('immutable') is True),'cold release readback differs');return x

def verify_raw(api,raw):
    repo=api.get('');need(repo.get('full_name')==L.REPO and repo.get('id')==REPO_ID,'repository identity differs');rid=raw['release_id'];target=raw['target'];R.eligible_release(api.get(f'/releases/{rid}'),rid,target,False);need(tag_commit(api,R.TAG)==target,'raw tag target changed')
    rows=raw['assets'];by={r['name']:r for r in rows};listed=api.list_all(f'/releases/{rid}/assets');need(len(listed)==len(by) and {r['name'] for r in listed}==set(by),'raw asset roster changed')
    for r in listed:
        q=by[r['name']];need(r['id']==q['id'] and r['size']==q['bytes'] and r.get('digest')=='sha256:'+q['sha256'] and r.get('state')=='uploaded','raw asset metadata changed');need(api.verify_asset(q['id'],q['bytes'],q['sha256'])=={'id':q['id'],'bytes':q['bytes'],'sha256':q['sha256']},'raw bytes not reverified')
    q=by['REMOTE_RECEIPT.json'];receipt=api.get(f"/releases/assets/{q['id']}",binary=True);need(type(receipt) is bytes and len(receipt)==q['bytes'] and h(receipt)==q['sha256'],'raw remote receipt differs');claim=P._strict(receipt);need(claim['commit']==target and receipt==P.canonical(claim) and h(P.canonical(claim['claim']))==claim['marker_sha256'],'raw consumption proof differs');R.verify_consumption(api,claim,P.canonical(claim['claim']))

def check_cold_assets(api,rid,assets,ids):R.check_assets(api,rid,assets,ids)

@dataclass(eq=False)
class _ColdPermit:
    pid:int
    root:Path
    digests:dict

_issued=WeakSet()
_lock=Lock()

def prepare_readback_once(reader,download,out):
    """Mint a narrow in-process lease only from separate actual cold readback."""
    out=Path(out);result=C.prepare_cold(reader,download,out);root=out/'cold-assets'
    need(result.get('publication_authority')=='NONE' and set(result.get('cold_assets',{}))==ASSETS and root.is_dir() and not root.is_symlink(),'cold preparation not verified')
    assets={name:(root/name).read_bytes() for name in sorted(ASSETS)}
    digests={n:{'sha256':h(b),'bytes':len(b)} for n,b in assets.items()}
    need(result['cold_assets']==digests and all((root/n).is_file() and not (root/n).is_symlink() for n in ASSETS),'prepared cold assets differ')
    permit=_ColdPermit(os.getpid(),root.resolve(),digests)
    with _lock:_issued.add(permit)
    return assets,permit

def consume_cold_permit(assets,permit):
    with _lock:
        need(type(permit) is _ColdPermit and permit.pid==os.getpid() and permit in _issued,'fresh same-process cold readback lease required; never restore/retry')
        _issued.remove(permit)
    need(type(assets) is dict and set(assets)==ASSETS and {n:{'sha256':h(b),'bytes':len(b)} for n,b in assets.items()}==permit.digests and all((permit.root/n).is_file() and not (permit.root/n).is_symlink() and (permit.root/n).read_bytes()==b for n,b in assets.items()),'cold lease byte identity differs')

class ColdPublisher:
    def __init__(self,api,writer_factory,journal,m):
        self.api,self.writer_factory,self.journal,self.m=api,writer_factory,journal,m;self.invoked=False
    def run(self,assets,permit):
        need(not self.invoked,'cold publication already attempted');self.invoked=True;consume_cold_permit(assets,permit);api=self.api
        raw=cold_payload(assets,self.m);target=raw['target'];verify_raw(api,raw);R.policy(api)
        need(all(x.get('tag_name')!=TAG for x in api.list_all('/releases')),'cold release or draft already exists')
        try:api.get('/git/ref/tags/'+TAG)
        except L.RemoteError as exc:need(exc.status==404,'cold tag absence unverified')
        else:raise PermissionError('cold tag already exists')
        writer=self.writer_factory(target);self.journal({'operation':'CREATE_COLD_DRAFT','tag':TAG,'target':target});d=writer.create_draft({'tag_name':TAG,'target_commitish':target,'name':TAG,'draft':True,'prerelease':True,'make_latest':'false','generate_release_notes':False});rid=d['id'];need(pos(rid),'invalid cold release ID');eligible(api,rid,target,True)
        ids={}
        for name in sorted(assets):
            b=assets[name];self.journal({'operation':'UPLOAD_COLD_ASSET','release_id':rid,'name':name,'sha256':h(b)});v=writer.upload_asset(rid,name,b);need(v.get('name')==name and pos(v.get('id')) and v['id'] not in ids.values() and v.get('state')=='uploaded' and v.get('size')==len(b) and v.get('digest')=='sha256:'+h(b),'cold upload receipt differs');ids[name]=v['id']
        check_cold_assets(api,rid,assets,ids);eligible(api,rid,target,True);R.policy(api);need(tag_commit(api,R.TAG)==target,'raw release target changed')
        self.journal({'operation':'PUBLISH_COLD_DRAFT_ONCE','release_id':rid,'target':target});writer.publish_draft_once(rid);eligible(api,rid,target,False);need(tag_commit(api,TAG)==target,'published cold tag target differs');check_cold_assets(api,rid,assets,ids)
        result={'status':'IMMUTABLE_COLD_READBACK_ONLY','release_id':rid,'target':target,'assets':ids,'scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED'};self.journal(result);return result
