"""Fixed bounded paid-personal agreement estimator, prospective DEV draft.
No external truth, regime, assigned schedule, future observation, policy or World.
Work counts here are structural diagnostics only, not metered native cost.
"""
from fractions import Fraction

def need(ok,msg):
    if not ok:raise ValueError(msg)

def forecast(snapshot,issue_tick,target_capture):
    need(type(snapshot) is dict and set(snapshot)=={'pulse','cursor','latest','slots'},'exact ring snapshot schema')
    need(type(issue_tick) is int and type(target_capture) is int and 1<=issue_tick<target_capture<=48,'planned future capture identity')
    pulse=snapshot['pulse'];cursor=snapshot['cursor'];slot=snapshot['slots'];latest=snapshot['latest'];need(type(pulse) is int and pulse==issue_tick-1 and type(cursor) is int and 0<=cursor<8 and type(slot) is list and len(slot)==8,'exact ring clock and capacity')
    back=[];absent=False;last=None
    for n in range(8):
        x=slot[(cursor-1-n)%8]
        if x is None:absent=True;continue
        need(not absent and type(x) is list and len(x)==2 and type(x[0]) is int and type(x[1]) is bool and 0<=x[0]<pulse and (last is None or x[0]<last),'strict prior chronology')
        last=x[0];back.append((x[0]+1,x[1]))
    need(2<=len(back)<=8 and type(latest) is int and latest==back[0][0]-1,'latest paid subjective source')
    source,bit=back[0];gap=target_capture-source;need(gap>0,'exact elapsed gap')
    # One timestamp map, one lookup for each valid prior stamp. No assumed age,
    # regime or direction; both matching and opposite bits are informative.
    stamps=dict(back);edges=[];agreements=0
    for t,b in reversed(back):
        future=t+gap
        if future in stamps:edges.append((t,future));agreements+=int(stamps[future]==b)
    q=Fraction(agreements+1,len(edges)+2);p=q if bit else 1-q
    return {'source_paid_capture':source,'gap':gap,'subjective_bit':bit,'support':len(edges),'agreements':agreements,'q':str(q),'p':str(p),'edge_ids':[list(x) for x in edges], 'structural_counts':{'slots_examined':8,'valid_paid_stamps':len(back),'timestamp_lookups':len(back)},'scope':'DETACHED_NO_NATIVE_COST_OR_POLICY_EFFECT'}
