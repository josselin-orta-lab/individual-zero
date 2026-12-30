"""Read exact third-cohort originals; no engine import, no new exposure."""
import gzip,hashlib,json,sys
from pathlib import Path
from collections import Counter
COLD='6fea0c1bf1686abb641073fca5e29e0a35784a42954b1f1a1d2362cb93387586'
INVENTORY='83d074a3abedb86b455802510b2d446703159fbf6eb68098f49fa919778dab94'
def h(b):return hashlib.sha256(b).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()+b'\n'
def need(ok,msg):
    if not ok:raise ValueError(msg)
def read(root):
    root=Path(root);raw=(root/'COLD_REPORT.json').read_bytes();inv=(root/'CUSTODY_INVENTORY.json').read_bytes()
    need(h(raw)==COLD and h(inv)==INVENTORY,'prior custody differs');i=json.loads(inv);c=json.loads(raw)
    need(c['status']=='DEV_INSUFFICIENT_COVERAGE' and c['sealed']==16 and c['motor_ticks']==128,'prior report differs')
    rows=i['files'];need(len(rows)==55 and len({r['path'] for r in rows})==55,'prior inventory roster')
    for r in rows:
        p=root/r['path'];need(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(root.resolve()),'unsafe prior file');b=p.read_bytes();need(len(b)==r['bytes'] and h(b)==r['sha256'],'prior byte mismatch')
    plan=json.loads((root/'PLAN.json').read_bytes());counts=Counter();rejects=[];no_scores=[]
    for n,unit in enumerate(plan['units']):
        o=json.loads(gzip.decompress((root/f'unit-{n:02d}'/'ORIGINAL.json.gz').read_bytes()));need(o['life_seed']==unit['seed'],'unit identity')
        for r in o['trace']:
            info=r['info'];ob=info['observer'];counts[info['funding']]+=1;d=r['funding_phases']['decision'];c=ob.get('competition_witness')
            if c and ob['rejected_controls']:
                rejects.append({'unit':unit['unit'],'tick':r['t'],'attempts':c['control_attempts'],'final_action':r['action'],'energy_after_decision':d['body_after_debit'][0]})
            if info['funding']=='NO_FUNDED_SCORE':no_scores.append({'unit':unit['unit'],'tick':r['t'],'work':d['work'],'body_after_debit':d['body_after_debit']})
    need(dict(counts)=={'NO_PROCESSING_BUDGET':88,'NO_FUNDED_SCORE':8,'FUNDED':32} and len(rejects)==4,'posthoc counts differ')
    need(all(r['tick']==1 and r['final_action']=='dormir' and r['energy_after_decision']<.35 and len(r['attempts'])==2 and not r['attempts'][0]['admitted'] and r['attempts'][1]=={'option':'dormir','admitted':True} for r in rejects),'partial fallback differs')
    return {'schema':'i3-funded-prefix-posthoc/v1','source_original_commit':'75adebf0d252c7de2dfeba23e5dea535ada3ad0d','source_cold_sha256':COLD,'source_inventory_sha256':INVENTORY,'funding_counts':dict(counts),'partial_rejection_then_sleep':rejects,'no_funded_score':no_scores,'scope':'POSTHOC_ONLY_NO_REPLAY_NO_SCIENTIFIC_VERDICT','finding':'Partial native control rejection is present in four first ticks; all four proceed to sleep. No all-controls-rejected observation. A shuffled truncated funded prefix need not contain sleep; a new prospective test must not preselect option-order seeds.'}
if __name__=='__main__':sys.stdout.buffer.write(canon(read(sys.argv[1])))
