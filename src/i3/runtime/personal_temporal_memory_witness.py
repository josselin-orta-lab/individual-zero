"""Independent DEV witness reducer for hypothetical temporal-memory integration.

This validates primitive snapshots, explicit work deltas, exact historical
pairs and one pulse per *supplied* settled physical occurrence. The current
native runtime does not emit this witness. It is not proof of actual body
settlement or a launch/admission route. Future binding must authenticate the
native capture/settlement separately, not trust a submitted fixture.
"""
from itertools import combinations
from math import isfinite
from hashlib import sha256
import json

CAPACITY=8;PAIRS=28;MIN_SUPPORT=2
FIELDS=('cycles','simulated_steps','memory_items','replays')
ZERO=(0,0,0,0);STAMP=(1,0,5,0);APPRAISAL=(1,0,0,0);SCAN=(29,0,19,0)

def need(ok,msg):
    if not ok:raise ValueError(msg)

def work(x):
    need(type(x) is dict and set(x)==set(FIELDS) and all(type(x[k]) is int and x[k]>=0 for k in FIELDS),'invalid cognitive work')
    return tuple(x[k] for k in FIELDS)

def delta(before,after):
    a,b=work(before),work(after);d=tuple(y-x for x,y in zip(a,b));need(all(v>=0 for v in d),'negative work delta');return d

def digest(x):return sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def hx(x):return type(x) is str and len(x)==64 and all(c in '0123456789abcdef' for c in x)

def state(x):
    need(type(x) is dict and set(x)=={'pulse','slots','cursor','latest'} and type(x['pulse']) is int and x['pulse']>=0 and type(x['cursor']) is int and 0<=x['cursor']<CAPACITY and type(x['slots']) is list and len(x['slots'])==CAPACITY,'temporal state shape')
    stamps=[v for v in x['slots'] if v is not None]
    need(all(type(v) is list and len(v)==2 and type(v[0]) is int and 0<=v[0]<=x['pulse'] and type(v[1]) is bool for v in stamps),'stamp primitive')
    need(len({v[0] for v in stamps})==len(stamps),'duplicate stamps')
    if stamps:need(type(x['latest']) is int and x['latest']==max(v[0] for v in stamps),'latest stamp differs')
    else:need(x['latest'] is None and x['cursor']==0,'empty history context')
    return x

def initial():return {'pulse':0,'slots':[None]*CAPACITY,'cursor':0,'latest':None}

def validate_step(before,after_decision,after_settlement,storage,query):
    a=state(before);b=state(after_decision);c=state(after_settlement);need(b['pulse']==a['pulse'],'pulse advanced before physical settlement')
    need(type(storage) is dict and set(storage)=={'status','visible_bit','work_before','work_after'},'storage receipt shape');status=storage['status'];change=delta(storage['work_before'],storage['work_after']);bit=storage['visible_bit']
    if status=='STAMP_STORED':
        need(type(bit) is bool and change==STAMP and (a['latest'] is None or a['pulse']>a['latest']),'paid new stamp required')
        slots=list(a['slots']);slots[a['cursor']]=[a['pulse'],bit];expected={'pulse':a['pulse'],'slots':slots,'cursor':(a['cursor']+1)%CAPACITY,'latest':a['pulse']}
    else:
        need(status in ('NO_VISIBLE_OBSERVATION','NO_PROCESSING_BUDGET','STAMP_UNFUNDED') and change==ZERO and ((status=='STAMP_UNFUNDED' and type(bit) is bool) or (status!='STAMP_UNFUNDED' and bit is None)),'unauthorized storage receipt');expected=a
    need(b==expected,'state changed beyond exact paid visible stamp')
    need(c==b|{'pulse':b['pulse']+1},'settlement must advance pulse once only')
    need(type(query) is dict and set(query)=={'status','work_before','work_after','baseline_p','used_p','raw_receipt'},'query receipt shape');qstatus=query['status'];bill=delta(query['work_before'],query['work_after']);p=query['baseline_p'];r=query['raw_receipt']
    if qstatus=='NOT_OFFERED':need(p is None and query['used_p'] is None,'unoffered option cannot claim a baseline')
    else:
        need(status=='NO_VISIBLE_OBSERVATION' and b['latest'] is not None and b['pulse']>b['latest'],'offered query lacks eligible unseen paid stamp')
        need(type(p) in (float,int) and isfinite(p) and 0<=p<=1 and type(query['used_p']) in (float,int) and query['used_p']==p,'masked receipt changed used probability')
    need(all(x<=y for x,y in zip(work(storage['work_after']),work(query['work_before']))),'query predates storage payment')
    if qstatus=='MEASURED':
        need(status in ('NO_VISIBLE_OBSERVATION',) and bill==tuple(x+y for x,y in zip(APPRAISAL,SCAN)) and type(r) is dict and set(r)=={'elapsed_gap','planned_moves','arrival_gap','previous_bit','support','wet','probability','pairs_inspected'},'query not eligible or fully funded')
        move=r['planned_moves'];need(type(move) is int and 1<=move<=4096 and b['latest'] is not None and b['pulse']>b['latest'],'unseen paid prior and planned offset')
        elapsed=b['pulse']-b['latest'];history=sorted([tuple(v) for v in b['slots'] if v is not None]);prior=history[-1][1];matches=[(x,y) for x,y in combinations(history,2) if y[0]-x[0]==elapsed+move and x[1] is prior];support=len(matches);wet=sum(y[1] for x,y in matches)
        expected={'elapsed_gap':elapsed,'planned_moves':move,'arrival_gap':elapsed+move,'previous_bit':prior,'support':support,'wet':wet,'probability':wet/support if support>=MIN_SUPPORT else None,'pairs_inspected':PAIRS}
        need(digest(r)==digest(expected),'temporal query differs from retained paid stamps')
    else:
        want={'NOT_OFFERED':ZERO,'EVALUATION_UNFUNDED':ZERO,'MEASUREMENT_UNAFFORDABLE':APPRAISAL,'DECLINED_WHILE_AFFORDABLE':APPRAISAL};need(qstatus in want and bill==want[qstatus] and r is None,'unmeasured query cannot claim evidence')
        if status!='NO_VISIBLE_OBSERVATION':need(qstatus=='NOT_OFFERED','ineligible processing offered query')
    return {'status':'SYNTHETIC_TEMPORAL_STEP_CONTRACT_VERIFIED','stored':status=='STAMP_STORED','measured':qstatus=='MEASURED','supported':qstatus=='MEASURED' and r['support']>=MIN_SUPPORT}

def validate_chain(rows):
    need(type(rows) is list,'witness list');expected=initial();seen=set();out=[]
    for i,r in enumerate(rows,1):
        need(type(r) is dict and set(r)=={'settlement_id','before','after_decision','after_settlement','storage','query'} and hx(r['settlement_id']) and r['settlement_id'] not in seen,'duplicate or malformed settlement identity')
        need(state(r['before'])==expected,'temporal continuity differs')
        out.append(validate_step(r['before'],r['after_decision'],r['after_settlement'],r['storage'],r['query']));expected=r['after_settlement'];need(expected['pulse']==i,'physical occurrence count differs');seen.add(r['settlement_id'])
    return {'status':'SYNTHETIC_TEMPORAL_CHAIN_CONTRACT_VERIFIED','steps':len(rows),'stored':sum(r['stored'] for r in out),'measured':sum(r['measured'] for r in out),'supported':sum(r['supported'] for r in out),'scope':'FIXTURE_ONLY_NO_NATIVE_SETTLEMENT_AUTHENTICATION'}
