"""Supplied synthetic planned paid-content roster, not native evidence.

A missing receipt is not a zero bill or an affordable refusal. This wrapper
compares supplied receipts against an exact two-arm planned occurrence roster.
No native policy, price, admission, or retry follows from its result.
"""
from collections import Counter
from .paid_pair_boundary import ARMS,need,review_pair
from .interrupted_paid_boundary import INTERRUPTED,summarize_supplied

def identity(v):
    need(type(v) is str and 0<len(v)<=128,'bounded planned identity')
    return v

def review_roster(planned,rows):
    need(type(planned) is list and 0<len(planned)<=4096 and type(rows) is list and
         len(rows)<=2*len(planned),'bounded planned roster')
    expected=set()
    for p in planned:
        need(type(p) is dict and set(p)=={'pair','occurrence'},'exact planned occurrence')
        k=(identity(p['pair']),identity(p['occurrence']))
        need(k not in expected,'duplicate planned occurrence')
        expected.add(k)
    actual={}
    for r in rows:
        need(type(r) is dict,'receipt')
        k=(identity(r.get('pair')),identity(r.get('occurrence')),r.get('arm'))
        need(type(k[2]) is str and k[2] in ARMS and k[:2] in expected,'unplanned receipt')
        need(k not in actual,'duplicate receipt occurrence')
        actual[k]=r
    supplied=summarize_supplied(rows)
    states=Counter();matched=0;missing=0
    for p in sorted(expected):
        arms=[actual.get(p+(a,)) for a in ARMS]
        missing+=sum(r is None for r in arms)
        if any(r is None for r in arms):
            states['MISSING_ARM_WITNESS']+=1
        elif any(r['status']==INTERRUPTED for r in arms):
            states['INTERRUPTED_ARM_WITNESS']+=1
        else:
            q=review_pair(arms)
            if q['status']=='SYNTHETIC_MATCHED_PAID_CONTENT_ONLY':
                states['SYNTHETIC_MATCHED_PAID_CONTENT_ONLY']+=1
                matched+=1
            else:
                states['COMPLETE_BUT_UNMATCHED']+=1
    need(sum(states.values())==len(expected) and len(actual)+missing==2*len(expected),'planned denominator')
    unresolved=missing+supplied['unresolved_charge_receipts']
    complete=unresolved==0
    subtotal=supplied['known_supplied_charge_subtotal']
    return {'scope':'SUPPLIED_SYNTHETIC_PLANNED_PAID_ROSTER_ONLY',
            'planned_occurrences':len(expected),'planned_arm_receipts':2*len(expected),
            'supplied_arm_receipts':len(actual),'missing_arm_receipts':missing,
            'unresolved_planned_charge_receipts':unresolved,
            'pair_dispositions':{k:states[k] for k in ('MISSING_ARM_WITNESS','INTERRUPTED_ARM_WITNESS',
                                                        'COMPLETE_BUT_UNMATCHED','SYNTHETIC_MATCHED_PAID_CONTENT_ONLY')},
            'synthetic_matched_occurrences':matched,'supplied_receipt_summary':supplied,
            'known_supplied_charge_subtotal':subtotal,
            'all_planned_charge_dispositions_resolved':complete,
            'complete_planned_supplied_charge':subtotal if complete else None,
            'native_payment_established':False,'scientific_verdict':'NOT_ISSUED',
            'activation':'NOT_AUTHORIZED','retry_authorized':False}
