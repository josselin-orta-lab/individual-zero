"""Supplied synthetic opportunity/label partition, not native verification.

Only an explicitly supplied paid settlement can produce a personal label.
A refused/unfunded/absent stamp cannot be treated as dry; an external label
cannot substitute for it. No unavailable label is automatically designated
for hypothetical completion. Terminal and horizon boundaries are explicit.
No real receipts, scores, model or native policy are read or modified.
"""
from collections import Counter
OBS='OBSERVED'
UNAVAILABLE='UNAVAILABLE_NO_COMPLETION_ASSUMED'
UNDEFINED='TARGET_NOT_DEFINED'
FAMILIES=('external_bit','personally_paid_bit')
STORAGE=('NO_OFFER','OFFER_UNAFFORDABLE','AFFORDABLE_REFUSED','OFFER_FUNDING_UNVERIFIED','PAID_WITHOUT_STAMP','PAID_STAMP_STORED')
PERSONAL=('NOT_SETTLED','SETTLED_PERSONAL_PAID_CAPTURE')
EXTERNAL=('OBSERVED_EXTERNAL_CAPTURE','EXTERNAL_CAPTURE_UNAVAILABLE')
BOUNDARY='NO_ACTUAL_TARGET_OCCURRENCE'

def require(ok,msg):
    if not ok:raise ValueError(msg)

def check_witness(r):
    keys={'pair','issue','target','horizon','terminal','storage','paid_bit','settlement','settlement_token','personal_bit','external','external_bit'}
    require(type(r) is dict and set(r)==keys,'exact supplied witness shape')
    p,i,t,h,n=(r[k] for k in ('pair','issue','target','horizon','terminal'))
    require(type(p) is str and p and all(type(x) is int for x in (i,t,h,n)) and 1<=i<=n<=h<=4096 and i<t<=4096,'bounded occurrence/terminal chronology')
    key=f'{i}:{t}'
    storage,paid,sett,token,personal,external,ext=(r[k] for k in ('storage','paid_bit','settlement','settlement_token','personal_bit','external','external_bit'))
    if t>n:
        require(storage==sett==external==BOUNDARY and paid is token is personal is ext is None,'no actual label or receipt beyond terminal')
        reason='OUTSIDE_HORIZON' if t>h else 'BEYOND_NATIVE_TERMINAL'
        return key,{'external_bit':(UNDEFINED,None,reason),'personally_paid_bit':(UNDEFINED,None,reason)}
    require(storage in STORAGE and sett in PERSONAL and external in EXTERNAL,'actual target disposition')
    require(type(paid) is bool if storage=='PAID_STAMP_STORED' else paid is None,'stored paid bit only')
    if sett=='SETTLED_PERSONAL_PAID_CAPTURE':
        require(storage=='PAID_STAMP_STORED' and token==key and type(personal) is bool and personal is paid,'exact personally settled paid occurrence')
        a=(OBS,personal,'PERSONAL_PAID_SETTLED')
    else:
        require(token is None and personal is None,'unsettled is not scored')
        a=(UNAVAILABLE,None,storage if storage!='PAID_STAMP_STORED' else 'PAID_STAMP_WITHOUT_SELECTED_SETTLEMENT')
    if external=='OBSERVED_EXTERNAL_CAPTURE':
        require(type(ext) is bool,'Boolean external capture')
        b=(OBS,ext,'EXTERNAL_CAPTURE_OBSERVED')
    else:
        require(ext is None,'unavailable external capture is not dry')
        b=(UNAVAILABLE,None,'EXTERNAL_CAPTURE_UNAVAILABLE')
    return key,{'external_bit':b,'personally_paid_bit':a}

def partition(rows,assigned_pairs):
    require(type(rows) is list and type(assigned_pairs) is list and all(type(x) is str and x for x in assigned_pairs) and len(assigned_pairs)==len(set(assigned_pairs)),'exact assigned roster')
    selected=set();issues=set();targets=set();per={f:{p:Counter() for p in assigned_pairs} for f in FAMILIES}
    horizons={};output=[]
    for r in rows:
        token,labels=check_witness(r);p,i,t=r['pair'],r['issue'],r['target']
        require(p in per[FAMILIES[0]] and (p,i) not in issues and (p,t) not in targets,'unique selected issue and target')
        require(horizons.setdefault(p,(r['horizon'],r['terminal']))==(r['horizon'],r['terminal']),'pair horizon/terminal drift')
        issues.add((p,i));targets.add((p,t));selected.add(p)
        out={'pair':p,'occurrence':token,'labels':{}}
        for f,(state,bit,reason) in labels.items():
            per[f][p][state]+=1;out['labels'][f]={'state':state,'bit':bit,'reason':reason}
        output.append(out)
    d={}
    for f in FAMILIES:
        groups=per[f]
        d[f]={'assigned_pairs':len(assigned_pairs),'selected_pairs':len(selected),
              'no_selected_pairs':len(assigned_pairs)-len(selected),
              'selected_occurrences':len(rows),
              'observed_pairs':sum(c[OBS]>0 for c in groups.values()),
              'selected_pairs_with_no_observed_label':sum(c[OBS]==0 and sum(c.values())>0 for c in groups.values()),
              'counts':{k:sum(c[k] for c in groups.values()) for k in (OBS,UNAVAILABLE,UNDEFINED)},
              'per_pair':[{'pair':p,'observed':groups[p][OBS],'unavailable':groups[p][UNAVAILABLE],'undefined':groups[p][UNDEFINED]} for p in assigned_pairs]}
        require(sum(d[f]['counts'].values())==len(rows),'label denominator conservation')
    return {'scope':'SUPPLIED_SYNTHETIC_SELECTED_LABEL_DENOMINATORS_ONLY_NOT_NATIVE_CUSTODY_OR_PAYMENT_PROOF','scientific_verdict':'NOT_ISSUED','activation':'NOT_AUTHORIZED','denominators':d,'rows':output}

def supplied_sensitivity_rows(witness_rows,assigned_pairs,label_family,probabilities):
    """Prepare separate-family rows for the synthetic completion fixture.

    No hypothesis of hypothetical completion is introduced here. Every
    unavailable/undefined occurrence stays unscored. Exact supplied forecast
    values are not authenticated, and no score is computed by this adapter.
    """
    from .missing_label_error_bounds import probability
    require(type(label_family) is str and label_family in FAMILIES,'one exact label family required')
    d=partition(witness_rows,assigned_pairs)
    require(type(probabilities) is list,'supplied probability roster')
    probs={}
    for p in probabilities:
        require(type(p) is dict and set(p)=={'pair','occurrence','reference_p','candidate_p'},'exact supplied forecast shape')
        require(type(p['pair']) is str and type(p['occurrence']) is str,'forecast occurrence identity')
        key=(p['pair'],p['occurrence'])
        require(key not in probs,'duplicated forecast occurrence')
        probability(p['reference_p']);probability(p['candidate_p'])
        probs[key]=p
    require(set(probs)=={(r['pair'],r['occurrence']) for r in d['rows']},'forecast/label occurrence roster differs')
    out=[]
    for r in d['rows']:
        label=r['labels'][label_family]
        out.append(probs[(r['pair'],r['occurrence'])]|{'label_family':label_family,'label_state':label['state'],'label':label['bit']})
    return out
