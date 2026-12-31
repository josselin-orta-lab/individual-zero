"""Post-hoc read-only support feasibility audit of exact restored arrival originals.
Physical interval reconstructed from sealed occurrence timestamps; not a native
clock, not an available Mind input, not a paid new estimator, not a policy test.
"""
import collections,gzip,hashlib,json,math,sys,itertools
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
C=lambda o:json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()+b'\n'
def need(ok,msg):
    if not ok:raise ValueError(msg)
def audit(root):
    root=Path(root);need(root.is_absolute() and root.resolve()==root and root.is_dir(),'unsafe restored root');need(H((root/'COLD_REPORT.json').read_bytes())=='f104fbca4cb2967280a0550ba7efba0c313c73c57193b96034607f0fe6572462','cold evidence pin'); inv_raw=(root/'CUSTODY_INVENTORY.json').read_bytes();need(H(inv_raw)=='e29485a0ae6cdc22dfd5df563d25ad974bb6ac180001fdca6911e9c97097b392','inventory pin'); inv=json.loads(inv_raw); files={x['path']:x for x in inv['files']};plan_raw=(root/'PLAN.json').read_bytes();need(H(plan_raw)=='965d9b7fe5c9d38f43620882e6e5870902d6743135721b4b673879b0f09c9966','plan pin');plan=json.loads(plan_raw);counts=collections.Counter();rows=[];cells=collections.defaultdict(collections.Counter)
    for i,u in enumerate(plan['units']):
        if u['arm']!='arrival':continue
        rel=f'unit-{i:02}/ORIGINAL.json.gz';raw=(root/rel).read_bytes();need(H(raw)==files[rel]['sha256'],'original raw digest');life=json.loads(gzip.decompress(raw));tr=life['trace'];states=life['private_transition_settlement']['rows'];aw=life['private_origin_arrival_witness']['rows'];tw=life['private_origin_truth_witness']['rows'];need(len(tr)==len(states)==len(aw)==len(tw)==life['steps_lived'],'occurrence roster');slots=[None]*8;cur=0;stamp=None;epoch=0;observations=[];cc=cells[(u['block'],u['root'],u['alternative'],u['stock_pattern'])]
        def bump(k):counts[k]+=1;cc[k]+=1
        for t,(r,s,a) in enumerate(zip(tr,states,aw),1):
            info=r['info']['dev_personal_transition'];st=s['private_state'];w=a['primitive'];need(r['t']==s['t']==w['t']==t,'occurrence order');bump('settled_ticks')
            if info['refresh']=='PAID':
                epoch+=1;m=info['memory'];need(m['paid_epoch']==epoch,'paid epoch increment')
                if m['origin_visible']:
                    bit=m['current_retained_bit'];need(type(bit) is bool,'personal bit')
                    if m['storage_status']=='STORED':
                        need(stamp is not None,'store needs stamp');pe,pt,pb=stamp;oldrow=[epoch-pe,pb,bit];need(m['stored_transition']==oldrow,'paid gap reconstructed');slots[cur]=(epoch-pe,t-pt,pb,bit);cur=(cur+1)%8;bump('stored_transitions');
                        if t-pt!=epoch-pe:bump('stored_physical_gap_differs')
                    stamp=(epoch,t,bit)
                    observations.append((t,bit));observations=observations[-8:]
            else:need(info['refresh']=='UNFUNDED','refresh disposition');bump('unfunded_private_ticks')
            native_slots=[[0,False,False] if x is None else [x[0],x[2],x[3]] for x in slots];need(native_slots==st['slots'] and st['cursor']==cur and st['epoch']==epoch and st['stamp']==(None if stamp is None else [stamp[0],stamp[2]]),'retained private state projection differs')
            o=info.get('optional');
            if o is None or o['status']!='MEASURED':continue
            bump('paid_measurements');need(stamp is not None and type(o['raw_paid_estimate']) is dict,'paid query missing');q=o['raw_paid_estimate'];pe,pt,pb=stamp;gap=epoch-pe;physical=t-pt;need(gap==q['paid_epoch_gap'] and pb is q['previous_bit'],'query binding');matched=[x for x in slots if x is not None and (x[0],x[2])==(gap,pb)];need(len(matched)==q['support'] and sum(x[3] for x in matched)==q['wet'],'paid scan support reconstruct differs')
            if gap!=physical:bump('query_physical_gap_differs')
            if w['status']!='FUNDED_TARGET_PLAN_OFFSET':bump('missing_offset');continue
            travel=w['travel_moves'];arrival=w['arrival_tick'];need(t+travel==arrival,'travel arithmetic')
            if arrival>len(tr):bump('out_of_native_horizon');continue
            future=tw[arrival-1]['primitive'];need(future['t']==arrival,'truth occurrence')
            if future['status']!='OBSERVED_PREDECISION_WORLD_BIT':bump('actual_future_unavailable');continue
            bump('measured_actual_future_labeled');target=physical+travel;y=future['origin_wet'];future_slots=[x for x in slots if x is not None and (x[1],x[2])==(target,pb)];phys_now=[x for x in slots if x is not None and (x[1],x[2])==(physical,pb)];current_support=len(matched)>=2;future_support=len(future_slots)>=2;now_support=len(phys_now)>=2
            if current_support:bump('old_current_support')
            if now_support:bump('physical_current_support')
            if future_support:bump('physical_arrival_support')
            if current_support and future_support:bump('both_current_and_arrival_support')
            if len(future_slots)==0:bump('physical_arrival_zero_support')
            if len(future_slots)==1:bump('physical_arrival_one_support')
            # Hypothetical structural ceiling: retain the last eight already paid
            # visible stamps and scan all 28 unordered historical pairs. This
            # would require new paid writes/scans, not performed in these lives.
            history_pairs=[(a,b) for a,b in itertools.combinations(observations,2) if b[0]-a[0]==target and a[1] is pb]
            if len(history_pairs)>=2:bump('hypothetical_eight_stamp_history_support')
            bump('hypothetical_history_support_'+str(len(history_pairs)))
            rows.append({'unit':u['unit'],'t':t,'private_settlement_head':s['head'],'paid_epoch_gap':gap,'physical_elapsed_gap':physical,'planned_moves':travel,'planned_arrival_gap':target,'previous_bit':pb,'native_paid_support':len(matched),'physical_current_projection_support':len(phys_now),'physical_arrival_projection_support':len(future_slots),'hypothetical_eight_stamp_history_support':len(history_pairs),'future_truth_bit':y,'baseline_p':o['baseline_p'],'old_current_q':q['probability'],'retrospective_arrival_q':sum(x[3] for x in future_slots)/len(future_slots) if future_support else None})
    need(counts['settled_ticks']==1536 and counts['paid_measurements']==167,'cohort counts');need(counts['old_current_support']==75,'original supported labels');need(len(rows)==counts['measured_actual_future_labeled'],'projection denominator')
    for k in ('stored_physical_gap_differs','query_physical_gap_differs','missing_offset','out_of_native_horizon','actual_future_unavailable','physical_arrival_support','both_current_and_arrival_support'):
        counts.setdefault(k,0)
    need(counts['physical_arrival_zero_support']+counts['physical_arrival_one_support']+counts['physical_arrival_support']==len(rows),'projection support partition')
    need(sum(v for k,v in counts.items() if k.startswith('hypothetical_history_support_'))==len(rows),'hypothetical support partition')
    return {'schema':'i3-dev-posthoc-physical-arrival-support-audit/v1','scope':'POSTHOC_ACTUAL_OCCURRENCE_PROJECTION_AND_UNPAID_HYPOTHETICAL_EIGHT_STAMP_HISTORY_NOT_NATIVE_CLOCK_OR_POLICY_GAIN','inventory_sha256':H(inv_raw),'counts':dict(counts),'cells':[{'cell':list(k),'counts':dict(v)} for k,v in sorted(cells.items())],'rows':rows,'scientific_verdict':'NOT_ISSUED'}
if __name__=='__main__':
    root,out=sys.argv[1:];report=audit(root)
    with Path(out).open('xb') as f:f.write(C(report))
    print(H(C(report)),report['counts'])
