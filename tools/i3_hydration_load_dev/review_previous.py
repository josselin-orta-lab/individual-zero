"""Reproduce the separate post hoc water-path review of exactly cohort 15."""
import gzip,hashlib,json,sys
from pathlib import Path
from .water_path import audit,need
PLAN_SHA='00bdce4e8100bddd564635463bba4eee4be439ea1b556bec9e08c14596c8d9c1'
INVENTORY_SHA='07ce659d28a936981d9b06f52b7aba92cef069c020f63748be700b743a5593f9'
COLD_SHA='0cf95b879235959a1e20476c5afef8ecba8db23528e68952adae8c94de629f65'
REPORT_SHA='b3e0fc90ad4c8fba0f85e70672cef015187ca05d15782b676931724c55b7094f'
def h(b):return hashlib.sha256(b).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()+b'\n'
def read(root,name):
    f=root/name;need(f.resolve()==f and f.is_file() and not f.is_symlink() and f.is_relative_to(root),'unsafe original path')
    b=f.read_bytes();need(len(b)<=16*1024*1024,'original exceeds bound');return b
def review(root):
    root=Path(root);need(root.is_absolute() and root.resolve()==root and root.is_dir(),'unsafe root')
    plan=read(root,'PLAN.json');inv=read(root,'CUSTODY_INVENTORY.json');cold=read(root,'COLD_REPORT.json')
    need(h(plan)==PLAN_SHA and h(inv)==INVENTORY_SHA and h(cold)==COLD_SHA,'original custody identity differs')
    p=json.loads(plan);i=json.loads(inv);c=json.loads(cold)
    need(canon(p)==plan and canon(i)==inv and canon(c)==cold and p['schema']=='i3-native-personal-origin-truth-audit-dev-20261231/v1'
         and c['status']=='DEV_INSUFFICIENT_TRUTH_LABEL_COVERAGE' and c['assigned']==c['sealed']==64 and c['complete_pairs']==32,'prior scope differs')
    files={x['path']:x for x in i['files']};need(len(files)==len(i['files'])==359 and len(p['units'])==64,'inventory roster differs')
    rows=[]
    for n,u in enumerate(p['units']):
        rel=f'unit-{n:02}/ORIGINAL.json.gz';b=read(root,rel);f=files[rel]
        need(len(b)==f['bytes'] and h(b)==f['sha256'],'original stored bytes differ')
        raw=gzip.decompress(b);need(len(raw)<=16*1024*1024,'decoded size bound')
        receipt=json.loads(read(root,f'unit-{n:02}/RECEIPT.json'))
        need(h(raw)==receipt['raw_sha256'] and receipt['arm_index']==u['index'],'native raw receipt differs')
        v=audit(json.loads(raw),require_truth=u['arm']=='truth')
        rows.append({'unit':u['unit'],'raw_sha256':h(raw),'status':v['status'],'counts':v['counts']})
    r={'scope':'POSTHOC_ACTUAL_RECORD_BOUND_WATER_REPLAY_NOT_FULL_WORLD_OR_EXTERNAL_ATTESTATION','rows':rows,'scientific_verdict':'NOT_ISSUED'}
    need(len(rows)==64 and sum(x['counts']['settled_ticks'] for x in rows)==3072 and h(canon(r))==REPORT_SHA,'prior diagnostic differs')
    return r
if __name__=='__main__':
    root,out=sys.argv[1:];raw=canon(review(root))
    with Path(out).open('xb') as f:f.write(raw)
    print(h(raw),len(raw))
