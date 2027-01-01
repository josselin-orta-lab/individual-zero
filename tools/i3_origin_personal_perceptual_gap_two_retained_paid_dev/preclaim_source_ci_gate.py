"""Future pre-reservation CI availability gate; standalone software draft.
Move exact same source/publication CI requests to BEFORE reservation as an
additional fail-closed check. Keep actual runner's verification unchanged.
No fallback, retry, credential substitution, network calls during import,
claim creation, or native execution. HTTP 403 cause must remain unestablished.
"""
import re
from urllib.error import HTTPError
def need(x,msg):
    if not x:raise ValueError(msg)
def sha(v):return type(v) is str and re.fullmatch('[0-9a-f]{40}',v) is not None
def check(plan,binding,publication_tree,verify_ci,read_quota):
    need(callable(verify_ci) and callable(read_quota),'exact verification callbacks required')
    source=plan['source_lock']
    need(all(sha(x) for x in (source['ci_head'],source['source_commit'],source['ci_tree'],binding['ci_head'],binding['prereg_commit'],publication_tree)) and all(type(x) is int and x>0 for x in (source['ci_run'],binding['ci_run'])) and source['source_commit']==binding['source_commit'],'source/publication identity')
    # The same immutable verifier as the runner, so a denied source or
    # publication CI endpoint now fails BEFORE minting any reservation.
    # Do not catch/retry HTTP 403 or swap providers. Preserve the observed
    # exception, but avoid claiming a cause that the response did not establish.
    sr=verify_ci(source['ci_run'],source['ci_head'],source['source_commit'],source['ci_tree'])
    need(sr==source['ci_tree'],'source CI tree mismatch')
    pr=verify_ci(binding['ci_run'],binding['ci_head'],binding['prereg_commit'],publication_tree)
    need(pr==publication_tree,'publication CI tree mismatch')
    q=read_quota()
    need(type(q) is int and q>=20,'insufficient remaining public API quota after both exact CI rechecks')
    return {'status':'PRE_RESERVATION_BOTH_EXACT_CI_RECHECKED_NO_CLAIM','scope':'ADDITIONAL_CHECK_NO_NATIVE_OR_RETRY','source':{'run':source['ci_run'],'head':source['ci_head'],'commit':source['source_commit'],'tree':sr},'publication':{'run':binding['ci_run'],'head':binding['ci_head'],'commit':binding['prereg_commit'],'tree':pr},'remaining_public_core_quota':q,'runner_ci_verification_still_required':True}

def verify_receipt(plan,binding,publication_tree,receipt):
    source=plan['source_lock']
    need(type(receipt) is dict and set(receipt)=={'status','scope','source','publication','remaining_public_core_quota','runner_ci_verification_still_required'},'pre-reservation CI receipt shape')
    need(receipt['status']=='PRE_RESERVATION_BOTH_EXACT_CI_RECHECKED_NO_CLAIM' and receipt['scope']=='ADDITIONAL_CHECK_NO_NATIVE_OR_RETRY' and receipt['runner_ci_verification_still_required'] is True,'pre-reservation CI scope')
    need(receipt['source']=={'run':source['ci_run'],'head':source['ci_head'],'commit':source['source_commit'],'tree':source['ci_tree']} and receipt['publication']=={'run':binding['ci_run'],'head':binding['ci_head'],'commit':binding['prereg_commit'],'tree':publication_tree},'pre-reservation CI identity')
    need(type(receipt['remaining_public_core_quota']) is int and receipt['remaining_public_core_quota']>=20,'pre-reservation quota')
    return receipt
