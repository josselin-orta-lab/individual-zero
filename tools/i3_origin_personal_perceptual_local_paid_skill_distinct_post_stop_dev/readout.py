"""Recompute prospective feedback cohort readout from a stopped cold report only."""
import json,sys
from pathlib import Path
from .contract import canon,h,need
from .cohort_readout import reduce as reduce_cohort
def readout(raw,expected_sha):
    need(h(raw)==expected_sha,'cold report pin');c=json.loads(raw)
    need(raw==canon(c)+b'\n' and c['schema']=='i3-origin-perceptual-local-paid-skill-distinct-post-stop-cohort-cold/v1' and c['scientific_verdict']=='NOT_ISSUED','scope')
    good=[dict(z,profile=z['stock_pattern']) for z in c['pairs'] if z['status']=='DEV_MATCHED_PERCEPTUAL_FEEDBACK_OBSERVER_PARITY_WITNESSED' and 'custody' not in z]
    need(len(good)==c['complete_pairs']==320 and c['sealed']==640,'complete cohort only')
    r=reduce_cohort(good);need(r==c['cohort_readout'] and r['coverage_only_all_ten']==c['personal_feedback_coverage_complete'],'cold/readout disagreement')
    return r|{'cold_sha256':expected_sha}
if __name__=='__main__':
    source,pin,out=sys.argv[1:];r=readout(Path(source).read_bytes(),pin)
    with Path(out).open('xb') as f:f.write(canon(r)+b'\n')
