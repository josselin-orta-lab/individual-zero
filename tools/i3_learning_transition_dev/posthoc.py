"""Read exact previous cold reports and all original bytes; no native import."""
import hashlib,json,gzip,sys
from pathlib import Path
CASES=(('funding','16b786fed9470e62decf7b6c2f9370e5baf7ad01','f88a493c0871f81e049e59f57463b33410255f9de648c16e79b6bb0a80ea0352','5e7a09a8350ca25a18e2f9977bba9869197fd6791dabf4cbd23b3d7b38fb94a8',16),('decision','75adebf0d252c7de2dfeba23e5dea535ada3ad0d','6fea0c1bf1686abb641073fca5e29e0a35784a42954b1f1a1d2362cb93387586','83d074a3abedb86b455802510b2d446703159fbf6eb68098f49fa919778dab94',16),('prefix','1f958f755cf2f554f65025fa4327735b8de7caca','208ea8bb7cdd7458ad7af98ab374add0fb3d9e3f656c78e630e8279d7d1b1668','76c03ca38559cde6f7ff4f34c2cf602e53b761f50414ecae84953d54454abe76',32))
def h(b):return hashlib.sha256(b).hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def read(paths):
 need(len(paths)==3,'three exact prior restored stores required');reports=[]
 for (name,commit,cs,is_,n),root in zip(CASES,map(Path,paths)):
  raw=(root/'COLD_REPORT.json').read_bytes();ib=(root/'CUSTODY_INVENTORY.json').read_bytes();need(h(raw)==cs and h(ib)==is_,'prior evidence differs');inventory=json.loads(ib);cold=json.loads(raw);need(cold['sealed']==n,'prior roster differs')
  for item in inventory['files']:
   p=root/item['path'];need(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(root.resolve()),'unsafe source');b=p.read_bytes();need(h(b)==item['sha256'] and len(b)==item['bytes'],'prior original differs')
  mixed=[];earlier_positive=0;later_mixed=0;steps=0;plan=json.loads((root/'PLAN.json').read_bytes())
  for i,u in enumerate(plan['units']):
   obj=json.loads(gzip.decompress((root/f'unit-{i:02d}'/'ORIGINAL.json.gz').read_bytes()));need(obj['life_seed']==u['seed'],'prior unit identity');prior=[]
   for r in obj['trace']:
    steps+=1;d=r['funding_phases']['decision'];l=r['funding_phases']['learning'];positive=any(l['work'].values())
    if r['info']['funding']=='FUNDED' and r['action'] is not None and not r['dead'] and any(d['work'].values()) and not positive:
     mixed.append({'unit':u['unit'],'tick':r['t'],'prior_paid_learning_ticks':prior[:],'action':r['action'],'learning_before_vigilance':l['body_before'][4]});later_mixed+=int(r['t']>1);earlier_positive+=int(bool(prior))
    if positive:prior.append(r['t'])
  need(steps==cold['motor_ticks'],'prior steps differ');reports.append({'study':name,'original_commit':commit,'cold_sha256':cs,'inventory_sha256':is_,'sealed':n,'steps':steps,'mixed':mixed,'mixed_after_tick1':later_mixed,'mixed_after_prior_paid_learning':earlier_positive})
 need(len(reports[0]['mixed'])==7 and not any(r['mixed_after_tick1'] or r['mixed_after_prior_paid_learning'] for r in reports) and not reports[1]['mixed'] and not reports[2]['mixed'],'prior findings differ')
 return {'schema':'i3-learning-transition-posthoc/v1','scope':'POSTHOC_ONLY_NO_REPLAY_NO_SCIENTIFIC_VERDICT','reports':reports,'excluded_phase_settlement':'first study lacked full decision competition witness; no mixed inference here','finding':'Seven mixed funded-action/no-learning rows all at tick one; no later mixed in three fully witnessed previous cohorts. Distinguish future transition after same-life paid learning from first-tick boundary.'}
if __name__=='__main__':print(json.dumps(read(sys.argv[1:]),sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False))
