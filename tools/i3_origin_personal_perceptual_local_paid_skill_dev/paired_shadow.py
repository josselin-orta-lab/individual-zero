"""Prospective paired shadow adapter draft; synthetic tests only.

Read private receipt chain then lock shadow probabilities in chronology,
before accepting external label rows. Must separately authenticate the
source, complete native cold pair, receipt and inventory in future use.
"""
from fractions import Fraction as F
from tools.i3_local_skill_dev_fixture  import shadow_skill_comparison as S
from i3.runtime.personal_perceptual_feedback_native_cold import cold_verify
from tools.i3_local_skill_dev_fixture.settled_skill import need

def replay(witness,context,trace,heads,terminal_head,terminal,steps):
    proof=cold_verify(witness,context,trace,heads,terminal_head,terminal,steps)
    need(proof['status']=='COMPLETE_PERCEPTUAL_FEEDBACK_NATIVE_WITNESS_REDUCED','private supplied cold proof')
    s=S.Shadow();regs={};outcomes={};dupes=0
    for t,(r,x) in enumerate(zip(trace,witness['rows']),1):
        q=r['info']['dev_personal_perceptual_feedback']
        s,v=S.step(s,t,q['feedback'],q['storage'],q['query'],q['refresh'],q['total_work'],x['relative_position'])
        for z in v['outcomes']:
            token=z['token'];need(token in regs and token not in outcomes,'settlement identity')
            outcomes[token]=z
        z=v['registration']
        if z is None:
            dupes+=int(v['native_fixture']['registration']=='DUPLICATE_TARGET_IGNORED_EARLIEST_SELECTED')
        else:
            token=z['token'];raw=q['query']['raw_receipt']
            source=t-raw['elapsed_gap'];arrival=t+raw['planned_moves'];target=arrival-1
            need(token not in regs and z['issue']==t and z['target']==target and 1<=source<t<target,'exact registered opportunity')
            regs[token]=z|{'source':source,'arrival_target':arrival,'gap':target-source,'support':raw['support']}
    pending={p.token for p in s.pending};need(set(regs)==set(outcomes)|pending and not set(outcomes)&pending and len(regs)+dupes==proof['feedback_registered'],'selected registration conservation')
    selected=[]
    for token,z in regs.items():
        w=outcomes.get(token);personal=None
        if w is not None and w['status']=='PERSONAL_PAID_TARGET_SETTLED':
            need(type(w['actual_paid_bit']) is bool,'personal Boolean settlement');personal=w['actual_paid_bit']
        selected.append(z|{'personal_status':'TERMINAL_PENDING_NO_PERSONAL_SCORE' if w is None else w['status'],'personal_bit':personal})
    return {'scope':'PROSPECTIVE_DETACHED_PRIVATE_REPLAY_FIXTURE_NO_NATIVE_AUTHENTICATION_OR_ACTIVATION','registered':proof['feedback_registered'],'duplicates':dupes,'selected':selected,'selected_pending':len(pending)}

def attach_external(private,external_rows,horizon):
    need(type(horizon) is int and horizon>=1 and type(external_rows) is list,'exact external roster')
    need(private['scope']=='PROSPECTIVE_DETACHED_PRIVATE_REPLAY_FIXTURE_NO_NATIVE_AUTHENTICATION_OR_ACTIVATION','private replay scope')
    ext={}
    for e in external_rows:
        need(type(e) is dict and type(e['t']) is int and e['t'] not in ext,'unique external issue')
        ext[e['t']]=e
    out=[]
    for r in private['selected']:
        e=ext.get(r['issue']);bit=None
        if r['target']<=horizon:
            need(e is not None and e['perceptual_target']==r['target'] and e['perceptual_gap']==r['gap'] and e['arrival_target']==r['arrival_target'] and e['support']==r['support'] and r['issue']-e['elapsed_gap']==r['source'],'same external occurrence')
            bit=e['actual_future_bit'];need(bit is None or type(bit) is bool,'typed actual label')
            need(F(e['wet']+1,e['support']+2)==F(r['native_probability']),'native forecast identity')
            # External actual may be unavailable; no substitution.
        else:need(e is None,'unexpected beyond-horizon actual label')
        out.append(r|{'external_bit':bit})
    return out
