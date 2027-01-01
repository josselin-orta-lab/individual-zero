import copy,unittest
from tools.i3_pre_reservation_transport_readiness_fixture import check,IDENTITY,ORDER
E={k:('a'*40 if k.endswith(('commit','tree')) else 'b'*64) for k in IDENTITY}
R={'source_ci':{'status':'READ_ONLY_EXACT_SOURCE_CI','commit':E['source_commit'],'tree':E['source_tree']},'publication_ci':{'status':'READ_ONLY_EXACT_PUBLICATION_CI','commit':E['publication_commit'],'tree':E['publication_tree']},'refs_before':{'status':'READ_ONLY_EXACT_REFS_OBSERVED','snapshot_sha256':E['expected_ref_snapshot_sha256'],'claim_absent':True,'originals_absent':True},'git_fetch_review':{'status':'READ_ONLY_EXACT_PRECLAIM_GIT_REVIEW','marker_commit':E['unreferenced_marker_commit'],'marker_tree':E['unreferenced_marker_tree'],'publication_commit':E['publication_commit'],'publication_tree':E['publication_tree'],'plan_sha256':E['plan_sha256'],'reserved':False,'native_root_created':False},'prior_corpus_review':{'status':'READ_ONLY_EXACT_PRIOR_CORPUS_REVIEW','prior_registry_sha256':E['prior_registry_sha256'],'coordinate_set_sha256':E['coordinate_set_sha256'],'conflicts':[],'unresolved_claims':[]},'quota':{'status':'READ_ONLY_QUOTA_OBSERVED','remaining':38}}
R['refs_after']=dict(R['refs_before'])
def callbacks(log,changes=None,raised=None):
    changes=changes or {}
    def cb(k):
        def fn(e):
            log.append(k);assert e==E
            if k==raised:raise PermissionError('synthetic denied; no fallback')
            return copy.deepcopy(R[k]|changes.get(k,{}))
        return fn
    return {k:cb(k) for k in ORDER}
class Gate(unittest.TestCase):
    def test_exact_review_never_authorizes(self):
        log=[];r=check(E,callbacks(log));self.assertEqual(log,list(ORDER));self.assertIs(r['reservation_authorized_by_this_receipt'],False);self.assertIs(r['post_claim_native_transport_required'],True);self.assertIs(r['future_network_availability_established'],False)
    def test_denial_each_boundary_stops(self):
        for i,k in enumerate(ORDER):
            with self.subTest(k=k):
                log=[]
                with self.assertRaises(PermissionError):check(E,callbacks(log,raised=k))
                self.assertEqual(log,list(ORDER[:i+1]))
    def test_receipt_mismatch_each_boundary(self):
        changes={'source_ci':{'tree':'0'*40},'publication_ci':{'commit':'0'*40},'refs_before':{'claim_absent':False},'git_fetch_review':{'reserved':True},'prior_corpus_review':{'conflicts':[1]},'refs_after':{'snapshot_sha256':'0'*64},'quota':{'remaining':19}}
        for i,k in enumerate(ORDER):
            with self.subTest(k=k):
                log=[]
                with self.assertRaises(ValueError):check(E,callbacks(log,{k:changes[k]}))
                self.assertEqual(log,list(ORDER[:i+1]))
    def test_missing_callback(self):
        log=[];c=callbacks(log);del c['git_fetch_review']
        with self.assertRaises(ValueError):check(E,c)
        self.assertEqual(log,[])
    def test_wrong_expected(self):
        log=[]
        for value in ('not-a-sha','0'*40):
            with self.assertRaises(ValueError):check(E|{'unreferenced_marker_tree':value},callbacks(log))
        self.assertEqual(log,[])
    def test_bool_quota_not_int(self):
        with self.assertRaises(ValueError):check(E,callbacks([],{'quota':{'remaining':True}}))
    def test_exact_boolean_and_frozen_step_bytes(self):
        for k,v in (('refs_before',{'claim_absent':1}),('git_fetch_review',{'reserved':0}),('git_fetch_review',{'native_root_created':0})):
            with self.assertRaises(ValueError):check(E,callbacks([],{k:v}))
        old=dict(R['source_ci']);c=callbacks([]);c['source_ci']=lambda e:old
        def pub(e):
            old['tree']='0'*40;return dict(R['publication_ci'])
        c['publication_ci']=pub;r=check(E,c);self.assertEqual(r['steps'][0]['receipt'],R['source_ci'])
    def test_native_root_or_unresolved_claim(self):
        for k,v in (('git_fetch_review',{'native_root_created':True}),('prior_corpus_review',{'unresolved_claims':['old']})):
            with self.assertRaises(ValueError):check(E,callbacks([],{k:v}))
if __name__=='__main__':unittest.main()
