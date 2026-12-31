"""Detached current-plan resource arrival witness, internal DEV only.

No world schedule, future state, extra perception, random draw, computation
or motor action is used. It reads a route already constructed and funded by
the masked policy, and binds its physical move count to the settled occurrence.
A cold, separate reader may later label an exogenous future stock bit. This
is a planned offset, not proof of actual travel, survival or a future visit.
"""
import json,re,math
from hashlib import sha256
H64=re.compile('[a-f0-9]{64}\\Z')
SCHEMA='i3-internal-dev-origin-arrival-witness/v1'
SCOPE='EXTERNAL_FUNDED_PLAN_OFFSET_ONLY_NOT_FUTURE_INPUT_OR_ACTUAL_VISIT'
TARGET='goto-boire:0,0'
DISPOSITIONS={'MEASURED','DECLINED_WHILE_AFFORDABLE','MEASUREMENT_UNAFFORDABLE','EVALUATION_UNFUNDED'}
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def digest(v):return sha256(canonical(v)).hexdigest()
def need(x,msg):
    if not x:raise ValueError(msg)
def hx(x):return type(x) is str and H64.fullmatch(x) is not None
def check_context(c):
    need(type(c) is dict and set(c)=={'manifest_id','admission_receipt_sha256','world_sha256','origin_world','horizon'} and all(hx(c[k]) for k in ('manifest_id','admission_receipt_sha256','world_sha256')),'arrival context')
    need(type(c['origin_world']) in (tuple,list) and len(c['origin_world'])==2 and all(type(v) is int for v in c['origin_world']) and type(c['horizon']) is int and 1<=c['horizon']<=64,'arrival origin/horizon')
    return c|{'origin_world':list(c['origin_world'])}
def check_primitive(row,c,t):
    keys={'t','capture_sha256','pre_native_state_sha256','info_sha256','origin_world','status','disposition','travel_moves','arrival_tick','reason'}
    need(type(row) is dict and set(row)==keys and type(t) is int and 1<=t<=c['horizon'] and type(row['t']) is int and row['t']==t and all(hx(row[k]) for k in ('capture_sha256','pre_native_state_sha256','info_sha256')) and row['origin_world']==c['origin_world'],'arrival occurrence')
    status=row['status'];d=row['disposition']
    if status=='FUNDED_TARGET_PLAN_OFFSET':
        need(d in DISPOSITIONS and type(row['travel_moves']) is int and 1<=row['travel_moves']<=4096 and type(row['arrival_tick']) is int and row['arrival_tick']==t+row['travel_moves'] and row['reason'] is None,'arrival offset')
    elif status=='NO_OPTIONAL_OFFER':
        need(d is None and row['travel_moves'] is None and row['arrival_tick'] is None and row['reason'] is None,'absent offer')
    else:
        need(status=='UNAVAILABLE' and (d is None or d in DISPOSITIONS) and row['travel_moves'] is None and row['arrival_tick'] is None and row['reason'] in ('PRIVATE_RECEIPT_INVALID','TARGET_PLAN_MISSING','TARGET_PLAN_INVALID','TARGET_SCORE_MISSING','OBSERVER_READ_FAILURE'),'unavailable offset')
def capture_after_decision(mind,info,context,t,pre):
    c=check_context(context);need(type(t) is int and 1<=t<=c['horizon'] and type(pre) is dict and all(hx(pre.get(k)) for k in ('capture_sha256','pre_native_state_sha256')) and type(info) is dict,'arrival predecision binding')
    row={'t':t,'capture_sha256':pre['capture_sha256'],'pre_native_state_sha256':pre['pre_native_state_sha256'],'info_sha256':digest(info),'origin_world':c['origin_world'],
         'status':'UNAVAILABLE','disposition':None,'travel_moves':None,'arrival_tick':None,'reason':'OBSERVER_READ_FAILURE'}
    try:
        private=info['dev_personal_transition'];o=private.get('optional')
        if private['mode']!='masked':
            row['reason']='PRIVATE_RECEIPT_INVALID';return row
        if o is None:
            if private['target']=='BRANCH_MIX_WITH_OPTIONAL_DISPOSITION':
                row['reason']='PRIVATE_RECEIPT_INVALID';return row
            row.update(status='NO_OPTIONAL_OFFER',reason=None);return row
        if private['refresh']!='PAID' or private['target']!='BRANCH_MIX_WITH_OPTIONAL_DISPOSITION' or o['status'] not in DISPOSITIONS or o['content_applied'] is not False or o['delivered_p'] is not None or o['used_p']!=o['baseline_p']:
            row['reason']='PRIVATE_RECEIPT_INVALID';return row
        row['disposition']=o['status']
        if type(o['source_entered']) is not bool or (o['source_entered'] is True)!=(o['status']=='MEASURED') or (o['raw_paid_estimate'] is not None)!=(o['status']=='MEASURED'):
            row['reason']='PRIVATE_RECEIPT_INVALID';return row
        # The existing target score must have been paid, not only offered.
        if len([v for v in info['observer']['score_witness'] if v['option']==TARGET])!=1:
            row['reason']='TARGET_SCORE_MISSING';return row
        presence=getattr(mind,'_presence',None)
        if type(presence) is not dict or TARGET not in presence:
            row['reason']='TARGET_PLAN_MISSING';return row
        pair=presence[TARGET]
        if type(pair) is not tuple or len(pair)!=2:
            row['reason']='TARGET_PLAN_INVALID';return row
        p,travel=pair
        if type(p) not in (int,float) or not math.isfinite(p) or p!=o['baseline_p'] or type(travel) is not list or not 1<=len(travel)<=4096 or any(type(a) is not tuple or a!=('se_deplacer',) for a in travel):
            row['reason']='TARGET_PLAN_INVALID';return row
        n=len(travel);row.update(status='FUNDED_TARGET_PLAN_OFFSET',travel_moves=n,arrival_tick=t+n,reason=None)
        return row
    except Exception:
        row.update(status='UNAVAILABLE',travel_moves=None,arrival_tick=None,reason='OBSERVER_READ_FAILURE');return row
