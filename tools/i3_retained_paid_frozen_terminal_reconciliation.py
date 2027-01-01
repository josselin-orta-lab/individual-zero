"""Reconcile previously qualified work/funnel/receipt counts; no new scoring."""
import hashlib,json,sys
from pathlib import Path
PINS={'PLAN.json':'076ce01b5ce91b2b3bcdf7496c1cc62e568dbfe9d4ea8a3d1dcd0d8f6a1ba988','COLD_REPORT.json':'074ded33f7a7320c6189475bd05a550edf7413803521237ea33745878c10545c',
      'ACTUAL_WORK':'f5172583f650d65635a4b97393637a653d61c0aacd01dea75ecbbe8843be27f6','FUNNEL':'ce29f957aaa676c545fd095bc8c20d7b8f31b60762566690ff84c2690aca30eb'}
def need(x,msg):
    if not x:raise ValueError(msg)
def read(p,pin):
    b=Path(p).read_bytes();need(hashlib.sha256(b).hexdigest()==PINS[pin],'exact frozen input');return json.loads(b)
def reconcile(plan,cold,work,funnel):
    need(work['scientific_verdict']==funnel['scientific_verdict']==cold['scientific_verdict']=='NOT_ISSUED','scientific scope')
    receipts={x['unit']:x['receipt_semantics'] for x in cold['receipts']}
    truth=[receipts[u['unit']] for u in plan['units'] if u['arm']=='perceptual-feedback-truth']
    need(len(truth)==160 and len(receipts)==320,'exact receipt roster')
    m={'registered':'feedback_registered','settled':'feedback_settled','missing':'feedback_missing_at_due','expired':'feedback_expired_without_witness','terminal_pending':'feedback_terminal_pending','distinct_capture':'feedback_distinct_paid_target_captures'}
    counts={k:sum(r[v] for r in truth) for k,v in m.items()};a=work['one_arm_per_pair']
    need(all(a[k]==counts[k] for k in m if k!='terminal_pending'),'work/receipt count mismatch')
    b=funnel['all_measured'];need(b['registered']==counts['registered'] and b['settled_forecasts']==counts['settled'] and b['settled_distinct_captures']==counts['distinct_capture'],'funnel/receipt count mismatch')
    need(sum(c['forecasts'] for c in b['cross_tab'])==counts['registered'],'cross tab conservation')
    groups={k:sum(c['forecasts'] for c in b['cross_tab'] if c['disposition']==k) for k in ('TERMINAL_PENDING_NO_PERSONAL_SCORE','DUE_WITHOUT_PAID_CAPTURE','SETTLED_PERSONAL_PAID_CAPTURE')}
    need(groups=={'TERMINAL_PENDING_NO_PERSONAL_SCORE':counts['terminal_pending'],'DUE_WITHOUT_PAID_CAPTURE':counts['missing'],'SETTLED_PERSONAL_PAID_CAPTURE':counts['settled']},'terminal category disagreement')
    need(counts['registered']==counts['settled']+counts['missing']+counts['expired']+counts['terminal_pending'],'debt lifecycle conservation')
    pend=[{k:c[k] for k in ('target_process','target_storage','forecasts')} for c in b['cross_tab'] if c['disposition']=='TERMINAL_PENDING_NO_PERSONAL_SCORE']
    return {'scope':'EXACT_FROZEN_RECEIPT_WORK_FUNNEL_COUNT_RECONCILIATION_NO_NEW_SCORE','scientific_verdict':'NOT_ISSUED','source_pins':PINS,'truth_arm_count':len(truth),'counts':counts,'terminal_pending_breakdown':pend,'no_actual_label_inferred':True}
if __name__=='__main__':
    r=reconcile(read(sys.argv[1],'PLAN.json'),read(sys.argv[2],'COLD_REPORT.json'),read(sys.argv[3],'ACTUAL_WORK'),read(sys.argv[4],'FUNNEL'))
    with Path(sys.argv[5]).open('x') as out:json.dump(r,out,sort_keys=True,separators=(',',':'));out.write('\n')
