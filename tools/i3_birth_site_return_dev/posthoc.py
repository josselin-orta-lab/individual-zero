"""Read exact previous archives for availability of direct-capture witness only."""
import hashlib,json,gzip,sys
from pathlib import Path
CASES=(('phase','3bbf264a4e28a3f57f14203bce3e98ef73c7c290','2a05c3fe23b430efeb1d65200f5dc604960edc171c82b24761b5efcb6363a312','6f32f297f8668fb5001f8f487fafeed57988c25e33d5b59849f6155af140cbe2',8),('funding','16b786fed9470e62decf7b6c2f9370e5baf7ad01','f88a493c0871f81e049e59f57463b33410255f9de648c16e79b6bb0a80ea0352','5e7a09a8350ca25a18e2f9977bba9869197fd6791dabf4cbd23b3d7b38fb94a8',16),('decision','75adebf0d252c7de2dfeba23e5dea535ada3ad0d','6fea0c1bf1686abb641073fca5e29e0a35784a42954b1f1a1d2362cb93387586','83d074a3abedb86b455802510b2d446703159fbf6eb68098f49fa919778dab94',16),('prefix','1f958f755cf2f554f65025fa4327735b8de7caca','208ea8bb7cdd7458ad7af98ab374add0fb3d9e3f656c78e630e8279d7d1b1668','76c03ca38559cde6f7ff4f34c2cf602e53b761f50414ecae84953d54454abe76',32),('transition','68203e1ebe1dc2622320ce9509fcc463bc9ffe1c','0aee8b8bd937ba3c57efd66d8c204dfb3ca64968f38c742f4aaeedc3f00b4981','bf24a481bcd59c86804c64fcb2ebeee5c5b32f75a0f9db9667737a0e2aeb9d20',24))
def h(b):return hashlib.sha256(b).hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def read(paths):
 need(len(paths)==5,'five restored stores required');reports=[]
 for (name,commit,cs,is_,n),root in zip(CASES,map(Path,paths)):
  raw=(root/'COLD_REPORT.json').read_bytes();ib=(root/'CUSTODY_INVENTORY.json').read_bytes();need(h(raw)==cs and h(ib)==is_,'prior evidence differs');inventory=json.loads(ib);cold=json.loads(raw);need(cold['sealed']==n,'prior roster differs')
  for item in inventory['files']:
   p=root/item['path'];need(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(root.resolve()),'unsafe source');b=p.read_bytes();need(h(b)==item['sha256'] and len(b)==item['bytes'],'prior original differs')
  plan=json.loads((root/'PLAN.json').read_bytes());departed=returned=observer=steps=0
  for i,u in enumerate(plan['units']):
   obj=json.loads(gzip.decompress((root/f'unit-{i:02d}'/'ORIGINAL.json.gz').read_bytes()));need(obj['life_seed']==u['seed'],'prior unit identity');observer+=int('observer_resource_acquisition' in obj);spawn=u['world']['spawn'];away=False;back=False
   for r in obj['trace']:
    steps+=1
    if r['pos']!=spawn:away=True
    elif away:back=True
   departed+=int(away);returned+=int(back)
  need(steps==cold['motor_ticks'],'prior steps differ');reports.append({'study':name,'original_commit':commit,'cold_sha256':cs,'inventory_sha256':is_,'sealed':n,'steps':steps,'world_position_departure_lives':departed,'world_position_return_lives':returned,'direct_capture_sidecar_lives':observer})
 need(sum(r['sealed'] for r in reports)==96 and sum(r['steps'] for r in reports)==896 and not any(r['direct_capture_sidecar_lives'] for r in reports),'prior observation scope differs')
 return {'schema':'i3-birth-site-return-posthoc/v1','scope':'POSTHOC_WORLD_POSITION_ONLY_NO_PERCEPTION_RECONSTRUCTION_NO_REPLAY','reports':reports,'finding':'All 96 prior native lives lacked direct-capture resource sidecar. World-position return is not a paid first-person observation, identified site memory, or water change. New prospective cohort must retain exact direct-capture witness under original policy.'}
if __name__=='__main__':print(json.dumps(read(sys.argv[1:]),sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False))
