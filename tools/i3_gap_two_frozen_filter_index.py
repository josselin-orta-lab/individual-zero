"""Reconcile already published separate gap-two filter dispositions, no scores."""
from pathlib import Path
import hashlib,json,sys
PIN='b7d7be247e558c79669c164510fed237ba1175d19dc5b59ed290a18f61f10109'
STUDIES={
'personal-perceptual-gap-two-signal-switch':('8e1b5229e4f7689eadaf6329ddc8c9a52f5f3b4224fac176fd03ad98abbdd232',0,8,'beat_both_cells','coverage_cells','required_cells','beats_both'),
'personal-perceptual-gap-two-stationary-signal':('c1e3fa1037475a4e303eefbf1dce8f5fb08137e2d7a1eab1dede17a9322d92bc',5,8,'beat_both_cells','coverage_cells','required_cells','beats_both'),
'personal-perceptual-gap-two-stationary-stronger-signal':('e059f8db2018588b6bb5f4f9aab3a7088461b3a644e2bfbd13eec131d573f578',6,8,'beat_both_cells','coverage_cells','required_cells','beats_both'),
'personal-perceptual-gap-two-retained-paid':('3bee5095628cdbe752d49844641f197f2ccad74775ed3d744022c16c802bd5d0',4,20,'passed_comparisons','covered_comparisons','required_comparisons','passes_fixed_comparison')}
def need(x,msg):
    if not x:raise ValueError(msg)
def read(path):
    raw=Path(path).read_bytes();need(hashlib.sha256(raw).hexdigest()==PIN,'frozen 34-study ledger identity')
    r=json.loads(raw);need(r['scientific_verdict']=='NOT_ISSUED','scope')
    rows=[row for key,vals in r.items() if isinstance(vals,list) and key!='stopped_reservations' for row in vals]
    need(len(rows)==34 and len({x['study'] for x in rows})==34,'completed roster')
    filtered={x['study']:x for x in rows if 'filter' in x}
    need(set(filtered)==set(STUDIES),'exact four filter roster')
    out=[]
    for name,(pin,n,total,passkey,covkey,reqkey,passcell) in STUDIES.items():
        row=filtered[name];f=row['filter'];need(row['filter_sha256']==pin and f['scientific_verdict']=='NOT_ISSUED','exact filter pin')
        need((f[passkey],f[covkey],f[reqkey])==(n,total,total) and f['status'] in {'DETACHED_GAIN_NOT_CONSISTENT_NO_ACTIVATION','DETACHED_FILTER_NO_POSITIVE_ELIGIBILITY_NO_ACTIVATION'},'fixed negative disposition')
        cells=f['cells'];need(len(cells)==total and len({(c['block'],c['profile'],c['label']) for c in cells})==total and all(c['coverage'] is True and type(c[passcell]) is bool for c in cells) and sum(c[passcell] for c in cells)==n,'exact cell roster')
        blocks=[]
        for block in ('primary','technical-repeat'):
            q=[x for x in cells if x['block']==block]
            need(len(q)==total//2,'block coverage')
            blocks.append({'block':block,'required':len(q),'passed':sum(x[passcell] for x in q),'all_covered':True,'cells':[{'profile':x['profile'],'label':x['label'],'passed':x[passcell],'rows':x['rows'],'pairs':x['pairs']} for x in q]})
        out.append({'study':name,'original_commit':row['original_commit'],'filter_sha256':pin,'filter_schema':f['schema'],'status':f['status'],'passed':n,'required':total,'covered':total,'blocks':blocks})
    return {'scope':'INDEX_OF_SEPARATE_FROZEN_ENGINEERING_FILTERS_NO_POOLED_COMPARISON_OR_NEW_PREDICTIONS','ledger_sha256':PIN,'scientific_verdict':'NOT_ISSUED','activation':'NOT_AUTHORIZED','studies':out}
if __name__=='__main__':
    r=read(sys.argv[1])
    with Path(sys.argv[2]).open('x') as out:json.dump(r,out,sort_keys=True,separators=(',',':'));out.write('\n')
