"""Engine-free cold reread of stopped internal DEV originals, no launch."""
import gzip,json,stat,sys,math
from pathlib import Path
from .contract import *
from .pair_cold import verify_pair
from .native_cold import verify_original
from .score_marginal import EST
STATUS={'NOT_STARTED':2,'ATTEMPT_ENTERED':1,'SEALED_NATIVE_DEV':0}
def read(p,limit=1024*1024):
    s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink() and 0<s.st_size<=limit,'unsafe or oversized file '+p.name)
    raw=p.read_bytes();s2=p.lstat();need(len(raw)==s.st_size and (s.st_dev,s.st_ino,s.st_size,s.st_ctime_ns,s.st_mtime_ns)==(s2.st_dev,s2.st_ino,s2.st_size,s2.st_ctime_ns,s2.st_mtime_ns),'file changed')
    return raw
def record(p):
    b=read(p);o=json.loads(b);need(b==canon(o)+b'\n','noncanonical '+p.name);return o,b
def check_root(root,external):
    p,pr=record(root/'PLAN.json');m,mr=record(root/'REMOTE_MARKER.json');b,br=record(root/'BINDING.json');d,dr=record(root/'EXCLUSION_DELTA.json')
    commit=read(root/'REMOTE_COMMIT.txt',128).decode('ascii').strip()
    need(type(external) is dict and set(external)=={'marker_commit','plan_sha256','marker_sha256','binding_sha256','delta_sha256'} and exact(external,{'marker_commit':commit,'plan_sha256':h(pr),'marker_sha256':h(mr),'binding_sha256':h(br),'delta_sha256':h(dr)}) and hx(commit,H40),'external pre-exposure byte binding differs')
    check_plan(p)
    # A restored root can have another path. The original launch-root hash is
    # matched across the marker and binding, never replaced by restored path.
    validate_binding(p,pr,br,dr,b['transport_pins'],b['work_root_sha256'])
    want=marker_payload(p,pr,br,dr,b['transport_pins'],b['work_root_sha256'])
    need(exact(m,want),'marker scope/linkage')
    return p,pr,br,dr,commit
def strata_readout(good,complete):
    # fsum is specified prospectively to prevent cross-version naive sum drift.
    strata=[]
    for block in BLOCKS:
        for root_name in ROOTS:
            for alternative in ALTERNATIVES:
                for pattern in PATTERNS:
                    rr=[x for x in good if (x['block'],x['root'],x['alternative'],x['stock_pattern'])==(block,root_name,alternative,pattern)]
                    reports=[x['marginal_diagnostic'] for x in rr]
                    counts={k:sum(v['counts'][k] for v in reports) for k in ('settled_ticks','no_optional_offer','optional_not_measured','measured_insufficient_support','supported_out_of_horizon','supported_schedule_labeled','schedule_labeled_actual_future_observed','schedule_labeled_actual_future_unavailable','schedule_labeled_beyond_native_terminal','schedule_labeled_current_truth_available','schedule_labeled_current_truth_unavailable')}
                    n=counts['supported_schedule_labeled'];m=counts['schedule_labeled_current_truth_available']
                    rows=[r for report in reports for r in report['rows']]
                    common=[r for r in rows if r['current_truth_bit'] is not None]
                    need(len(rows)==n and len(common)==m,'stratum label denominators')
                    future={k:math.fsum(r['scheduled_future_squared_errors'][k] for r in rows) for k in EST}
                    actual=[r for r in rows if r['actual_future_status']=='ACTUAL_FUTURE_CAPTURE_BIT_OBSERVED'];need(len(actual)==counts['schedule_labeled_actual_future_observed'],'actual future denominator')
                    actual_future={k:math.fsum(r['scheduled_future_squared_errors'][k] for r in actual) for k in EST}
                    means=lambda d,n:{k:v/n for k,v in d.items()} if n else None
                    strata.append({'block':block,'root':root_name,'alternative':alternative,'stock_pattern':pattern,'assigned_pairs':REPLICATES,'complete_pairs':len(rr),
                                   'marginal_counts':counts,'scheduled_future_mse':means(future,n),'actual_future_mse':means(actual_future,len(actual))})
    return strata, bool(complete and all(x['marginal_counts']['supported_schedule_labeled']>0 for x in strata))

