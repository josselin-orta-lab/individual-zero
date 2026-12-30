"""Engine-free cold reread of stopped internal DEV originals, no launch."""
import gzip,json,stat,sys
from pathlib import Path
from .contract import *
from .native_cold import verify_original
from .pair_cold import verify_pair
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
    need(b['schema']=='i3-private-transition-binding/v1' and b['scope']=='INTERNAL_DEV_ONLY' and b['run_attempt']==1 and b['manifest_sha256']==h(pr) and b['exclusion_delta_sha256']==h(dr) and b['source_commit']==p['source_lock']['source_commit'] and hx(b['work_root_sha256']) and hx(b['prereg_commit'],H40) and type(b['prereg_pr']) is int and b['prereg_pr']>0 and hx(b['ci_head'],H40) and type(b['ci_run']) is int and b['ci_run']>0,'binding scope')
    need(d['schema']=='i3-private-transition-exclusions/v1' and d['status']=='NO_CONFLICT_IN_REVIEWED_SCOPE' and d['global_freshness']=='NOT_ESTABLISHED' and exact(d['assigned'],assigned(p['units'])) and d['unresolved_operational_claims']==[] and d['matching_blob_ids']==[] and d['live_claim_ref_absent'] is d['live_originals_ref_absent'] is True and exact(d['prior_completed_studies'],PRIOR) and all(hx(d[k]) for k in ('live_ref_snapshot_sha256','history_scan_sha256','history_ref_snapshot_sha256','history_refs_file_sha256','restored_payload_scan_sha256')),'exclusion scope')
    need(type(d['reviewed_ref_changes']) is list and len(d['reviewed_ref_changes']) in (1,2),'missing explicit publication ref delta')
    want={'schema':'i3-private-transition-consumed/v1','ref':CLAIM_REF,'manifest_sha256':h(pr),'binding_sha256':h(br),'exclusion_delta_sha256':h(dr),'transport_pins':b['transport_pins'],'source_commit':p['source_lock']['source_commit'],'work_root_sha256':b['work_root_sha256'],'assigned':assigned(p['units']),'status':'CONSUMED_BEFORE_EXPOSURE_NO_RETRY'}
    need(exact(m,want),'marker scope/linkage')
    return p,pr,br,dr,commit
def verify(root,external):
    root=Path(root);need(root.is_dir() and not root.is_symlink(),'missing original root')
    plan,pr,br,dr,commit=check_root(root,external)
    unitnames={f'unit-{i:02}' for i in range(32)}
    need(set(x.name for x in root.iterdir())<=unitnames|{'PLAN.json','BINDING.json','EXCLUSION_DELTA.json','REMOTE_MARKER.json','REMOTE_COMMIT.txt','DISPOSITIONS.json','STOP.json','COLD_REPORT.json','COLD_ERROR.json','CUSTODY_INVENTORY.json'},'unknown original-root file')
    dispositions,_=record(root/'DISPOSITIONS.json') if (root/'DISPOSITIONS.json').is_file() else (None,None)
    stop,_=record(root/'STOP.json') if (root/'STOP.json').is_file() else (None,None)
    if stop is not None:need(stop['status']=='STOP_NO_RETRY' and (dispositions is None or exact(stop['units'],dispositions)),'stop disposition differs')
    if dispositions is not None:need(type(dispositions) is list and len(dispositions)==32 and [r['unit'] for r in dispositions]==[u['unit'] for u in plan['units']] and all(r['status'] in STATUS for r in dispositions),'disposition roster')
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
                sealed,_=record(d/'RECEIPT.json');need(exact(cold,sealed),'sealed receipt differs');receipts.append(cold|{'unit':u['unit'],'block':u['block'],'root':u['root']})
                if i%2==0:
                    need('PAIR.json' not in names,'premature pair report');last=(raw,exp,u['arm'])
                else:
                    need(last is not None,'missing first sealed arm')
                    a,e,arm=last
                    try:pair=verify_pair(a,e,raw,exp) if arm=='visible' else verify_pair(raw,exp,a,e)
                    except (ValueError,TypeError,KeyError,OverflowError) as exc:
                        need('PAIR.json' not in names and stop is not None,'unrecorded pair divergence or false pair report');divergence={'pair':u['pair'],'status':'DEV_PAIR_DIVERGENCE_STOP_NO_RETRY','exception_type':type(exc).__name__};pair=divergence
                        need(all(not (root/f'unit-{j:02}').exists() for j in range(i+1,32)),'continued after divergence')
                    else:
                        if 'PAIR.json' in names:stored,_=record(d/'PAIR.json');need(exact(stored,pair),'cold pair differs')
                        else:
                            need(stop is not None or dispositions is None,'unsealed pair without stop');pair=pair|{'custody':'PAIR_REPORT_NOT_SEALED'}
                            need(all(not (root/f'unit-{j:02}').exists() for j in range(i+1,32)),'continued after unsealed pair')
                    pairs.append(pair|{'pair':u['pair'],'block':u['block'],'root':u['root']});last=None
        observed.append({'unit':u['unit'],'status':status})
        if dispositions is not None:need(dispositions[i]['status']==status,'recorded disposition differs')
    states=[x['status'] for x in observed];need(states==sorted(states,key=STATUS.get) and states.count('ATTEMPT_ENTERED')<=1,'bad sequential prefix')
    complete=len(receipts)==32 and len(pairs)==16 and dispositions is not None and stop is None and divergence is None and all('custody' not in x for x in pairs)
    support={(x['root'],x['block']) for x in pairs if x['status']=='DEV_FIRST_PAID_CONTENT_CONTRAST_WITNESSED'}
    roots=[r for r in ROOTS if all((r,b) in support for b in BLOCKS)]
    status='DEV_PAIR_DIVERGENCE_STOP_NO_RETRY' if divergence else ('DEV_PAID_CONTENT_CONTRAST_COVERAGE_PASS' if complete and roots else 'DEV_INSUFFICIENT_CONTENT_CONTRAST_COVERAGE' if complete else 'DEV_INCOMPLETE_STOP_NO_RETRY')
    return {'schema':'i3-private-transition-cold/v1','status':status,'assigned':32,'sealed':len(receipts),'complete_pairs':len(pairs),'contrasting_pairs':sum(x['status']=='DEV_FIRST_PAID_CONTENT_CONTRAST_WITNESSED' for x in pairs),'roots_with_both_blocks':roots,'motor_ticks':sum(x['steps'] for x in receipts),'external_binding':external,'dispositions':observed,'pairs':pairs,'receipts':receipts,'partial_originals':partial,'scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED','scope':'INTERNAL_DEV_PAID_CONTENT_USE_NOT_PERFORMANCE_OR_CAUSAL_GAIN'}
if __name__=='__main__':print(canon(verify(sys.argv[1],json.loads(Path(sys.argv[2]).read_text()))).decode())
