"""Draft external truth witness, not integrated in native runtime.

Observe only the actual origin's predecision wet/dry bit, retain a detached
primitive, and commit after the existing native/private settlement. Never send
truth to Mind, never call another capture, decision, simulation, or random
draw. Incomplete observation is explicit and not a prediction label.
"""
from hashlib import sha256
import json,re
H64=re.compile('[a-f0-9]{64}\\Z')
SCHEMA='i3-internal-dev-origin-truth-witness/v1'
SCOPE='EXTERNAL_OBSERVER_ONLY_NOT_POLICY_INPUT_NOT_INDEPENDENT_WORLD_REPLAY'

def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def digest(x):return sha256(canonical(x)).hexdigest()
def hx(x):return type(x) is str and H64.fullmatch(x) is not None
def coord(x):return type(x) in (tuple,list) and len(x)==2 and all(type(v) is int for v in x)
def need(x,msg):
    if not x:raise ValueError(msg)

def check_context(c):
    need(type(c) is dict and set(c)=={'manifest_id','admission_receipt_sha256','world_sha256','origin_world'}
         and all(hx(c[k]) for k in ('manifest_id','admission_receipt_sha256','world_sha256'))
         and coord(c['origin_world']),'truth context shape')
    return {'manifest_id':c['manifest_id'],'admission_receipt_sha256':c['admission_receipt_sha256'],
            'world_sha256':c['world_sha256'],'origin_world':list(c['origin_world'])}

def capture_predecision(world,context,t,pre):
    """No World/Mind mutation. Return detached primitive only, or explicit unavailable."""
    c=check_context(context)
    need(type(t) is int and t>0 and type(pre) is dict and all(hx(pre.get(k)) for k in ('pre_native_state_sha256','capture_sha256')),
         'truth predecision binding')
    row={'t':t,'world_tick_before':t-1,'origin_world':c['origin_world'].copy(),
         'capture_sha256':pre['capture_sha256'],'pre_native_state_sha256':pre['pre_native_state_sha256'],
         'status':'UNAVAILABLE','origin_wet':None,'reason':None}
    try:
        # Only actual mutable World state, not the initial WorldSpec's stock.
        if type(world.t) is not int or world.t!=t-1:
            row['reason']='WORLD_TICK_MISMATCH';return row
        actual_origin=world.spec.spawn
        if not coord(actual_origin) or list(actual_origin)!=c['origin_world']:
            row['reason']='ORIGIN_IDENTITY_MISMATCH';return row
        water=world.water
        if type(water) is not dict or tuple(actual_origin) not in water:
            row['reason']='ORIGIN_SOURCE_ABSENT';return row
        stock=water[tuple(actual_origin)].stock
        if stock is not None and (type(stock) is not int or stock<0):
            row['reason']='INVALID_ACTUAL_STOCK';return row
        row.update(status='OBSERVED_PREDECISION_WORLD_BIT',origin_wet=(stock is None or stock>0),reason=None)
        return row
    except Exception:
        row['reason']='OBSERVER_READ_FAILURE'
        return row

def check_primitive(row,c,t):
    need(type(row) is dict and set(row)=={'t','world_tick_before','origin_world','capture_sha256','pre_native_state_sha256','status','origin_wet','reason'}
         and type(row['t']) is int and row['t']==t and type(row['world_tick_before']) is int and row['world_tick_before']==t-1
         and row['origin_world']==c['origin_world'] and hx(row['capture_sha256']) and hx(row['pre_native_state_sha256']),'truth primitive context')
    if row['status']=='OBSERVED_PREDECISION_WORLD_BIT':
        need(type(row['origin_wet']) is bool and row['reason'] is None,'invalid observed bit')
    else:
        need(row['status']=='UNAVAILABLE' and row['origin_wet'] is None and row['reason'] in
             ('WORLD_TICK_MISMATCH','ORIGIN_IDENTITY_MISMATCH','ORIGIN_SOURCE_ABSENT','INVALID_ACTUAL_STOCK','OBSERVER_READ_FAILURE'),'invalid unavailable truth')

