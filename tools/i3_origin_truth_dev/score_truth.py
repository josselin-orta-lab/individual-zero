"""Draft descriptive same-tick paid-belief comparison, outside the motor loop."""
import math
from i3.runtime.personal_transition_truth_observer import cold_verify,digest,need

MIN_SUPPORT=2
# Structural pseudo-weight equal to the existing minimum support. This is
# an arithmetic shrinkage heuristic, not a posterior or independence claim.
REFERENCE_WEIGHT=MIN_SUPPORT

def probability(x):return type(x) in (int,float) and math.isfinite(x) and 0<=x<=1

def supported_estimate(o,m):
    need(m['origin_visible'] is False,'paid historical query must be nonvisible')
    need(o['content_applied'] is False and o['delivered_p'] is None and probability(o['baseline_p']) and o['used_p']==o['baseline_p'],'masked content entered policy')
    q=o['raw_paid_estimate'];need(type(q) is dict and q['slots_inspected']==8,'raw bounded measurement')
    n,w=q['support'],q['wet']
    need(type(n) is int and type(w) is int and 0<=w<=n<=8 and type(q['paid_epoch_gap']) is int and q['paid_epoch_gap']>0 and type(q['previous_bit']) is bool,'paid count semantics')
    if n<MIN_SUPPORT:
        need(q['probability'] is None,'insufficient support must not fabricate p')
        return None
    empirical=q['probability'];p=o['baseline_p']
    need(probability(empirical) and empirical==w/n,'empirical paid probability differs')
    shrink=(w+REFERENCE_WEIGHT*p)/(n+REFERENCE_WEIGHT)
    need(probability(shrink),'arithmetic shrink out of bounds')
    return {'baseline_p':p,'empirical_q':empirical,'support_shrunk_q':shrink,'support':n,'wet':w,'paid_epoch_gap':q['paid_epoch_gap']}

def score_life(*,witness,external,settled_rows,trace,native_terminal_head,terminal,steps_lived):
    audit=cold_verify(witness,external,settled_rows,native_terminal_head,terminal,steps_lived)
    need(len(trace)==steps_lived,'native trace length differs')
    counts={k:0 for k in ('settled_ticks','no_optional_offer','optional_not_measured','measured_insufficient_support','supported_missing_truth','supported_labeled')}
    sums={k:0. for k in ('baseline_p','empirical_q','support_shrunk_q')};rows=[]
    for t,(r,s,wr) in enumerate(zip(trace,settled_rows,witness['rows']),1):
        need(r['t']==t and s['t']==t and digest(r['info'])==s['info_sha256'],'native trace/settlement mismatch')
        info=r['info']['dev_personal_transition'];need(info['mode']=='masked','truth scorer excludes visible intervention')
        counts['settled_ticks']+=1
        o=info.get('optional')
        if o is None:counts['no_optional_offer']+=1;continue
        need(info['target']=='BRANCH_MIX_WITH_OPTIONAL_DISPOSITION','optional target differs')
        if o['status']!='MEASURED':
            need(o['raw_paid_estimate'] is None and o['source_entered'] is False,'unmeasured content claims label')
            counts['optional_not_measured']+=1;continue
        need(o['source_entered'] is True and info['refresh']=='PAID','unpaid content label')
        q=supported_estimate(o,info['memory'])
        if q is None:counts['measured_insufficient_support']+=1;continue
        truth=wr['primitive']
        if truth['status']=='UNAVAILABLE':counts['supported_missing_truth']+=1;continue
        y=int(truth['origin_wet']);errors={k:(q[k]-y)**2 for k in sums}
        counts['supported_labeled']+=1
        for k,v in errors.items():sums[k]+=v
        rows.append({'t':t,'private_settlement_head':s['head'],'truth_head':wr['head'],'external_same_tick_origin_bit':truth['origin_wet'],
                     **q,'squared_errors':errors})
    need(sum(counts[k] for k in counts if k!='settled_ticks')==counts['settled_ticks'],'opportunity denominator mismatch')
    n=counts['supported_labeled']
    return {'schema':'i3-internal-dev-paid-truth-descriptive/v1','scope':'MASKED_PAID_OPPORTUNITIES_ONLY_NOT_INDEPENDENT_SAMPLE_OR_POLICY_GAIN',
            'observer_audit':audit,'counts':counts,'squared_error_sums':sums,
            'mean_squared_error_on_same_labeled_rows':{k:v/n for k,v in sums.items()} if n else None,
            'reference_weight':REFERENCE_WEIGHT,'rows':rows,'scientific_verdict':'NOT_ISSUED'}
