"""Finite local split-mixture witness, exact synthetic fixture, no i3 data.

A fixed uniform prior over internal split positions with >=3 edges on each
side; beta(1,1) priors for the separate and shared Bernoulli models. The
calculation is a compatibility heuristic, not evidence that native i3
paid edges are independent, nor a regime label or activation rule.
"""
from fractions import Fraction as F
from itertools import product
from functools import lru_cache
from .compatibility import marginal
MAX_EDGES=12
MIN_SEGMENT=3
def split_ratio(bits):
    if type(bits) is not tuple or len(bits)>MAX_EDGES or not all(type(v) is bool for v in bits):
        raise ValueError('bounded Boolean edge outcomes')
    n=len(bits)
    if n<2*MIN_SEGMENT:return None
    k=sum(bits);a=0;terms=[]
    for j in range(1,n):
        a+=bits[j-1]
        if MIN_SEGMENT<=j<=n-MIN_SEGMENT:terms.append(marginal(j,a)*marginal(n-j,k-a))
    return sum(terms,F(0))/(len(terms)*marginal(n,k))
def refusal(bits):
    r=split_ratio(bits)
    if r is None:return 'INSUFFICIENT_EDGE_EVIDENCE_REFUSE_POOLING'
    if r>=4:return 'LOCAL_SPLIT_COMPATIBILITY_CONTRADICTION_REFUSE_POOLING'
    return 'NO_STRONG_CONTRADICTION_NOT_PERMISSION_TO_POOL'
@lru_cache(maxsize=MAX_EDGES)
def contradicted_sequences(n):
    if type(n) is not int or not 0<=n<=MAX_EDGES:raise ValueError('bounded horizon')
    return tuple(bits for bits in product((False,True),repeat=n) if refusal(bits)=='LOCAL_SPLIT_COMPATIBILITY_CONTRADICTION_REFUSE_POOLING')
def synthetic_probability(n,split,p,q):
    if type(n) is not int or type(split) is not int or not 0<=split<=n<=MAX_EDGES or type(p) is not F or type(q) is not F or not 0<=p<=1 or not 0<=q<=1:
        raise ValueError('exact independent synthetic rates')
    a=F(0)
    for bits in contradicted_sequences(n):
        k=sum(bits[:split]);j=sum(bits[split:])
        a+=p**k*(1-p)**(split-k)*q**j*(1-q)**(n-split-j)
    return a
