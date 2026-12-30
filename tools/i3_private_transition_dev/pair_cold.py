"""One matched pair: actual paid content contrast, not performance or science."""
import json
from copy import deepcopy
from .native_cold import verify_original,exact,need

TREATMENT={'mode'}
DELIVERY={'delivered_p','used_p','content_applied'}
TARGET='goto-boire:0,0'

def optional(r):return r['info']['dev_personal_transition'].get('optional')
def changed_if_visible(o):
    if o is None or o['status']!='MEASURED' or o['raw_paid_estimate'] is None:return False
    q=o['raw_paid_estimate']['probability'];p=o['baseline_p'];a=o['success_return'];b=o['failure_return']
    return q is not None and q!=p and a!=b and q*a+(1.-q)*b!=o['baseline_mixed_return']
def common_info(info):
    c=deepcopy(info);r=c['dev_personal_transition'];r.pop('mode')
    o=r.get('optional')
    if o is not None:
        need(o['consumed_mixed_return']==o['baseline_mixed_return'],'nonbaseline mix before first eligible contrast')
        for k in DELIVERY:o.pop(k)
    return c
def common_step(a,b,av,bv):
    need(exact({k:v for k,v in a.items() if k!='info'},{k:v for k,v in b.items() if k!='info'}) and exact(common_info(a['info']),common_info(b['info'])),'native trace differs before first content contrast')
    need(all(av[k]==bv[k] for k in ('pre_native_state_sha256','post_native_state_sha256','capture_sha256','private_state_sha256')) and exact(av['private_state'],bv['private_state']),'observer state differs before first content contrast')

def candidate_step(a,b,av,bv):
    oa,ob=optional(a),optional(b)
    need(changed_if_visible(oa) and changed_if_visible(ob),'one arm lacks paid contrast')
    common=lambda o:{k:v for k,v in o.items() if k not in DELIVERY|{'consumed_mixed_return'}}
    need(exact(common(oa),common(ob)),'paid query/branch inputs differ at first contrast')
    need(av['pre_native_state_sha256']==bv['pre_native_state_sha256'] and av['capture_sha256']==bv['capture_sha256'] and exact(av['private_state'],bv['private_state']) and av['private_state_sha256']==bv['private_state_sha256'],'pre-state/capture/private history differs')
    ra=a['info']['dev_personal_transition'];rb=b['info']['dev_personal_transition']
    need(exact({k:v for k,v in ra.items() if k not in ('mode','optional','total_work')},{k:v for k,v in rb.items() if k not in ('mode','optional','total_work')}),'base/store offer differs')
    q=oa['raw_paid_estimate']['probability'];p=oa['baseline_p']
    need(oa['status']==ob['status']=='MEASURED' and oa['source_entered'] is ob['source_entered'] is True and oa['raw_paid_estimate']['support']>=2 and oa['delivered_p']==oa['used_p']==q and oa['content_applied'] is True and ob['delivered_p'] is None and ob['used_p']==p and ob['content_applied'] is False,'paid visible/masked content not isolated')
    need(oa['consumed_mixed_return']!=oa['baseline_mixed_return'] and ob['consumed_mixed_return']==ob['baseline_mixed_return'],'actual consumed mix does not differ')
    sa=a['info']['observer']['score_witness'];sb=b['info']['observer']['score_witness']
    need([x['option'] for x in sa]==[x['option'] for x in sb] and sum(x['option']==TARGET for x in sa)==1,'paid score roster differs')
    for x,y in zip(sa,sb):
        if x['option']!=TARGET:need(exact(x,y),'non-target score changed at first content contrast')
        else:
            need(exact({k:v for k,v in x.items() if k not in ('base_return','total_score')},{k:v for k,v in y.items() if k not in ('base_return','total_score')}) and x['base_return']==oa['consumed_mixed_return'] and y['base_return']==ob['consumed_mixed_return'],'target addends/branch use differ')
    return {'tick':a['t'],'prior_p':p,'paid_q':q,'paid_support':oa['raw_paid_estimate']['support'],'baseline_return':oa['baseline_mixed_return'],'visible_return':oa['consumed_mixed_return'],'masked_return':ob['consumed_mixed_return'],'matched_pre_state':True,'matched_query_work':True,'non_target_scores_equal_at_first_use':True,'action_visible':a['action'],'action_masked':b['action'],'downstream_parity':'NOT_REQUIRED_AFTER_FIRST_APPLICATION'}

def verify_pair(raw_a,expected_a,raw_b,expected_b):
    ca=verify_original(raw_a,expected_a);cb=verify_original(raw_b,expected_b)
    need(ca['mode']=='visible' and cb['mode']=='masked','arm order')
    ea=expected_a['review'];eb=expected_b['review']
    need(ea['arm_index']!=eb['arm_index'] and exact({k:v for k,v in ea.items() if k not in ('arm_index','policy')},{k:v for k,v in eb.items() if k not in ('arm_index','policy')}),'not one prospective matched seed pair')
    a=json.loads(raw_a);b=json.loads(raw_b);ta=a['trace'];tb=b['trace'];av=a['private_transition_settlement']['rows'];bv=b['private_transition_settlement']['rows']
    prefix=0;event=None
    for x,y,v,w in zip(ta,tb,av,bv):
        if changed_if_visible(optional(x)) or changed_if_visible(optional(y)):
            event=candidate_step(x,y,v,w);break
        common_step(x,y,v,w);prefix+=1
    if event is None:
        need(len(ta)==len(tb) and a['terminal']==b['terminal'],'unexplained terminal divergence without paid contrast')
    return {'status':'DEV_FIRST_PAID_CONTENT_CONTRAST_WITNESSED' if event is not None else 'DEV_NO_PAID_CONTENT_CONTRAST_COVERAGE',
            'identical_precontrast_steps':prefix,'first_contrast':event,'visible_steps':len(ta),'masked_steps':len(tb),'visible_native_head':ca['native_head'],'masked_native_head':cb['native_head'],'scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED','scope':'PAID_CONTENT_USE_ENGINEERING_NOT_PERFORMANCE_OR_CAUSAL_GAIN'}
