"""Finite exact synthetic paid-mask support bound, independent Bernoulli fixtures.

Counts oldest-first nonoverlapping lag-two edges in two parity paths. A
represented bit only means synthetic paid availability, not actual i3
behavior. No past data or target labels are read.
"""
from collections import defaultdict
from fractions import Fraction as F
def parity_counts(length,p):
    if type(length) is not int or not 0<=length<=64 or type(p) is not F or not 0<=p<=1:
        raise ValueError('bounded synthetic probability')
    # Unmatched availability flag means previous parity stamp paid and unused.
    state={(False,0):F(1)}
    for _ in range(length):
        nxt=defaultdict(F)
        for (u,n),v in state.items():
            nxt[False,n]+=v*(1-p)
            nxt[not u,n+int(u)]+=v*p
        state=nxt
    out=defaultdict(F)
    for (_,n),v in state.items():out[n]+=v
    assert sum(out.values())==1
    return dict(out)
def support_prob(ticks,p,required):
    if type(ticks) is not int or not 0<=ticks<=128 or type(required) is not int or not 0<=required<=64:
        raise ValueError('bounded synthetic horizon')
    a=parity_counts((ticks+1)//2,p);b=parity_counts(ticks//2,p)
    return sum((v*w for n,v in a.items() for m,w in b.items() if n+m>=required),F(0))