def verify(root,external):
    root=Path(root);need(root.is_dir() and not root.is_symlink(),'missing original root')
    plan,pr,br,dr,commit=check_root(root,external)
    unitnames={f'unit-{i:02}' for i in range(UNIT_COUNT)}
    need(set(x.name for x in root.iterdir())<=unitnames|{'PLAN.json','BINDING.json','EXCLUSION_DELTA.json','REMOTE_MARKER.json','REMOTE_COMMIT.txt','DISPOSITIONS.json','STOP.json','COLD_REPORT.json','COLD_ERROR.json','CUSTODY_INVENTORY.json'},'unknown original-root file')
    dispositions,_=record(root/'DISPOSITIONS.json') if (root/'DISPOSITIONS.json').is_file() else (None,None)
    stop,_=record(root/'STOP.json') if (root/'STOP.json').is_file() else (None,None)
    if stop is not None:need(stop['status']=='STOP_NO_RETRY' and (dispositions is None or exact(stop['units'],dispositions)),'stop disposition differs')
    if dispositions is not None:need(type(dispositions) is list and len(dispositions)==UNIT_COUNT and [r['unit'] for r in dispositions]==[u['unit'] for u in plan['units']] and all(r['status'] in STATUS for r in dispositions),'disposition roster')
    observed=[];receipts=[];pairs=[];partial=[];last=None;divergence=None
    for i,u in enumerate(plan['units']):
        d=root/f'unit-{i:02}';review=review_for(plan,u,commit,pr,br,dr);key=digest([review['allocation_sha256'],review['arm_index']])
        if not d.exists():
            need(not d.is_symlink(),'symlink unit');status='NOT_STARTED'
        else:
            need(d.is_dir() and not d.is_symlink(),'unsafe unit directory')
            names={x.name for x in d.iterdir()};need(names<={'ATTEMPT_ENTERED.json','ORIGINAL.json.gz','RECEIPT.json','PAIR.json',key},'unexpected unit content')
            if 'ATTEMPT_ENTERED.json' in names:
                entered,_=record(d/'ATTEMPT_ENTERED.json');need(exact(entered,u),'attempt roster differs')
            else:need(not names,'unit content without entry')
            if 'RECEIPT.json' not in names:
                status='ATTEMPT_ENTERED';item={'unit':u['unit'],'status':status,'attempt_file_present':'ATTEMPT_ENTERED.json' in names}
                if 'ORIGINAL.json.gz' in names:
                    raw=read(d/'ORIGINAL.json.gz',64*1024*1024);item.update(gzip_bytes=len(raw),gzip_sha256=h(raw))
                if key in names:
                    loc=d/key;need(loc.is_dir() and not loc.is_symlink(),'unsafe local claim');nms={x.name for x in loc.iterdir()};need(nms<={'CLAIM.json','ENTERED.json'} and ('ENTERED.json' not in nms or 'CLAIM.json' in nms),'local partial claim shape')
                    item['local_files']={n:h(read(loc/n)) for n in sorted(nms)}
                need('PAIR.json' not in names,'pair without sealed receipt');partial.append(item)
            else:
                status='SEALED_NATIVE_DEV';need('ATTEMPT_ENTERED.json' in names and 'ORIGINAL.json.gz' in names and key in names,'sealed unit incomplete')
                loc=d/key;need(loc.is_dir() and not loc.is_symlink() and {x.name for x in loc.iterdir()}=={'CLAIM.json','ENTERED.json'},'local claim/entry missing')
                claim,_=record(loc/'CLAIM.json');entry,_=record(loc/'ENTERED.json');gz=read(d/'ORIGINAL.json.gz',plan['max_gzip_bytes_per_unit'])
                with gzip.open(d/'ORIGINAL.json.gz','rb') as f:raw=f.read(plan['max_original_bytes_per_unit']+1)
                need(len(raw)<=plan['max_original_bytes_per_unit'] and read(d/'ORIGINAL.json.gz',plan['max_gzip_bytes_per_unit'])==gz,'original readback/bound')
                exp=expected_for(plan,u,review,claim,entry,h(raw));cold=verify_original(raw,exp);cold.update(gzip_sha256=h(gz),raw_bytes=len(raw),gzip_bytes=len(gz))
                sealed,_=record(d/'RECEIPT.json');need(exact(cold,sealed),'sealed receipt differs');receipts.append(cold|{'unit':u['unit'],'block':u['block'],'root':u['root'],'alternative':u['alternative'],'stock_pattern':u['stock_pattern']})
                if i%2==0:
                    need('PAIR.json' not in names,'premature pair report');last=(raw,exp,u['arm'])
                else:
                    need(last is not None,'missing first sealed arm')
                    a,e,arm=last
                    try:
                        pair=verify_pair(a,e,raw,exp) if arm==ARMS[0] else verify_pair(raw,exp,a,e)
                    except (ValueError,TypeError,KeyError,OverflowError) as exc:
                        need('PAIR.json' not in names and stop is not None,'unrecorded pair divergence or false pair report');divergence={'pair':u['pair'],'status':'DEV_PAIR_DIVERGENCE_STOP_NO_RETRY','exception_type':type(exc).__name__};pair=divergence
                        need(all(not (root/f'unit-{j:02}').exists() for j in range(i+1,UNIT_COUNT)),'continued after divergence')
                    else:
                        if 'PAIR.json' in names:stored,_=record(d/'PAIR.json');need(exact(stored,pair),'cold pair differs')
                        else:
                            need(stop is not None or dispositions is None,'unsealed pair without stop');pair=pair|{'custody':'PAIR_REPORT_NOT_SEALED'}
                            need(all(not (root/f'unit-{j:02}').exists() for j in range(i+1,UNIT_COUNT)),'continued after unsealed pair')
                    pairs.append(pair|{'pair':u['pair'],'block':u['block'],'root':u['root'],'alternative':u['alternative'],'stock_pattern':u['stock_pattern']});last=None
        observed.append({'unit':u['unit'],'status':status})
        if dispositions is not None:need(dispositions[i]['status']==status,'recorded disposition differs')
    states=[x['status'] for x in observed];need(states==sorted(states,key=STATUS.get) and states.count('ATTEMPT_ENTERED')<=1,'bad sequential prefix')
    good=[x for x in pairs if x.get('status')=='DEV_MATCHED_MARGINAL_OBSERVER_PARITY_WITNESSED' and 'custody' not in x]
    complete=len(receipts)==UNIT_COUNT and len(good)==PAIR_COUNT and dispositions is not None and stop is None and divergence is None
    strata,covered=strata_readout(good,complete)
    status='DEV_PAIR_DIVERGENCE_STOP_NO_RETRY' if divergence else ('DEV_MARGINAL_PARITY_AND_SCHEDULE_LABEL_COVERAGE_PASS' if covered else 'DEV_MARGINAL_PARITY_PASS_LABEL_COVERAGE_INCOMPLETE' if complete else 'DEV_INCOMPLETE_STOP_NO_RETRY')
    return {'schema':'i3-origin-marginal-fresh-switch-agreement-cohort-cold/v1','status':status,'assigned':UNIT_COUNT,'sealed':len(receipts),
            'complete_pairs':len(good),'strata':strata,'schedule_label_coverage_complete':covered,'motor_ticks':sum(x['steps'] for x in receipts),
            'external_binding':external,'dispositions':observed,'pairs':pairs,'receipts':receipts,'partial_originals':partial,
            'scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED',
            'scope':'INTERNAL_DEV_PAID_MARGINAL_MASKED_PARITY_AND_PLANNED_ARRIVAL_DIAGNOSTIC_NOT_POLICY_GAIN'}

if __name__=='__main__':print(canon(verify(sys.argv[1],json.loads(Path(sys.argv[2]).read_text()))).decode())
