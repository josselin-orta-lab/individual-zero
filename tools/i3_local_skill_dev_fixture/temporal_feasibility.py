"""Operator-only upper bounds on prospective query opportunities.

All allowed historical stamps are assumed paid, no actual acquisition or
labels supplied. Never imported by native life/policy. A bound can reject an
impossible design; meeting it is not evidence of actual eligibility,
coverage, survival, skill or stationarity.
"""
from dataclasses import dataclass
MAX_TICK=4096
def need(x,msg):
    if not x:raise ValueError(msg)
def edge_bound(lo,hi,omit=None):
    """Inclusive interval; exact maximum matching of gap-two parity paths."""
    need(type(lo) is int and type(hi) is int and 0<=lo<=MAX_TICK and -1<=hi<=MAX_TICK and (omit is None or type(omit) is int and 0<=omit<=MAX_TICK),'bounded ticks')
    if hi<lo:return 0
    val=0
    for parity in (0,1):
        a=lo+((parity-lo)%2);b=hi-((hi-parity)%2)
        if a>b:continue
        n=(b-a)//2+1
        if omit is not None and a<=omit<=b and omit%2==parity:
            left=(omit-a)//2;right=(b-omit)//2
            val+=left//2+right//2
        else:val+=n//2
    return val
def query_bound(lo,source,issue):
    need(type(source) is int and type(issue) is int and 0<=lo<=source<issue<=MAX_TICK,'strict paid source before issue')
    # Generous: every eligible tick preceding issue could have been paid,
    # even if this would contradict the declared latest-source identity.
    generous=edge_bound(lo,issue-1,source)
    # Stronger: if source is latest paid stamp, no paid ticks after it exist.
    exact=edge_bound(lo,source-1)
    need(exact<=generous,'bound ordering')
    return {'latest_source_bound':exact,'generous_issue_bound':generous}
@dataclass(frozen=True)
class Segment:
    start:int
    stop:int    # exclusive; target must also lie in this segment
def opportunities(horizon,segments,required,gap=2):
    need(type(horizon) is int and 1<=horizon<=MAX_TICK and type(required) is int and 1<=required<=MAX_TICK//2 and gap==2 and type(gap) is int,'bounded design')
    need(type(segments) is tuple and len(segments)>0 and all(type(s) is Segment and type(s.start) is int and type(s.stop) is int and 0<=s.start<s.stop<=horizon for s in segments),'strict segment roster')
    need(segments[0].start==0 and segments[-1].stop==horizon and all(a.stop==b.start for a,b in zip(segments,segments[1:])),'complete nonoverlapping contiguous segments')
    rows=[]
    for seg in segments:
        candidates=[]
        # Latest possible source (issue-1); maximizes support under all-paid
        # prefix. Target is defined as source+gap, in the same segment.
        for issue in range(seg.start+1,seg.stop):
            source=issue-1;target=source+gap
            if target>=seg.stop:continue
            local=query_bound(seg.start,source,issue)['latest_source_bound']
            global_bound=query_bound(0,source,issue)['latest_source_bound']
            candidates.append((issue,local,global_bound))
        elig=[i for i,l,g in candidates if l>=required]
        global_elig=[i for i,l,g in candidates if g>=required]
        rows.append({'segment':[seg.start,seg.stop],'possible_issue_slots':len(candidates),'within_segment_upper_eligible_slots':len(elig),'all_history_upper_eligible_slots':len(global_elig),'first_within_segment_slot':min(elig,default=None),'first_all_history_slot':min(global_elig,default=None)})
    return {'scope':'PROSPECTIVE_STRUCTURAL_UPPER_BOUND_ONLY_NO_NATIVE_QUERY_OR_PAYMENTS','horizon':horizon,'required_disjoint_edges':required,'segments':rows}