def settle_primitive(c,previous,primitive,native_row,t):
    c=check_context(c);check_primitive(primitive,c,t)
    need(hx(previous) and type(native_row) is dict and type(native_row['t']) is int and native_row['t']==t and hx(native_row['head']) and hx(native_row['native_step_head'])
         and native_row['capture_sha256']==primitive['capture_sha256'] and native_row['pre_native_state_sha256']==primitive['pre_native_state_sha256']
         and hx(native_row['post_native_state_sha256']) and hx(native_row['info_sha256']),'truth/settled native occurrence mismatch')
    p={'previous':previous,'context_sha256':digest(c),'private_settlement_head':native_row['head'],
       'native_step_head':native_row['native_step_head'],'post_native_state_sha256':native_row['post_native_state_sha256'],
       'info_sha256':native_row['info_sha256'],'primitive':primitive}
    return p|{'head':digest(p)}

class DetachedTruthObserver:
    """A malformed/missing observer witness is not a native decision failure."""
    def __init__(self,context):
        self.context=check_context(context);self.head=digest(self.context);self.rows=[];self.pending=None;self.failure=None
    def before(self,world,t,pre):
        if self.failure:return
        if self.pending is not None or t!=len(self.rows)+1:
            self.failure='OBSERVER_PRE_CHRONOLOGY';self.pending=None;return
        try:self.pending=capture_predecision(world,self.context,t,pre)
        except Exception:self.failure='OBSERVER_PRE_BINDING_INVALID';self.pending=None
    def after(self,native_row,t):
        if self.failure:return
        if self.pending is None:
            self.failure='OBSERVER_MISSING_PRE';return
        try:
            row=settle_primitive(self.context,self.head,self.pending,native_row,t)
            self.rows.append(row);self.head=row['head']
        except Exception:self.failure='OBSERVER_SETTLEMENT_BINDING_INVALID'
        finally:self.pending=None
    def finish(self,native_terminal_head,terminal,steps_lived):
        if self.pending is not None or len(self.rows)!=steps_lived or not hx(native_terminal_head) or terminal not in ('dead','censored'):
            self.failure=self.failure or 'OBSERVER_TERMINAL_INCOMPLETE'
        if self.failure:
            return {'schema':SCHEMA,'scope':SCOPE,'context':self.context,'rows':self.rows,'status':'INCOMPLETE_OBSERVER_WITNESS',
                    'failure':self.failure,'scientific_verdict':'NOT_ISSUED'}
        head=digest({'previous':self.head,'context_sha256':digest(self.context),'native_terminal_head':native_terminal_head,
                     'steps_lived':steps_lived,'terminal':terminal})
        return {'schema':SCHEMA,'scope':SCOPE,'context':self.context,'rows':self.rows,'head':head,
                'status':'COMPLETE_OBSERVER_WITNESS','scientific_verdict':'NOT_ISSUED'}

def cold_verify(witness,external,settled_rows,native_terminal_head,terminal,steps_lived):
    c=check_context(external)
    need(type(witness) is dict and set(witness)=={'schema','scope','context','rows','head','status','scientific_verdict'}
         and witness['schema']==SCHEMA and witness['scope']==SCOPE and witness['context']==c and witness['scientific_verdict']=='NOT_ISSUED',
         'truth context differs')
    need(witness['status']=='COMPLETE_OBSERVER_WITNESS' and type(steps_lived) is int and steps_lived>=0
         and hx(native_terminal_head) and terminal in ('dead','censored') and len(witness['rows'])==len(settled_rows)==steps_lived,
         'incomplete external truth cannot support scoring')
    head=digest(c);available=0
    for t,(r,native) in enumerate(zip(witness['rows'],settled_rows),1):
        wanted=settle_primitive(c,head,r['primitive'],native,t)
        need(canonical(r)==canonical(wanted),'truth chain or occurrence differs')
        head=r['head'];available+=r['primitive']['status']=='OBSERVED_PREDECISION_WORLD_BIT'
    want=digest({'previous':head,'context_sha256':digest(c),'native_terminal_head':native_terminal_head,
                 'steps_lived':steps_lived,'terminal':terminal})
    need(witness['head']==want,'truth terminal seal differs')
    return {'status':'COMPLETE_OBSERVER_CHAIN_VERIFIED','settled_ticks':steps_lived,'available_truth_bits':available,
            'unavailable_truth_bits':steps_lived-available,'world_truth_semantics':'SOURCE_PINNED_ACTUAL_WORLD_OBSERVER_NOT_INDEPENDENT_REPLAY',
            'scientific_verdict':'NOT_ISSUED'}
