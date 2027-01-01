"""Predefined ancillary analysis of the masked paid-feedback cohort.
Cross-tab registration, paid target opportunity, settlement and missing cause
from sealed cold rows; no causal claim or new gate.
"""
import collections,hashlib,json,pathlib,sys
def need(x,msg):
    if not x:raise ValueError(msg)
def h(x):return hashlib.sha256(x).hexdigest()
def phase(t):return 1 if t<=12 else 2 if t<=30 else 3
def primary(z):
    s,t=z['source_paid_capture'],z['target_capture']
    return z['defined_forecast'] and z['gap']==2 and s>=13 and t>=13 and t<=48 and phase(s)==phase(t)
def classify(z):
    need(type(z['defined_forecast']) is bool and type(z['issue_tick']) is int and z['source_paid_capture']<z['issue_tick']<z['arrival_target'] and type(z['supported_marginal']) is bool and type(z['eligible_geometry']) is bool and z['defined_forecast']==(z['supported_marginal'] and z['eligible_geometry']),'chronology/support')
    if not z['supported_marginal']:return 'UNDEFINED_SUPPORT'
    if not z['eligible_geometry']:
        need(z['target_capture'] is None and z['disposition']=='NOT_REGISTERED' and z['squared_error'] is None,'invalid geometry registered');return 'SUPPORTED_GEOMETRY_INELIGIBLE'
    need(type(z['target_capture']) is int and z['issue_tick']<z['target_capture']==z['arrival_target']-1,'nominal target')
    reg=z['registration_status']=='PERCEPTUAL_DEBT_STORED_MASKED'
    opp=z['target_storage_status']=='STAMP_STORED'
    disp=z['disposition']
    if not reg:
        need(disp=='NOT_REGISTERED' and z['squared_error'] is None,'unregistered settlement')
        return 'NO_REGISTRATION_WITH_PAID_TARGET' if opp else 'NO_REGISTRATION_WITHOUT_PAID_TARGET'
    if disp=='SETTLED_PERSONAL_PAID_CAPTURE':
        need(opp and z['target_process_status']=='DEBT_PROCESSED_MASKED' and z['squared_error'] is not None,'settled without paid capture')
        return 'SETTLED_PAID_PERSONAL'
    need(z['squared_error'] is None,'unsettled scored')
    if disp not in ('DUE_WITHOUT_PAID_CAPTURE','EXPIRED_WITHOUT_PERSONAL_WITNESS','TERMINAL_PENDING_NO_PERSONAL_SCORE'):raise ValueError('unknown disposition')
    if disp=='DUE_WITHOUT_PAID_CAPTURE':need(not opp,'due missing despite paid stamp')
    if z['target_storage_status']=='BEYOND_NATIVE_TERMINAL':return 'REGISTERED_TARGET_BEYOND_NATIVE_TERMINAL'
    return ('REGISTERED_UNSETTLED_WITH_PAID_TARGET' if opp else 'REGISTERED_UNSETTLED_WITHOUT_PAID_TARGET')
def summary(rows):
    x=collections.Counter(classify(z) for z in rows)
    cross=collections.Counter((z['registration_status'],z['target_storage_status'],z['target_process_status'],z['disposition']) for z in rows)
    supported=[z for z in rows if z['defined_forecast']];paid=[z for z in supported if z['target_storage_status']=='STAMP_STORED'];reg=[z for z in supported if z['registration_status']=='PERCEPTUAL_DEBT_STORED_MASKED'];settled=[z for z in supported if z['disposition']=='SETTLED_PERSONAL_PAID_CAPTURE']
    need(len(rows)==sum(x.values()) and len(supported)==len(rows)-x['UNDEFINED_SUPPORT']-x['SUPPORTED_GEOMETRY_INELIGIBLE'] and len(settled)==x['SETTLED_PAID_PERSONAL'],'funnel conservation')
    def target(z):return z['pair'],z['target_capture']
    return {'measured':len(rows),'supported':len(supported),'registered':len(reg),'paid_target_forecasts':len(paid),'paid_target_distinct_captures':len({target(z) for z in paid}),'settled_forecasts':len(settled),'settled_distinct_captures':len({target(z) for z in settled}),'settled_pairs':len({z['pair'] for z in settled}),'categories':dict(sorted(x.items())),'cross_tab':[{'registration':k[0],'target_storage':k[1],'target_process':k[2],'disposition':k[3],'forecasts':n} for k,n in sorted(cross.items())]}
def audit(c):
    need(c['schema']=='i3-origin-perceptual-gap-two-retained-paid-cohort-cold/v1' and c['status'] in ('DEV_PERCEPTUAL_FEEDBACK_PARITY_AND_PERSONAL_COVERAGE_PASS','DEV_PERCEPTUAL_FEEDBACK_PARITY_PASS_PERSONAL_COVERAGE_INCOMPLETE') and c['scientific_verdict']=='NOT_ISSUED' and c['complete_pairs']==160 and c['sealed']==320,'complete DEV')
    rows=[];names=set()
    for p in c['pairs']:
        name=p['pair'];need(name not in names and p['status']=='DEV_MATCHED_PERCEPTUAL_FEEDBACK_OBSERVER_PARITY_WITNESSED' and 'custody' not in p,'pair roster');names.add(name)
        d=p['personal_feedback_diagnostic'];rr=[dict(z,pair=name,block=p['block'],profile=p['stock_pattern']) for z in d['rows']];need(len({z['issue_tick'] for z in rr})==len(rr)==d['measured_queries'],'issue identity')
        s=summary(rr)
        for k,dk in [('supported','defined_paid_forecasts'),('registered','registered_debts'),('paid_target_forecasts','paid_target_opportunities'),('settled_distinct_captures','distinct_paid_target_captures')]:need(s[k]==d[dk],'semantic count '+k)
        rows+=rr
    need(len(names)==160,'pairs count')
    cells=[]
    for b in ('primary','technical-repeat'):
        for p in ('stable-low','balanced-lag2-neutral','stable-high','switch-low-high','switch-high-low'):
            need(sum(x['block']==b and x['stock_pattern']==p for x in c['pairs'])==16,'assigned cell')
            r=[z for z in rows if z['block']==b and z['profile']==p];pr=summary([z for z in r if primary(z)]);ref=next(x for x in c['cohort_readout']['cells'] if (x['block'],x['profile'])==(b,p))['primary_post_both_same_segment_gap2']
            for k,dk in [('measured','measured_queries'),('settled_forecasts','paid_returns'),('settled_distinct_captures','distinct_paid_captures'),('settled_pairs','paid_return_pairs'),('paid_target_forecasts','paid_target_opportunities')]:need(pr[k]==ref[dk],'preregistered readout '+k)
            cells.append({'block':b,'profile':p,'all_measured':summary(r),'primary':pr})
    return {'schema':'i3-dev-perceptual-feedback-opportunity-funnel-ancillary/v1','scope':'PAID_TARGET_AND_REGISTRATION_SELECTION_NOT_CAUSAL_UNSETTLED_NOT_ERROR','scientific_verdict':'NOT_ISSUED','cells':cells,'all_measured':summary(rows),'primary':summary([z for z in rows if primary(z)])}
if __name__=='__main__':
    source,dig,out=sys.argv[1:];b=pathlib.Path(source).read_bytes();need(h(b)==dig,'cold digest');v=audit(json.loads(b))|{'cold_sha256':dig}
    raw=json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'
    with pathlib.Path(out).open('xb') as f:f.write(raw)
    print(h(raw),v['primary'])
