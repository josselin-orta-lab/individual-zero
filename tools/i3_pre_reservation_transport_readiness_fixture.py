"""Pure prospective readiness contract; no actual network, claim or native entry.

The callbacks must be supplied by a separately authorized operator. A passed
check is additional evidence, not permission and never substitutes the
post-reservation native transport checks. An interrupted or denied callback
propagates; there is no fallback, automatic retry, or claim in this module.
"""
import re,json
def need(test,msg):
    if not test:raise ValueError(msg)
def digest(v,n):
    return type(v) is str and re.fullmatch('[0-9a-f]{'+str(n)+'}',v) is not None and v!='0'*n
ORDER=('source_ci','publication_ci','refs_before','git_fetch_review','prior_corpus_review','refs_after','quota')
IDENTITY=('publication_commit','publication_tree','source_commit','source_tree','plan_sha256','coordinate_set_sha256','prior_registry_sha256','unreferenced_marker_commit','unreferenced_marker_tree','expected_ref_snapshot_sha256')
def validate_expected(expected):
    need(type(expected) is dict and set(expected)==set(IDENTITY),'exact identity fields')
    need(all(digest(expected[x],40 if x.endswith(('commit','tree')) else 64) for x in IDENTITY),'invalid prospective identity')
    return expected
def exact(a,b):
    return json.dumps(a,sort_keys=True,separators=(',',':'),allow_nan=False)==json.dumps(b,sort_keys=True,separators=(',',':'),allow_nan=False)
def check(expected,callbacks):
    e=validate_expected(expected)
    need(type(callbacks) is dict and set(callbacks)==set(ORDER) and all(callable(v) for v in callbacks.values()),'required explicit read-only callbacks')
    identity=dict(e);steps=[]
    for name in ORDER:
        # Propagate refusal, timeout, policy block, or other error unchanged.
        # No retry or alternate provider; never call subsequent steps after refusal.
        v=callbacks[name](dict(identity))
        need(type(v) is dict,'receipt required')
        if name=='quota':
            need(set(v)=={'status','remaining'} and v['status']=='READ_ONLY_QUOTA_OBSERVED' and type(v['remaining']) is int and v['remaining']>=20,'insufficient quota')
        elif name in ('refs_before','refs_after'):
            need(exact(v,{'status':'READ_ONLY_EXACT_REFS_OBSERVED','snapshot_sha256':identity['expected_ref_snapshot_sha256'],'claim_absent':True,'originals_absent':True}),'ref snapshot or prior claim')
        elif name=='source_ci':
            need(exact(v,{'status':'READ_ONLY_EXACT_SOURCE_CI','commit':identity['source_commit'],'tree':identity['source_tree']}),'source CI receipt')
        elif name=='publication_ci':
            need(exact(v,{'status':'READ_ONLY_EXACT_PUBLICATION_CI','commit':identity['publication_commit'],'tree':identity['publication_tree']}),'publication CI receipt')
        elif name=='git_fetch_review':
            need(exact(v,{'status':'READ_ONLY_EXACT_PRECLAIM_GIT_REVIEW','marker_commit':identity['unreferenced_marker_commit'],'marker_tree':identity['unreferenced_marker_tree'],'publication_commit':identity['publication_commit'],'publication_tree':identity['publication_tree'],'plan_sha256':identity['plan_sha256'],'reserved':False,'native_root_created':False}),'preclaim Git review')
        else:
            need(exact(v,{'status':'READ_ONLY_EXACT_PRIOR_CORPUS_REVIEW','prior_registry_sha256':identity['prior_registry_sha256'],'coordinate_set_sha256':identity['coordinate_set_sha256'],'conflicts':[],'unresolved_claims':[]}),'prior evidence or coordinate conflict')
        steps.append({'phase':name,'receipt':json.loads(json.dumps(v,allow_nan=False))})
    return {'status':'PRE_RESERVATION_READINESS_REVIEW_ONLY','identity':identity,'steps':steps,'reservation_authorized_by_this_receipt':False,'post_claim_native_transport_required':True,'future_network_availability_established':False}
