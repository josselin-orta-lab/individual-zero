"""Supplied synthetic partial paid-content witnesses, not native evidence.

An interruption cannot be converted into a refusal, zero work, a hidden score,
or a retry authorization. Only an acknowledged exact supplied debit permits an
arithmetic charge field; an intent without acknowledgement stays unresolved.
No native production, receipt authentication, scientific effect or price.
"""
from collections import Counter
from fractions import Fraction as F
from .paid_pair_boundary import ARMS,need,balance,cost,sha,review_arm,PAID

INTERRUPTED='INTERRUPTED_NO_RETRY'
PREFIXES=([],['QUOTE'],['QUOTE','DEBIT_INTENT'],['QUOTE','DEBIT'],['QUOTE','DEBIT','COMPUTE'])
def review_interrupted(r):
    keys={'pair','occurrence','arm','status','before','after','declared_work','actual_work','events','computed_digest','visible_digest','retry'}
    need(type(r) is dict and set(r)==keys,'exact supplied interruption shape')
    need(r['status']==INTERRUPTED and r['retry'] is False,'interruption never retries')
    need(type(r['pair']) is str and r['pair'] and type(r['occurrence']) is str and r['occurrence'] and r['arm'] in ARMS,'occurrence identity')
    b=balance(r['before']);events=r['events'];decl=r['declared_work'];actual=r['actual_work'];after=r['after'];digest=r['computed_digest']
    need(type(events) is list and all(type(x) is str for x in events) and events in PREFIXES,'unambiguous interrupted prefix only')
    need(r['visible_digest'] is None,'no actual exposed content claimed by incomplete prefix')
    if not events:
        need(decl is actual is after is digest is None,'absent offer witness does not imply zero work')
        stage='NO_OFFER_WITNESS_INTERRUPTED';known=None
    else:
        q=cost(decl)
        if 'DEBIT' not in events:
            need(actual is after is digest is None,'unacknowledged debit stays unknown')
            stage='DEBIT_INTENT_UNACKNOWLEDGED' if 'DEBIT_INTENT' in events else 'QUOTE_ONLY_INTERRUPTED'
            known=None
        else:
            need(actual==decl and cost(actual)==q and all(x>=y for x,y in zip(b,q)),'acknowledged supplied debit work')
            need(balance(after)==tuple(x-y for x,y in zip(b,q)),'exact acknowledged supplied debit')
            if 'COMPUTE' in events:
                need(sha(digest),'exact supplied computed identity')
                stage='COMPUTED_NO_REVEAL_OR_DISCARD_ACK'
            else:
                need(digest is None,'no computed result witness')
                stage='DEBIT_ACK_NO_COMPUTE_ACK'
            known={'energy':str(q[0]),'vigilance':str(q[1])}
    return {'scope':'SUPPLIED_SYNTHETIC_INTERRUPTION_ONLY_NO_NATIVE_RECEIPT',
            'stage':stage,'known_supplied_charge':known,'charge_unresolved':known is None,
            'result_computed_witness':digest is not None,'matched_paid_content':False,
            'retry_authorized':False,'native_payment_established':False,'scientific_verdict':'NOT_ISSUED'}
def summarize_supplied(rows):
    need(type(rows) is list,'supplied occurrence roster')
    seen=set();counts=Counter();e=v=F(0);unknown=0;completed=0;paid_interrupted=0
    for r in rows:
        need(type(r) is dict,'receipt')
        key=(r.get('pair'),r.get('occurrence'),r.get('arm'))
        need(all(type(k) is str and k for k in key) and key not in seen,'unique receipt occurrence')
        seen.add(key)
        if r.get('status')==INTERRUPTED:
            q=review_interrupted(r);counts[q['stage']]+=1;bill=q['known_supplied_charge']
            if bill is None:unknown+=1
            else:paid_interrupted+=1
        else:
            q=review_arm(r);counts[r['status']]+=1;bill=q['charge']
            if r['status']==PAID:completed+=1
        if bill is not None:e+=F(bill['energy']);v+=F(bill['vigilance'])
    need(sum(counts.values())==len(rows),'denominator conservation')
    # Known observed subset, not a total if one or more bills are unresolved.
    return {'scope':'SUPPLIED_SYNTHETIC_PARTIAL_COST_DENOMINATORS_ONLY',
            'receipts':len(rows),'dispositions':dict(sorted(counts.items())),
            'completed_paid_receipts':completed,'acknowledged_paid_interrupted_receipts':paid_interrupted,
            'unresolved_charge_receipts':unknown,'known_supplied_charge_subtotal':{'energy':str(e),'vigilance':str(v)},
            'all_supplied_charge_dispositions_resolved':unknown==0,'native_payment_established':False,
            'scientific_verdict':'NOT_ISSUED','activation':'NOT_AUTHORIZED'}
