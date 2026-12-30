"""Stdlib-only synthetic settlement-chain format verifier.

No engine imports, no verification of world physics, no remote claim proof,
no native life admission. The independent expected manifest/context, native
head and private head are required, not inferred from the submitted envelope.
"""
import json,re
from hashlib import sha256
from tools.i3_optional_acquisition_dev.verify_gate import need,num,add,bill,projection,WORK
from tools.i3_optional_acquisition_dev.verify_native_transition_consumer import verify as verify_receipts
SCOPE='SYNTHETIC_SETTLEMENT_CHAIN_FORMAT_NOT_NATIVE_EVIDENCE'
HEX=re.compile(r'[a-f0-9]{64}\Z')
COMMIT=re.compile(r'[a-f0-9]{40}\Z')
RECORD={'t','action','param','option','body','pos','dead'}
ZERO={k:0 for k in WORK}
CHANNELS=('energy','vigilance')
PRICE=('requested','paid','unpaid')

def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def digest(x):return sha256(canon(x)).hexdigest()
def same(a,b):return canon(a)==canon(b)
def ishex(x,pat=HEX):return type(x) is str and pat.fullmatch(x) is not None
def body(x):return type(x) is list and len(x)==5 and all(num(a) and 0<=a<=100 for a in x)
def work(w):return type(w) is dict and set(w)==set(WORK) and all(type(v) is int and v>=0 for v in w.values())

def phase(p,l):
    need(type(p) is dict and set(p)=={'work','accounting','body_before','body_after_debit'} and work(p['work']) and body(p['body_before']) and body(p['body_after_debit']),'native phase shape')
    b=projection(p['body_before'],l,p['work']);need(b is not None and same(b,p['body_after_debit']),'phase body projection differs')
    expected={c:{'requested':v,'paid':v,'unpaid':0.} for c,v in zip(CHANNELS,bill(l,p['work']))}
    # Exact canonical comparison guards against booleans and numeric-type drift.
    need(same(expected,p['accounting']),'phase actual accounting differs')

def initial_private():return {'epoch':0,'stamp':None,'slots':[[0,False,False] for _ in range(8)],'cursor':0}
def replay_private(state,receipt):
    # Derive the private state from the priced refresh/store receipt, after
    # the separate semantic verifier has validated its funding and content.
    s=json.loads(canon(state))
    if receipt['refresh']=='PAID':
        m=receipt['memory'];s['epoch']+=1
        if m['origin_visible']:
            s['stamp']=[s['epoch'],m['current_retained_bit']]
            if m['storage_status']=='STORED':
                s['slots'][s['cursor']]=m['stored_transition'];s['cursor']=(s['cursor']+1)%len(s['slots'])
    return s

def native_step(previous,record,work_total,accounting,phases):
    return digest({'previous':previous,'record':record,'work':work_total,'accounting':accounting,'funding_phases':phases})
def private_step(previous,context_sha,t,native_head,info,state,observed):
    return digest({'previous':previous,'context_sha256':context_sha,'t':t,'native_step_head':native_head,'info_sha256':digest(info),'private_state_sha256':digest(state),'observed_world_accounting_sha256':digest(observed)})

