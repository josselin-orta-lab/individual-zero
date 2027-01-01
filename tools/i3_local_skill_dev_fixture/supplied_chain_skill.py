"""Outer synthetic cold-chain adapter; separates proof from chronological use.

The native cold witness checks supplied physical/decision receipts against
supplied external context and heads; it does not authenticate a real run.
The local skill estimator receives one tick's validated private receipts
only, no future rows, truth witness, world phase, or motor influence.
"""
from i3.runtime.personal_perceptual_feedback_native_cold import cold_verify
from .supplied_skill_adapter import Adapter,advance
from .settled_skill import need

def verify_supplied_chain(witness,context,trace,heads,terminal_head,terminal,steps):
    proof=cold_verify(witness,context,trace,heads,terminal_head,terminal,steps)
    need(proof['status']=='COMPLETE_PERCEPTUAL_FEEDBACK_NATIVE_WITNESS_REDUCED' and proof['settled_ticks']==steps,'exact supplied chain proof')
    s=Adapter();out=[]
    for t,(r,x) in enumerate(zip(trace,witness['rows']),1):
        q=r['info']['dev_personal_perceptual_feedback']
        s,v=advance(s,t,q['feedback'],q['storage'],q['query'],q['refresh'],q['total_work'],x['relative_position'])
        out.append(v)
    need(len(out)==steps and sum(x['native_settled_count'] for x in out)==proof['feedback_settled'],'settlement denominator')
    selected=sum(x['registration']=='EARLIEST_PAID_TARGET_SELECTED' for x in out)
    duplicates=sum(x['registration']=='DUPLICATE_TARGET_IGNORED_EARLIEST_SELECTED' for x in out)
    settled=sum(x['selected_settlement']=='SELECTED_PERSONAL_PAID_TARGET_SETTLED' for x in out)
    missing=sum(x['selected_settlement'].startswith('SELECTED_TARGET_DUE_NO_PERSONAL_SCORE:') for x in out)
    need(selected+duplicates==proof['feedback_registered'] and selected==settled+missing+len(s.local.pending) and settled<=proof['feedback_distinct_paid_target_captures'],'selected occurrence conservation')
    return {'scope':'SUPPLIED_CHAIN_FIXTURE_ONLY_NO_NATIVE_AUTHENTICATION_OR_ACTIVATION','scientific_verdict':'NOT_ISSUED','native_supplied_receipts':proof,'selected_paid_registers':selected,'duplicate_targets_ignored':duplicates,'selected_settled_distinct_targets':settled,'selected_due_without_score':missing,'selected_terminal_pending_tokens':[p.token for p in s.local.pending],'rows':out}
