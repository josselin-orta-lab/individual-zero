"""Read-only retrospective support report on exact two previously paired cohorts."""
import collections,gzip,json,os,sys
from pathlib import Path
from tools.i3_history_return_support_dev.coverage import coverage
from tools.i3_history_return_support_dev.phase_contract import canon,h,need
from tools.i3_history_profile_pair_dev.verify import verify as v8
from tools.i3_history_periodic_pair_dev.verify import verify as v9

def audit(root8,root9):
    roots=[('history-profile-pair',root8,'8b6a8a87e9948cec6286166d5fe5b263f9775271e44f845c96f9a31d5710b632','5e50f68d58e183c9b6b4a118e870c033ecdb926fe0fe6f12a934ce3aa5a0f294',v8),('history-periodic-pair',root9,'b4b2194a41faa9fdd99c2c0704fcfd5689c6b4b020124fbc3f377199a372b513','63d0643e1b4563cac868c7bea66e994d7dedf8aba39562d2061a83bd064a92b1',v9)];reports=[]
    for study,root,csha,isha,f in roots:
        p=Path(root);need(p.is_absolute() and p.resolve()==p and p.is_dir(),'invalid root');invraw=(p/'CUSTODY_INVENTORY.json').read_bytes();need(h(invraw)==isha,'prior inventory differs');inv=json.loads(invraw);need(len(inv['files'])==71 and {q.relative_to(p).as_posix() for q in p.rglob('*') if q.is_file()}=={v['path'] for v in inv['files']}|{'CUSTODY_INVENTORY.json'},'file roster differs')
        for z in inv['files']:
            q=p/z['path'];need(q.is_file() and q.resolve()==q,'unsafe file');b=q.read_bytes();need(len(b)==z['bytes'] and h(b)==z['sha256'],'prior original differs')
        cr=canon(f(p))+b'\n';need(h(cr)==csha and cr==(p/'COLD_REPORT.json').read_bytes(),'prior cold report differs');plan=json.loads((p/'PLAN.json').read_bytes());c=collections.Counter();details=[]
        for i,u in enumerate(plan['units']):
            q=p/f'unit-{i:02}';x=json.loads((q/'PROFILE.json').read_bytes())
            if x['rows'] is None:continue
            o=json.loads(gzip.decompress((q/'ORIGINAL.json.gz').read_bytes()));s=coverage(u,x['rows'],o);c[s['status']]+=1;details.append({'pair':u['pair'],'unit':u['unit'],**s})
        need(len(details)==8,'profile roster differs');reports.append({'study':study,'cold_sha256':csha,'inventory_sha256':isha,'profiled_lives':8,'dispositions':dict(sorted(c.items())),'rows':details})
    need('i3.runtime.life' not in sys.modules and 'i3.modules.world' not in sys.modules,'native engine imported')
    return {'schema':'i3-return-support-posthoc-two-paired-studies/v1','status':'POSTHOC_FIRST_RETURN_SUPPORT_ONLY','studies':reports,'scientific_verdict':'NOT_ISSUED','scope':'Fixed first paid nonvisible known origin, first subsequent motor return, immediately following capture if paid. No life, no fitted predictor, no accuracy measurement or scientific inference. No dry future direct labels in either archived set.'}
if __name__=='__main__':
    a,b,out=map(Path,sys.argv[1:]);need(out.is_absolute() and out.parent.resolve()==out.parent and not out.exists(),'fresh output required');raw=canon(audit(a,b))+b'\n'
    with out.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    print(h(raw),len(raw))
