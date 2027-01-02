"""Descriptive partition of frozen geometry rows, no new model score."""
from collections import Counter
import hashlib,json,sys
from pathlib import Path
PIN='be40e46984c67b4455e6279ec4dde87933f7bbefca49022d3129accadd7e1ebb'
def need(x,msg):
    if not x:raise ValueError(msg)
def summarize(rows,ref):
    c=Counter();keys=set()
    for r in rows:
        key=(r['pair'],r['issue_tick']);need(key not in keys,'duplicate query');keys.add(key)
        need(r['arrival_target']==r['perceptual_target']+1 and r['issue_tick']<r['perceptual_target'] and r['issue_distance']==r['arrival_target']-r['issue_tick'],'exact geometry')
        a,n=r['arrival_observation_only'],r['nominal_target']
        for z in (a,n):
            d=z['distance'];status=z['storage']
            need((d is None)==(status=='BEYOND_NATIVE_TERMINAL'),'terminal geometry')
            if d is not None:need(type(d) is int and d>=0,'distance')
            if status=='STAMP_STORED':need(d is not None and d<=1,'paid observation geometry')
        # Position at planned-arrival tick, not an actual arrival event.
        pos='UNDEFINED' if a['distance'] is None else 'ORIGIN' if a['distance']==0 else 'ADJACENT' if a['distance']==1 else 'ELSEWHERE'
        c[(r['selected_origin_option'],r['first_action_closer'],pos,a['storage'])]+=1
    n=len(rows);need(n==ref['forecasts']==sum(c.values()),'forecast denominator')
    count=lambda f:sum(v for k,v in c.items() if f(*k))
    need(count(lambda sel,cl,pos,stor:sel)==ref['selected_origin'],'selection count')
    need(count(lambda sel,cl,pos,stor:cl)==ref['first_action_closer'],'first action count')
    need(count(lambda sel,cl,pos,stor:pos=='ORIGIN')==ref['arrival_physical_origin'],'origin count')
    need(count(lambda sel,cl,pos,stor:stor=='STAMP_STORED')==ref['arrival_paid_availability'],'arrival paid count')
    need(sum(r['nominal_target']['storage']=='STAMP_STORED' for r in rows)==ref['nominal_paid'],'nominal paid count')
    need(sum(r['nominal_target']['distance']==0 for r in rows)==ref['nominal_physical_origin'],'nominal origin count')
    # Recompute the joint paid partition directly, rather than deriving it from the frozen summary.
    paid = Counter((r['nominal_target']['storage']=='STAMP_STORED',
                    r['arrival_observation_only']['storage']=='STAMP_STORED') for r in rows)
    need(sum(paid.values())==n,'joint paid denominator')
    need(paid[(True,False)]==ref['nominal_only_paid'],'nominal-only paid count')
    need(paid[(False,True)]==ref['arrival_only_paid'],'arrival-only paid count')
    need(paid[(True,True)]+paid[(True,False)]==ref['nominal_paid'],'joint nominal margin')
    need(paid[(True,True)]+paid[(False,True)]==ref['arrival_paid_availability'],'joint arrival margin')
    return {'forecasts':n,'pairs':len({r['pair'] for r in rows}),'nominal_paid':ref['nominal_paid'],'nominal_only_paid':paid[(True,False)],'arrival_tick_only_paid':paid[(False,True)],'arrival_tick_paid':ref['arrival_paid_availability'],'arrival_tick_physical_origin':ref['arrival_physical_origin'],
      'origin_option_selected':ref['selected_origin'],'first_action_closer':ref['first_action_closer'],
      'origin_option_selected_at_origin_at_planned_tick':count(lambda sel,cl,pos,stor:sel and pos=='ORIGIN'),
      'other_option_at_origin_at_planned_tick':count(lambda sel,cl,pos,stor:not sel and pos=='ORIGIN'),
      'origin_option_selected_not_at_origin_at_planned_tick':count(lambda sel,cl,pos,stor:sel and pos in ('ADJACENT','ELSEWHERE')),
      'origin_option_selected_undefined_at_planned_tick':count(lambda sel,cl,pos,stor:sel and pos=='UNDEFINED'),
      'paid_at_origin_at_planned_tick':count(lambda sel,cl,pos,stor:pos=='ORIGIN' and stor=='STAMP_STORED'),
      'paid_adjacent_at_planned_tick':count(lambda sel,cl,pos,stor:pos=='ADJACENT' and stor=='STAMP_STORED'),
      'undefined_at_planned_tick':count(lambda sel,cl,pos,stor:pos=='UNDEFINED'),
      'cross_tab':[{'selected_origin':k[0],'first_action_closer':k[1],'position_at_planned_tick':k[2],'storage':k[3],'forecasts':v} for k,v in sorted(c.items())]}
def read(path):
    raw=Path(path).read_bytes();need(hashlib.sha256(raw).hexdigest()==PIN,'frozen geometry pin')
    r=json.loads(raw);need(r['scientific_verdict']=='NOT_ISSUED' and r['scope']=='ACTUAL_RECORDED_GEOMETRY_AND_PAID_AVAILABILITY_AT_BOTH_TIMES_NOT_ARRIVAL_DEBT_COUNTERFACTUAL_OR_CAUSAL_GAIN','scope')
    rows=r['rows'];a=summarize(rows,r['all']);b=summarize([x for x in rows if x['is_primary']],r['primary'])
    cells=[]
    for c in r['cells']:
        rr=[x for x in rows if x['block']==c['block'] and x['profile']==c['profile']]
        cells.append({'block':c['block'],'profile':c['profile'],'all':summarize(rr,c['all']),'primary':summarize([x for x in rr if x['is_primary']],c['primary'])})
    need(len(cells)==10 and sum(c['all']['forecasts'] for c in cells)==a['forecasts'] and sum(c['primary']['forecasts'] for c in cells)==b['forecasts'],'cell conservation')
    return {'scope':'POSTHOC_FROZEN_GEOMETRY_PARTITION_NO_NEW_SCORE_NO_ACTUAL_ARRIVAL_EVENT_INFERRED','source_sha256':PIN,'scientific_verdict':'NOT_ISSUED','activation':'NOT_AUTHORIZED','all':a,'primary':b,'cells':cells}
if __name__=='__main__':
    r=read(sys.argv[1])
    with Path(sys.argv[2]).open('x') as out:json.dump(r,out,sort_keys=True,separators=(',',':'));out.write('\n')