def verify(envelope,expected_context,expected_native_head,expected_private_head):
    need(type(envelope) is dict and set(envelope)=={'schema','scope','context','manifest','steps','native_terminal','native_accounting','native_head','private_head','steps_lived','scientific_verdict'} and envelope['schema']=='i3-dev-private-settlement-chain-fixture/v1' and envelope['scope']==SCOPE and envelope['scientific_verdict']=='NOT_ISSUED','fixture scope')
    c=envelope['context'];need(type(c) is dict and set(c)=={'allocation_sha256','marker_commit','arm_index','mode','manifest_id'} and same(c,expected_context) and ishex(c['allocation_sha256']) and ishex(c['marker_commit'],COMMIT) and type(c['arm_index']) is int and c['arm_index']>=0 and c['mode'] in ('visible','masked') and ishex(c['manifest_id']),'external arm context differs')
    m=envelope['manifest'];need(digest(m)==c['manifest_id'] and m['schema']=='i3-life-manifest/v2' and m['protocol']=='SYNTHETIC_DEV_SETTLEMENT_FORMAT_ONLY' and m['experimental_policy']=={'mode':c['mode'],'name':'UNREGISTERED_DEV_FIXTURE'} and type(m['horizon']) is int and 1<=m['horizon']<=64,'manifest identity')
    l=m['world']['laws'];need(body(m['world']['body']) and l['version']=='i3-body-laws-v2' and all(num(v) and v>=0 for k,v in l.items() if k!='version'),'manifest body/laws')
    rows=envelope['steps'];n=envelope['steps_lived'];need(type(rows) is list and type(n) is int and len(rows)==n and 1<=n<=m['horizon'],'trace length')
    ctxsha=digest(c);native=c['manifest_id'];priv=ctxsha;s=initial_private();previous_body=m['world']['body'];prior_dead=[];total={k:{p:0. for p in PRICE} for k in CHANNELS};receipt_rows=[];observed_count=0
    for i,x in enumerate(rows,1):
        need(type(x) is dict and set(x)=={'record','work','accounting','funding_phases','info','private_state','native_step_head','private_step_head','observed_world_accounting'},'step shape')
        r=x['record'];info=x['info'];p=x['funding_phases'];need(type(r) is dict and set(r)==RECORD and type(r['t']) is int and r['t']==i and not prior_dead and body(r['body']) and type(r['dead']) is list and all(type(y) is str for y in r['dead']) and type(r['pos']) is list and len(r['pos'])==2 and all(type(y) is int for y in r['pos']) and same(r['option'],info['option']),'native record continuity')
        need(type(p) is dict and set(p)=={'decision','learning'},'phase roster');d=p['decision'];learning=p['learning'];phase(d,l);phase(learning,l)
        need(same(d['body_before'],previous_body) and same(learning['body_after_debit'],r['body']) and (not r['dead'] or same(learning['work'],ZERO)),'decision/learning chronology')
        total_work=add(d['work'],learning['work']);acc={k:{j:d['accounting'][k][j]+learning['accounting'][k][j] for j in PRICE} for k in CHANNELS}
        need(same(x['work'],total_work) and same(x['accounting'],acc),'aggregate native bill differs')
        for k in CHANNELS:
            for j in PRICE:total[k][j]+=acc[k][j]
        receipt=info['dev_personal_transition'];need(receipt['mode']==c['mode'] and same(receipt['body'],d['body_before']) and same(receipt['laws'],l) and same(receipt['total_work'],d['work']),'private decision bill binding')
        observed=x['observed_world_accounting']
        need((observed is not None)==(i==n),'fixture direct World witness must be terminal only')
        if observed is not None:
            need(same(observed,d['accounting']),'observed direct World accounting mismatch');observed_count+=1
        receipt_rows.append({'action':r['action'],'param':r['param'],'work':d['work'],'info':info,'world_accounting':observed})
        s=replay_private(s,receipt);need(same(s,x['private_state']),'private state snapshot differs from priced history')
        native=native_step(native,r,x['work'],x['accounting'],p);need(native==x['native_step_head'],'native step chain differs')
        priv=private_step(priv,ctxsha,i,native,info,x['private_state'],observed);need(priv==x['private_step_head'],'private sidecar chain differs')
        previous_body=r['body'];prior_dead=r['dead']
    terminal='dead' if prior_dead else 'censored';need(envelope['native_terminal']==terminal and (bool(prior_dead) or n==m['horizon']),'terminal/horizon mismatch')
    acct=envelope['native_accounting'];need(same(acct,{'schema':'SYNTHETIC_FORMAT_ONLY','totals':total}),'terminal totals differ')
    native=digest({'previous':native,'terminal':terminal,'accounting':acct})
    priv=digest({'previous':priv,'context_sha256':ctxsha,'native_terminal_head':native,'steps_lived':n,'terminal':terminal})
    need(ishex(expected_native_head) and ishex(expected_private_head) and native==envelope['native_head']==expected_native_head and priv==envelope['private_head']==expected_private_head,'externally pinned terminal heads differ')
    semantic=verify_receipts(receipt_rows)
    return {'status':'SYNTHETIC_FORMAT_VERIFIED','steps':n,'observed_direct_world_debits':observed_count,'receipt_semantics':semantic,'native_life':'NOT_RUN','world_physics':'NOT_VERIFIED','scientific_verdict':'NOT_ISSUED'}
