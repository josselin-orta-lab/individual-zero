"""Reproduce the exact #16 post-exposure clock/perception audit."""
import collections,gzip,hashlib,sys
from pathlib import Path
from tools.i3_hydration_v2_estimator_review import COLD,PLAN,INVENTORY,canonical,read,need
from tools.i3_stock_predictability_dev.clock_audit import audit_clock
import json
def review(root):
    root=Path(root);cold=read(root/'COLD_REPORT.json',COLD);plan=read(root/'PLAN.json',PLAN);inv=read(root/'CUSTODY_INVENTORY.json',INVENTORY)
    pins={r['path']:r for r in inv['files']};need(len(pins)==len(inv['files']) and len(cold['receipts'])==len(plan['units'])==64,'roster')
    units=[];tot=collections.defaultdict(collections.Counter)
    for i,(c,u) in enumerate(zip(cold['receipts'],plan['units'])):
        need(c['unit']==u['unit'],'unit')
        rel=f'unit-{i:02}/ORIGINAL.json.gz';entry=pins[rel];p=root/rel
        blob=p.read_bytes();need(len(blob)==entry['bytes']==c['gzip_bytes']<=plan['max_gzip_bytes_per_unit'] and hashlib.sha256(blob).hexdigest()==entry['sha256']==c['gzip_sha256'],'gzip pin')
        with gzip.open(p,'rb') as f:raw=f.read(plan['max_original_bytes_per_unit']+1)
        need(len(raw)==c['raw_bytes']<=plan['max_original_bytes_per_unit'] and hashlib.sha256(raw).hexdigest()==c['raw_sha256'] and p.read_bytes()==blob,'raw pin')
        x=audit_clock(json.loads(raw))
        need(x['counts']['measurements']==c['water_path']['counts']['MEASURED'] and x['counts']['supported_measurements']==c['water_path']['counts']['supported_measurements'],'measurement counts')
        tot[u['arm']].update(x['counts']);units.append({'unit':u['unit'],'raw_sha256':c['raw_sha256'],'audit':x})
    return {'schema':'i3-hydration-v2-personal-clock-posthoc/v1','cold_sha256':COLD,'scope':'POSTHOC_ACTUAL_PERSONAL_VS_WORLD_CLOCK_AND_RETAINED_PERCEPTION_NOT_NOISE_RNG_REPLAY_OR_POLICY_GAIN','scientific_verdict':'NOT_ISSUED','arms':{a:dict(v) for a,v in tot.items()},'units':units}
if __name__=='__main__':
    out=review(sys.argv[1])
    with Path(sys.argv[2]).open('xb') as f:f.write(canonical(out))
