"""Draft projection of already cold-verified pair selection boundaries.

No counterfactual competition simulation, additional decision, or motor call.
The prior paid-content pair verifier must succeed before this projection.
"""
import json
from tools.i3_private_transition_dev.pair_cold import verify_pair
from tools.i3_internal_dev_ledger import need

FIELDS=('winner_before_control','final_admitted_option','motor_command','control_attempts','competition_cycles')


def observe(trace_row, competition_row):
    o=trace_row['info']['observer']
    c=competition_row['competition']
    # Unfunded decision states are retained as such, never silently equal to
    # a real admitted winner or a genuine motor command.
    winner=c['winner_before_control'] if c is not None else None
    option=c['final_admitted_option'] if c is not None else None
    attempts=c['control_attempts'] if c is not None else []
    cycles=c['paid_competition_cycles'] if c is not None else 0
    return {'winner_before_control':winner,'final_admitted_option':option,
            'motor_command':[trace_row['action'],trace_row['param']],
            'control_attempts':attempts,'competition_cycles':cycles,
            'funding':trace_row['info']['funding'],'decision_outcome':o['decision_outcome']}


def project(pair, a, b):
    """Pure projection only; public entry below first verifies raw originals."""
    ta,tb=a['trace'],b['trace']
    wa,wb=(x['observer_full_competition']['steps'] for x in (a,b))
    need(len(ta)==len(wa) and len(tb)==len(wb),'competition witness length')
    contrast=pair['first_contrast']
    firsts={k:None for k in FIELDS+('funding','decision_outcome')}
    at_contrast=None
    for i,(x,y,av,bv) in enumerate(zip(ta,tb,wa,wb),1):
        need(x['t']==y['t']==i,'unmatched chronological ticks')
        aa,bb=observe(x,av),observe(y,bv)
        for k in firsts:
            if aa[k]!=bb[k] and firsts[k] is None:firsts[k]=i
        if contrast is not None and i==contrast['tick']:
            at_contrast={'tick':i,'visible':aa,'masked':bb,'different_fields':[k for k in firsts if aa[k]!=bb[k]]}
    selection=[firsts[k] for k in ('winner_before_control','final_admitted_option','motor_command') if firsts[k] is not None]
    first_selection=min(selection) if selection else None
    if contrast is None:
        need(first_selection is None and all(v is None for v in firsts.values()) and len(ta)==len(tb),'unexplained selection divergence')
        disposition='NO_PAID_CONTENT_CONTRAST'
    else:
        t=contrast['tick']
        need(at_contrast is not None and all(v is None or v>=t for v in firsts.values()),'selection evidence before matched first contrast')
        if first_selection==t:disposition='IMMEDIATE_SELECTION_DIVERGENCE_AT_MATCHED_FIRST_CONTRAST'
        elif first_selection is not None:disposition='SUBSEQUENT_SELECTION_DIVERGENCE_AFTER_FIRST_CONTRAST'
        elif len(ta)!=len(tb) or a['terminal']!=b['terminal']:disposition='TERMINAL_DIVERGENCE_WITHOUT_SHARED_SELECTION_WITNESS'
        else:disposition='NO_SELECTION_DIVERGENCE_OBSERVED_WITH_PAID_CONTENT_CONTRAST'
    return {'schema':'i3-private-content-selection-boundary-projection/v1','status':disposition,
            'first_paid_content_contrast_tick':contrast['tick'] if contrast else None,
            'first_selection_divergence_tick':first_selection,'first_difference_by_field':firsts,
            'at_first_contrast':at_contrast,'paired_ticks':min(len(ta),len(tb)),
            'terminal_visible':a['terminal'],'terminal_masked':b['terminal'],
            'scope':'TECHNICAL_WITNESS_ONLY_NOT_CAUSAL_PERFORMANCE_GAIN_OR_INDEPENDENT_SAMPLE',
            'scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED'}


def audit(raw_a,expected_a,raw_b,expected_b):
    pair=verify_pair(raw_a,expected_a,raw_b,expected_b)
    return pair,project(pair,json.loads(raw_a),json.loads(raw_b))
