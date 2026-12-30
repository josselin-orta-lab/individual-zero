"""Build only a synthetic format fixture from the existing direct-method test.

The first five captures are deliberately synthetic, not an actual trajectory.
Only the final decision is settled in a separate synthetic World. No native
life or scientific allocation. The state snapshot is observer-only and is
never provided to decide or to learning.
"""
from dataclasses import asdict
from i3.modules.body import CognitiveBudget,CognitiveWork,BodyLaws,cognitive_cost
from i3.modules.world import World,WorldSpec
from tools.i3_optional_acquisition_dev.native_transition_consumer_fixture import make,capture
from tools.i3_optional_acquisition_dev.verify_settlement_chain import SCOPE,digest,native_step,private_step,CHANNELS,PRICE

def snapshot(m):
    return {'epoch':m._personal_epoch,'stamp':list(m._origin_stamp) if m._origin_stamp is not None else None,'slots':[list(x) for x in m._transition_slots],'cursor':m._transition_cursor}
def settlement_fixture(mode):
    laws=BodyLaws();start=list(capture(False)['body']);manifest={'schema':'i3-life-manifest/v2','protocol':'SYNTHETIC_DEV_SETTLEMENT_FORMAT_ONLY','experimental_policy':{'mode':mode,'name':'UNREGISTERED_DEV_FIXTURE'},'horizon':6,'world':{'body':start,'laws':laws.as_dict()}}
    ctx={'allocation_sha256':'1'*64,'marker_commit':'2'*40,'arm_index':0 if mode=='visible' else 1,'mode':mode,'manifest_id':digest(manifest)}
    native=ctx['manifest_id'];ctxsha=digest(ctx);priv=ctxsha;m=make(mode);rows=[];total={k:{p:0. for p in PRICE} for k in CHANNELS}
    for t,bit in enumerate((False,True,False,True,False,None),1):
        if bit is not None:m.pos=(0,0);cap=capture(bit);world=None
        else:world=World(WorldSpec('synthetic-transition-decision-settlement',5,3,(2,1),tuple(start)));m.pos=(2,0);cap=world.capture()
        b=CognitiveBudget(cap['body'],laws);action,param,w,info=m.decide(cap,b);work=asdict(w);e,v=cognitive_cost(laws,w)
        debit={k:{'requested':n,'paid':n,'unpaid':0.} for k,n in zip(CHANNELS,(e,v))}
        # No physical settlement is claimed for the mock capture prefix.
        observed=None;physical=start[:];pos=[0,0];dead=[]
        if world is not None:
            outcome=world.step(action,param,w);observed=outcome['cognitive_accounting'];debit=observed;physical=list(outcome['body']);pos=list(world.pos);dead=list(world.dead)
        zero={k:{j:0. for j in PRICE} for k in CHANNELS}
        phases={'decision':{'work':work,'accounting':debit,'body_before':list(b.body),'body_after_debit':list(b.remaining)},'learning':{'work':asdict(CognitiveWork()),'accounting':zero,'body_before':physical,'body_after_debit':physical}}
        record={'t':t,'action':action,'param':param,'option':info['option'],'body':physical,'pos':pos,'dead':dead}
        accum={k:{j:debit[k][j]+zero[k][j] for j in PRICE} for k in CHANNELS}
        for k in CHANNELS:
            for j in PRICE:total[k][j]+=accum[k][j]
        state=snapshot(m);native=native_step(native,record,work,accum,phases);priv=private_step(priv,ctxsha,t,native,info,state,observed)
        rows.append({'record':record,'work':work,'accounting':accum,'funding_phases':phases,'info':info,'private_state':state,'native_step_head':native,'private_step_head':priv,'observed_world_accounting':observed})
    terminal='dead' if rows[-1]['record']['dead'] else 'censored';acct={'schema':'SYNTHETIC_FORMAT_ONLY','totals':total};native=digest({'previous':native,'terminal':terminal,'accounting':acct});priv=digest({'previous':priv,'context_sha256':ctxsha,'native_terminal_head':native,'steps_lived':len(rows),'terminal':terminal})
    return {'schema':'i3-dev-private-settlement-chain-fixture/v1','scope':SCOPE,'context':ctx,'manifest':manifest,'steps':rows,'native_terminal':terminal,'native_accounting':acct,'native_head':native,'private_head':priv,'steps_lived':len(rows),'scientific_verdict':'NOT_ISSUED'}
