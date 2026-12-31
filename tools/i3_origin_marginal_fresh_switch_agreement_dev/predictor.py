"""One fixed bounded recency candidate, detached DEV only.

Newest two timestamp-exact vertex-disjoint edges, with Beta(1,1) shrinkage.
No schedule, switch boundary, external truth, future label, or native policy.
The rule is fixed before replay; overlapping stamps are not counted twice,
which does NOT prove independent evidence.
"""
from fractions import Fraction
from tools.i3_origin_marginal_lag_agreement_dev.predictor import forecast as all_edges_forecast,need

def forecast(snapshot,issue_tick,target_capture):
    full=all_edges_forecast(snapshot,issue_tick,target_capture)
    stamps={x[0]+1:x[1] for x in snapshot['slots'] if x is not None}
    used=set();selected=[]
    for a,b in reversed(full['edge_ids']):
        if a in used or b in used:continue
        selected.append([a,b]);used.update((a,b))
        if len(selected)==2:break
    selected.reverse()
    matched=sum(stamps[a]==stamps[b] for a,b in selected)
    q=Fraction(matched+1,len(selected)+2)
    p=q if full['subjective_bit'] else 1-q
    return {'source_paid_capture':full['source_paid_capture'],'gap':full['gap'],'subjective_bit':full['subjective_bit'],'support':len(selected),'agreements':matched,'q':str(q),'p':str(p),'edge_ids':selected,'full_support':full['support'],'all_edge_ids':full['edge_ids'],'structural_counts':{'slots_examined':8,'full_edge_candidates':full['support'],'selected_edges':len(selected)},'scope':'DETACHED_NEWEST_TWO_VERTEX_DISJOINT_NO_NATIVE_COST_OR_POLICY_EFFECT'}

def oldest_control(snapshot,issue_tick,target_capture):
    """Fixed capacity/shrinkage-matched secondary control, oldest edges first."""
    full=all_edges_forecast(snapshot,issue_tick,target_capture)
    stamps={x[0]+1:x[1] for x in snapshot['slots'] if x is not None}
    used=set();selected=[]
    for a,b in full['edge_ids']:
        if a in used or b in used:continue
        selected.append([a,b]);used.update((a,b))
        if len(selected)==2:break
    matched=sum(stamps[a]==stamps[b] for a,b in selected)
    q=Fraction(matched+1,len(selected)+2);p=q if full['subjective_bit'] else 1-q
    return {'source_paid_capture':full['source_paid_capture'],'gap':full['gap'],'subjective_bit':full['subjective_bit'],'support':len(selected),'agreements':matched,'q':str(q),'p':str(p),'edge_ids':selected,'scope':'SECONDARY_OLDEST_TWO_VERTEX_DISJOINT_CAPACITY_MATCHED_NO_NATIVE_COST_OR_POLICY_EFFECT'}
