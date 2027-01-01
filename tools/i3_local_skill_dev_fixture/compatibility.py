"""Illustrative local compatibility witness, exact finite synthetic math only.

Two disjoint chronological windows of already-paid edge agreement bits.
No native integration, history/corpus read, environment/phase, cost, labels,
or permission to predict. The witness is not a stationarity test in i3.
"""
from fractions import Fraction as F
from math import comb
from typing import NamedTuple
N=6
class Witness(NamedTuple):
    status:str
    separate_over_shared:F|None
def marginal(n,k):
    if type(n) is not int or type(k) is not int or not 0<=k<=n:
        raise ValueError('typed finite counts')
    # probability of a particular ordered bit sequence, beta(1,1) prior
    return F(1,(n+1)*comb(n,k))
def witness(older,recent):
    if type(older) is not tuple or type(recent) is not tuple or not all(type(v) is bool for v in older+recent) or len(older)>N or len(recent)>N:
        raise ValueError('two bounded typed disjoint windows')
    if len(older)!=N or len(recent)!=N:return Witness('INSUFFICIENT_LOCAL_EDGE_EVIDENCE_REFUSE_POOLING',None)
    a,b=sum(older),sum(recent)
    ratio=marginal(N,a)*marginal(N,b)/marginal(2*N,a+b)
    if ratio>=4:return Witness('LOCAL_COMPATIBILITY_CONTRADICTION_REFUSE_POOLING',ratio)
    return Witness('NO_STRONG_CONTRADICTION_NOT_PERMISSION_TO_POOL',ratio)
def from_count(k):return (True,)*k+(False,)*(N-k)
def synthetic_probability(p,q):
    # Independent Bernoulli edge bits are a mathematical fixture only.
    if type(p) is not F or type(q) is not F or not 0<=p<=1 or not 0<=q<=1:raise ValueError('exact probability')
    out=F(0)
    for a in range(N+1):
        for b in range(N+1):
            if witness(from_count(a),from_count(b)).status=='LOCAL_COMPATIBILITY_CONTRADICTION_REFUSE_POOLING':
                out+=comb(N,a)*p**a*(1-p)**(N-a)*comb(N,b)*q**b*(1-q)**(N-b)
    return out
