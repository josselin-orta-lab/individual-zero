"""Supplied synthetic paired paid-content boundary, not a native producer.

Work is declared by the fixture caller; no candidate work amount, price or
schedule is proposed here. Explicit E/V balances and ordered event witnesses
are checked algebraically. A syntactically valid supplied receipt is never
evidence of actual native execution, a policy effect, or scientific admission.
"""
from fractions import Fraction as F
import re
KEYS=('cycles','simulated_steps','memory_items','replays')
E=(F(1,50),F(1,500),F(1,5000),F(1,200))
V=(F(1,20),F(1,500),F(0),F(1,100))
ARMS=('VISIBLE','MASKED')
NO_OFFER='NO_OFFER'
UNAFFORDABLE='OFFER_UNAFFORDABLE'
REFUSAL='AFFORDABLE_REFUSAL'
PAID='PAID_COMPUTED'
def need(x,msg):
    if not x:raise ValueError(msg)
def rational(v):
    need(type(v) is str and 0<len(v)<=128,'bounded canonical rational')
    try:q=F(v)
    except (ValueError,ZeroDivisionError) as e:raise ValueError('invalid rational') from e
    need(str(q)==v and q>=0,'nonnegative canonical rational')
    return q
def balance(v):
    need(type(v) is dict and set(v)=={'energy','vigilance'},'two-currency balance')
    return (rational(v['energy']),rational(v['vigilance']))
def cost(w):
    need(type(w) is dict and set(w)==set(KEYS) and all(type(w[k]) is int and 0<=w[k]<=4096 for k in KEYS),'bounded integer work')
    a=tuple(w[k] for k in KEYS)
    q=(sum((x*y for x,y in zip(a,E)),F(0)),sum((x*y for x,y in zip(a,V)),F(0)))
    need(q[0]>0,'genuine paid work required')
    return q
def sha(x):return type(x) is str and re.fullmatch('[0-9a-f]{64}',x) is not None
def review_arm(r):
    need(type(r) is dict and set(r)=={'pair','occurrence','arm','status','before','after','declared_work','actual_work','events','computed_digest','visible_digest'},'exact supplied arm witness')
    need(type(r['pair']) is str and r['pair'] and type(r['occurrence']) is str and r['occurrence'] and r['arm'] in ARMS,'pair/occurrence identity')
    b,a=balance(r['before']),balance(r['after']);st=r['status'];events=r['events'];decl=r['declared_work'];actual=r['actual_work'];computed=r['computed_digest'];visible=r['visible_digest']
    need(type(events) is list and all(type(x) is str for x in events),'exact ordered event witness')
    if st==NO_OFFER:
        need(decl is actual is computed is visible is None and events==[] and a==b,'no offer has no work or reveal')
        return {'affordable':None,'paid':False,'charge':None}
    q=cost(decl);aff=all(x>=y for x,y in zip(b,q))
    if st in (UNAFFORDABLE,REFUSAL):
        need((st==UNAFFORDABLE and not aff) or (st==REFUSAL and aff),'funding disposition')
        need(events==['QUOTE','REFUSE'] and actual is computed is visible is None and a==b,'refusal cannot debit, compute or reveal')
        return {'affordable':aff,'paid':False,'charge':None}
    need(st==PAID and aff and actual==decl and cost(actual)==q,'actual declared paid work and affordability')
    need(a==tuple(x-y for x,y in zip(b,q)),'exact supplied E/V debit')
    need(sha(computed),'computed result identity')
    if r['arm']=='VISIBLE':
        need(events==['QUOTE','DEBIT','COMPUTE','REVEAL'] and visible==computed,'visible result only after funded compute')
    else:
        need(events==['QUOTE','DEBIT','COMPUTE','DISCARD'] and visible is None,'masked result never revealed')
    return {'affordable':True,'paid':True,'charge':{'energy':str(q[0]),'vigilance':str(q[1])}}
def review_pair(rows):
    need(type(rows) is list and len(rows)==2,'exact two supplied arms')
    vv=[review_arm(r) for r in rows];pairs={r['arm']:(r,v) for r,v in zip(rows,vv)}
    need(set(pairs)==set(ARMS),'paired arm roster')
    a,x=pairs['VISIBLE'];b,y=pairs['MASKED']
    need((a['pair'],a['occurrence'])==(b['pair'],b['occurrence']),'same occurrence')
    same_funding=a['before']==b['before']
    same_work=a['declared_work']==b['declared_work']
    matched=x['paid'] and y['paid'] and same_funding and same_work and x['charge']==y['charge'] and a['after']==b['after'] and a['computed_digest']==b['computed_digest']
    return {'scope':'SUPPLIED_SYNTHETIC_PAID_CONTENT_BOUNDARY_ONLY_NO_NATIVE_FUNDING_ATTESTATION',
            'scientific_verdict':'NOT_ISSUED','activation':'NOT_AUTHORIZED','pair':a['pair'],'occurrence':a['occurrence'],
            'arm_dispositions':{k:{'status':r['status'],**v} for k,(r,v) in pairs.items()},
            'same_supplied_pre_funding':same_funding,'same_declared_work':same_work,
            'status':'SYNTHETIC_MATCHED_PAID_CONTENT_ONLY' if matched else 'NO_MATCHED_PAID_CONTENT_WITNESS',
            'native_payment_established':False,'motor_effect_established':False}
