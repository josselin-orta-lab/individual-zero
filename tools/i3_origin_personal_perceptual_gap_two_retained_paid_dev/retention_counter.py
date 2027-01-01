"""Isolated retention witness: chronological disjoint lag-two edge counts.
No engine import, no policy, no fee, no forecast and no actual cohort data.
Oldest-first matching (not the currently qualified newest-two estimator).
Bound counters and timestamps explicitly, refuse further writes on saturation.
This illustrates an auditable fixed-state summary for already-paid stamps,
not a recommendation to retain stale information or activate a new estimator.
"""
from dataclasses import dataclass
MAX_TICK=2**31-1
MAX_EDGES=65535
@dataclass(frozen=True)
class Stamp:
    t:int
    wet:bool
    matched:bool
@dataclass(frozen=True)
class Counter:
    even:Stamp|None=None
    odd:Stamp|None=None
    latest:int|None=None
    total:int=0
    agree:int=0
    latest_edge_agree:bool|None=None
def need(x,m):
    if not x:raise ValueError(m)
def check(s):
    need(type(s) is Counter and type(s.total) is int and type(s.agree) is int and 0<=s.agree<=s.total<=MAX_EDGES,'bounded count')
    stamps=[(k,v) for k,v in enumerate((s.even,s.odd)) if v is not None]
    need(all(type(v) is Stamp and type(v.t) is int and 0<=v.t<=MAX_TICK and v.t%2==k and type(v.wet) is bool and type(v.matched) is bool for k,v in stamps),'typed parity stamp')
    need((s.latest is None)==(not stamps) and (s.latest is None or (type(s.latest) is int and s.latest==max(v.t for _,v in stamps))),'latest stamp')
    if s.latest is None:
        need((s.total,s.agree,s.latest_edge_agree)==(0,0,None),'empty state')
    else:
        latest=(s.even,s.odd)[s.latest%2]
        need((type(s.latest_edge_agree) is bool)==latest.matched,'latest edge identity')
        if latest.matched:
            need(s.total>0 and (s.agree>0 if s.latest_edge_agree else s.total>s.agree),'latest edge included in count')
        else:need(s.latest_edge_agree is None,'unmatched source')
    return s
def append_paid(s,t,wet,paid):
    check(s);need(paid is True and type(t) is int and 0<=t<=MAX_TICK and type(wet) is bool and (s.latest is None or t>s.latest),'actual paid chronological stamp')
    # No reset, silent decay, wrap or hidden phase. At capacity refuse writes.
    need(s.total<MAX_EDGES,'bounded summary saturated')
    slots=[s.even,s.odd];prev=slots[t%2];match=prev is not None and prev.t==t-2 and not prev.matched
    agreement=wet==prev.wet if match else None
    slots[t%2]=Stamp(t,wet,match)
    return check(Counter(*slots,t,s.total+int(match),s.agree+int(agreement is True),agreement))
def counts_without_latest_source(s,source):
    check(s);need(type(source) is int and s.latest==source,'source must be exact latest paid stamp')
    n=s.total-int(s.latest_edge_agree is not None);a=s.agree-int(s.latest_edge_agree is True)
    need(0<=a<=n,'source exclusion');return n,a
def batch_oldest(stamps,exclude_last=False):
    """Reference finite explicit greedy graph reduction, independent of state."""
    rows=list(stamps);need(all(type(t) is int and type(w) is bool for t,w in rows) and all(a[0]<b[0] for a,b in zip(rows,rows[1:])),'typed chronological stamps')
    rows=rows[:-1] if exclude_last else rows;bits=dict(rows);used=set();edges=[]
    for t,w in rows:
        if t in used or t-2 not in bits or t-2 in used:continue
        used.update((t-2,t));edges.append((t-2,t,bits[t-2]==w))
    return len(edges),sum(e[2] for e in edges)
