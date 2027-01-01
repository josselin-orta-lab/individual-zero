"""Synthetic temporal roster for compatibility witness, not paid receipt proof."""
from dataclasses import dataclass
from .compatibility import N,witness
MAX_TICK=2**31-1
@dataclass(frozen=True)
class Edge:
    start:int
    end:int
    agree:bool
def checked(edges):
    if type(edges) is not tuple or len(edges)>2*N:raise ValueError('bounded roster')
    used=set();last=-1
    for e in edges:
        if type(e) is not Edge or type(e.start) is not int or type(e.end) is not int or type(e.agree) is not bool or not 0<=e.start<e.end<=MAX_TICK or e.end-e.start!=2 or e.end<=last or e.start in used or e.end in used:
            raise ValueError('chronological disjoint exact gap-two edges')
        used.update((e.start,e.end));last=e.end
    return edges
def append_edge(edges,e):
    # Caller must establish paid provenance separately. Validate before eviction.
    checked(edges)
    if type(e) is not Edge:raise ValueError('typed edge')
    if len(edges)==2*N:
        checked(edges[1:]+(e,))
        if e.start in (edges[0].start,edges[0].end) or e.end in (edges[0].start,edges[0].end):raise ValueError('evicted overlap')
        return edges[1:]+(e,)
    return checked(edges+(e,))
def local_witness(edges,source_tick,issue_tick):
    checked(edges)
    if type(source_tick) is not int or type(issue_tick) is not int or not 0<=source_tick<issue_tick<=MAX_TICK or any(e.end>source_tick for e in edges):
        raise ValueError('strict pre-query temporal boundary')
    # No edge reaching the latest paid source is evidence for its own prediction.
    prior=tuple(e for e in edges if e.end<source_tick)
    old=prior[:-N];recent=prior[-N:]
    # If current source consumed the most recent edge, capacity 12 can no
    # longer furnish two complete windows; explicit refusal, no imputation.
    return witness(tuple(e.agree for e in old),tuple(e.agree for e in recent))