def settle(c,previous,primitive,native_row,t):
    c=check_context(c);check_primitive(primitive,c,t)
    need(hx(previous) and type(native_row) is dict and type(native_row['t']) is int and native_row['t']==t and all(hx(native_row[k]) for k in ('head','native_step_head','post_native_state_sha256')) and all(native_row[k]==primitive[k] for k in ('capture_sha256','pre_native_state_sha256','info_sha256')),'arrival/private/native binding')
    item={'previous':previous,'context_sha256':digest(c),'private_settlement_head':native_row['head'],'native_step_head':native_row['native_step_head'],'post_native_state_sha256':native_row['post_native_state_sha256'],'primitive':primitive}
    return item|{'head':digest(item)}
class DetachedArrivalObserver:
    def __init__(self,context):
        self.context=check_context(context);self.head=digest(self.context);self.rows=[];self.pending=None;self.failure=None
    def after_decision(self,mind,info,t,pre):
        if self.failure:return
        if self.pending is not None or t!=len(self.rows)+1:self.failure='OBSERVER_DECISION_CHRONOLOGY';self.pending=None;return
        try:self.pending=capture_after_decision(mind,info,self.context,t,pre)
        except Exception:self.failure='OBSERVER_DECISION_BINDING_INVALID'
    def after(self,native_row,t):
        if self.failure:return
        if self.pending is None:self.failure='OBSERVER_MISSING_DECISION';return
        try:
            row=settle(self.context,self.head,self.pending,native_row,t);self.rows.append(row);self.head=row['head']
        except Exception:self.failure='OBSERVER_SETTLEMENT_BINDING_INVALID'
        finally:self.pending=None
    def finish(self,native_terminal_head,terminal,steps_lived):
        if self.pending is not None or len(self.rows)!=steps_lived or not hx(native_terminal_head) or terminal not in ('dead','censored'):self.failure=self.failure or 'OBSERVER_TERMINAL_INCOMPLETE'
        base={'schema':SCHEMA,'scope':SCOPE,'context':self.context,'rows':self.rows,'scientific_verdict':'NOT_ISSUED'}
        if self.failure:return base|{'status':'INCOMPLETE_OBSERVER_WITNESS','failure':self.failure}
        head=digest({'previous':self.head,'context_sha256':digest(self.context),'native_terminal_head':native_terminal_head,'steps_lived':steps_lived,'terminal':terminal})
        return base|{'status':'COMPLETE_OBSERVER_WITNESS','head':head}
def cold_verify(witness,external,settled_rows,native_terminal_head,terminal,steps_lived):
    c=check_context(external)
    need(type(witness) is dict and set(witness)=={'schema','scope','context','rows','head','status','scientific_verdict'} and witness['schema']==SCHEMA and witness['scope']==SCOPE and witness['context']==c and witness['scientific_verdict']=='NOT_ISSUED' and witness['status']=='COMPLETE_OBSERVER_WITNESS' and type(steps_lived) is int and 0<=steps_lived<=c['horizon'] and terminal in ('dead','censored') and len(witness['rows'])==len(settled_rows)==steps_lived,'arrival chain context')
    head=digest(c);counts={'FUNDED_TARGET_PLAN_OFFSET':0,'NO_OPTIONAL_OFFER':0,'UNAVAILABLE':0}
    for t,(r,native) in enumerate(zip(witness['rows'],settled_rows),1):
        wanted=settle(c,head,r['primitive'],native,t);need(canonical(r)==canonical(wanted),'arrival chain/occurrence differs')
        head=r['head'];counts[r['primitive']['status']]+=1
    want=digest({'previous':head,'context_sha256':digest(c),'native_terminal_head':native_terminal_head,'steps_lived':steps_lived,'terminal':terminal})
    need(hx(native_terminal_head) and witness['head']==want,'arrival terminal seal')
    return {'status':'COMPLETE_ARRIVAL_CHAIN_VERIFIED','counts':counts,'steps_lived':steps_lived,'scope':SCOPE,'scientific_verdict':'NOT_ISSUED'}
