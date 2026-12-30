"""Detached retrospective selector feasibility on exact restored tenth cohort; no new life."""
import collections,gzip,json,os,sys
from pathlib import Path
from tools.i3_history_mixed_support_dev.coverage import coverage
from tools.i3_history_mixed_support_dev.phase_contract import canon,h,need
from tools.i3_history_return_support_dev.verify import verify
COLD='c61032d274323de54257c36e4e1000776e5731fd5550f2bee1026300967293b1'
INVENTORY='ccfe17deda23da3e2f03f54b272555eb0e0ca3342c87f020d7d838e0e8d6a088'
def audit(root):
    p=Path(root);need(p.is_absolute() and p.resolve()==p and p.is_dir(),'invalid root');invraw=(p/'CUSTODY_INVENTORY.json').read_bytes();need(h(invraw)==INVENTORY,'prior inventory differs');inv=json.loads(invraw);need(len(inv['files'])==71 and {q.relative_to(p).as_posix() for q in p.rglob('*') if q.is_file()}=={v['path'] for v in inv['files']}|{'CUSTODY_INVENTORY.json'},'file roster differs')
    for z in inv['files']:
        q=p/z['path'];need(q.is_file() and q.resolve()==q,'unsafe file');b=q.read_bytes();need(len(b)==z['bytes'] and h(b)==z['sha256'],'prior original differs')
    cr=canon(verify(p))+b'\n';need(h(cr)==COLD and cr==(p/'COLD_REPORT.json').read_bytes(),'prior cold report differs');plan=json.loads((p/'PLAN.json').read_bytes());c=collections.Counter();details=[]
    for i,u in enumerate(plan['units']):
        q=p/f'unit-{i:02}';x=json.loads((q/'PROFILE.json').read_bytes())
        if x['rows'] is None:continue
        o=json.loads(gzip.decompress((q/'ORIGINAL.json.gz').read_bytes()));s=coverage(u,x['rows'],o);del s['descriptive_errors'];c[s['status']]+=1;details.append({'pair':u['pair'],'unit':u['unit'],**s})
    need(len(details)==8,'profile roster differs');need('i3.runtime.life' not in sys.modules and 'i3.modules.world' not in sys.modules,'native engine imported')
    return {'schema':'i3-mixed-history-return-posthoc-tenth/v1','status':'POSTHOC_SELECTOR_FEASIBILITY_ONLY','cold_sha256':COLD,'inventory_sha256':INVENTORY,'profiled_lives':8,'dispositions':dict(sorted(c.items())),'rows':details,'scientific_verdict':'NOT_ISSUED','scope':'Retrospective alternative first paid nonvisible known-origin opportunity with 0<historical belief<1, first subsequent motor return and immediate paid capture. No change to prior registered gate, no new life, fitting, error measurement or scientific inference.'}
if __name__=='__main__':
    a,out=map(Path,sys.argv[1:]);need(out.is_absolute() and out.parent.resolve()==out.parent and not out.exists(),'fresh output required');raw=canon(audit(a))+b'\n'
    with out.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    print(h(raw),len(raw))
