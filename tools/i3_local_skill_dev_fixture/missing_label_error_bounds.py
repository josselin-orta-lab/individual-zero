"""Exact sensitivity to hypothetical binary completion, not a new experiment.

Use individually bound selected query occurrences, never reinterpret an
unavailable/unpaid bit as dry. A target that is undefined (for example after
native termination) cannot be numerically completed. A missing target
explicitly identified as a hypothetical binary-completion exercise contributes
only an interval. Other unavailable labels remain unscored and distinct from
undefined targets. This is a detached, non-admission diagnostic; it must not be
used to choose a model, adjust a gate, or assert what the individual observed.
"""
from collections import defaultdict
from fractions import Fraction

OBSERVED='OBSERVED'
MISSING='UNAVAILABLE_HYPOTHETICAL_BINARY_COMPLETION_ONLY'
UNDEFINED='TARGET_NOT_DEFINED'
UNAVAILABLE='UNAVAILABLE_NO_COMPLETION_ASSUMED'
STATES={OBSERVED,MISSING,UNDEFINED,UNAVAILABLE}
FAMILIES={'external_bit','personally_paid_bit'}

def require(ok,msg):
    if not ok: raise ValueError(msg)

def probability(x):
    require(type(x) is str and 0<len(x)<=128,'bounded canonical rational probability required')
    try:v=Fraction(x)
    except (ValueError,ZeroDivisionError) as e:raise ValueError('invalid rational probability') from e
    require(str(v)==x and 0<=v<=1,'probability outside contract')
    return v

def average(xs):
    return sum(xs,Fraction(0))/len(xs) if xs else None

def exact_str(x):
    return None if x is None else str(x)

def difference(p,q,y):
    # Signed candidate minus reference squared error.
    return (q-y)**2-(p-y)**2

def bounds(rows,assigned_pairs,label_family):
    require(type(label_family) is str and label_family in FAMILIES,'one exact label family required')
    require(type(rows) is list and type(assigned_pairs) is list and
            all(type(k) is str and k for k in assigned_pairs) and
            len(set(assigned_pairs))==len(assigned_pairs),'exact assigned pair roster')
    allowed=set(assigned_pairs);seen=set();per=defaultdict(list)
    counts={k:0 for k in sorted(STATES)};observed=defaultdict(list);any_selected=set();unavailable_no_completion=set();undefined=set()
    for r in rows:
        require(type(r) is dict and set(r)=={'pair','occurrence','reference_p','candidate_p','label_state','label','label_family'},'row shape')
        require(r['label_family']==label_family,'mixed label families')
        pair,occ=r['pair'],r['occurrence']
        require(type(pair) is str and pair in allowed and type(occ) is str and occ and (pair,occ) not in seen,'selected occurrence identity')
        seen.add((pair,occ));any_selected.add(pair)
        p,q=probability(r['reference_p']),probability(r['candidate_p'])
        state,y=r['label_state'],r['label']
        require(type(state) is str and state in STATES,'label state')
        require(type(y) is bool if state==OBSERVED else y is None,'unavailable is not dry')
        counts[state]+=1
        if state==UNAVAILABLE:unavailable_no_completion.add(pair)
        if state==UNDEFINED:undefined.add(pair)
        if state in (UNDEFINED,UNAVAILABLE):
            # No target, or no permissible hypothetical completion. Never infer a score.
            continue
        if state==OBSERVED:
            d=difference(p,q,int(y));lo=hi=d;observed[pair].append(d)
        else:
            d0,d1=difference(p,q,0),difference(p,q,1)
            lo,hi=min(d0,d1),max(d0,d1)
        per[pair].append((lo,hi))
    # No selected or no defined/hypothetically completable target is not a zero error.
    # Results refer only to pairs with a nonempty relevant denominator.
    low=average([average([x[0] for x in v]) for v in per.values()])
    high=average([average([x[1] for x in v]) for v in per.values()])
    o=average([average(x) for x in observed.values()])
    return {'scope':'DETACHED_HYPOTHETICAL_COMPLETION_SENSITIVITY_ONLY_NO_ADMISSION',
            'scientific_verdict':'NOT_ISSUED','activation':'NOT_AUTHORIZED','label_family':label_family,
            'assigned_pairs':len(assigned_pairs),'selected_pairs':len(any_selected),
            'pairs_without_selected_occurrences':len(allowed-any_selected),
            'selected_pairs_without_defined_or_hypothetical_target':len(any_selected-set(per)),
            'completion_pairs':len(per),'observed_pairs':len(observed),
            'pairs_with_undefined_targets':len(undefined),'pairs_with_unavailable_noncompleted_targets':len(unavailable_no_completion),
            'selected_occurrences':len(seen),'label_counts':counts,
            'observed_only_equal_pair_candidate_minus_reference_mse':exact_str(o),
            'hypothetical_full_equal_pair_mse_difference_interval':[exact_str(low),exact_str(high)]}
