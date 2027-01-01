"""Read-only interrupted stop semantics; no native, subprocess or network."""
import copy,unittest
from pathlib import Path
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev import stopped_prior as S

class InterruptedStop(unittest.TestCase):
    def setUp(self):
        self.log=b'hint: Using \'master\' as the name for the initial branch. This default branch name\nhint: will change to "main" in Git 3.0. To configure the initial branch name\nhint: to use in all of your new repositories, which will suppress this warning,\nhint: call:\nhint:\nhint: \tgit config --global init.defaultBranch <name>\nhint:\nhint: Names commonly chosen instead of \'master\' are \'main\', \'trunk\' and\nhint: \'development\'. The just-created branch can be renamed via this command:\nhint:\nhint: \tgit branch -m <name>\nhint:\nhint: Disable this message with "git config set advice.defaultBranchName false"\n'
        self.r={'schema':'i3-origin-local-paid-skill-distinct-post-stop-interrupted-stop-receipt/v1','scope':'INTERNAL_DEV_ONLY','status':'STOPPED_BEFORE_NATIVE_NO_RETRY','runner_exit_code':None,'runner_exit_receipt_present':False,'runner_intent_present':True,'retry':False,'native_root_present':False,'preclaim_root_present':True,'postclaim_preflight_root_present':True,'preclaim_fetched_refs':78,'postclaim_fetched_refs_at_stop':0,'native_originals_ref_at_last_claim_snapshot':False,'native_lives_started':0,'native_lives_sealed':0,'motor_ticks':0,'scientific_verdict':'NOT_ISSUED','failure_observed':'EXEC_SESSION_NETWORK_POLICY_BLOCK_OBSERVED_ON_POLL','underlying_exact_failed_call':'NOT_ESTABLISHED','transport_stage':'FULL_PRECLAIM_PASS_POSTCLAIM_PREFLIGHT_RESIDUE_NATIVE_ROOT_ABSENT','live_refs_after_stop':'NOT_RECHECKED_AT_CREATION_LAST_CLAIM_SNAPSHOT_ONLY','raw_log_sha256':S.h(self.log)}
    def test_exact_disposition(self):
        S.validate_disposition(self.r,S.OBS,self.log)
    def test_pin_registry(self):
        root=Path(__file__).resolve().parents[2];r=S.registry(root/S.HERE/'STOP_REGISTRY.json')
        self.assertEqual(len(r['files']),28)
        self.assertNotIn('stopped-before-native/ACTUAL_RUNNER_EXIT.txt',r['files'])
    def test_no_invented_exit(self):
        for k,v in (('runner_exit_code',0),('runner_exit_code',1),('runner_exit_receipt_present',True)):
            with self.subTest(k=k,v=v),self.assertRaises((ValueError,TypeError,PermissionError)):
                S.validate_disposition(self.r|{k:v},S.OBS,self.log)
    def test_no_native_or_retry(self):
        for k,v in (('native_lives_started',1),('native_lives_sealed',1),('motor_ticks',False),('motor_ticks',1),('retry',True),('native_root_present',True),('preclaim_root_present',False),('postclaim_preflight_root_present',False),('postclaim_fetched_refs_at_stop',1),('postclaim_fetched_refs_at_stop',False),('preclaim_fetched_refs',77),('native_originals_ref_at_last_claim_snapshot',True),('scientific_verdict','PASS')):
            with self.subTest(k=k,v=v),self.assertRaises((ValueError,TypeError,PermissionError)):
                S.validate_disposition(self.r|{k:v},S.OBS,self.log)
    def test_no_inferred_failed_call_or_fresh_snapshot(self):
        for k,v in (('failure_observed','GITHUB_PUBLIC_CI_HTTP_403_FORBIDDEN'),('underlying_exact_failed_call','GET'),('live_refs_after_stop','EXACT_FULL_POSTSTOP'),('transport_stage','NATIVE_RUNNING')):
            with self.subTest(k=k,v=v),self.assertRaises((ValueError,TypeError,PermissionError)):
                S.validate_disposition(self.r|{k:v},S.OBS,self.log)
    def test_observation_mutations(self):
        for k,v in (('postclaim_preflight_git_refs',1),('preclaim_git_refs',77),('native_root_exists',True),('postclaim_preflight_git_exists',False),('external_session_result','HTTP 403'),('network_block_exact_operation','GET'),('runner_exit_receipt_exists',True),('retry',True)):
            with self.subTest(k=k,v=v),self.assertRaises((ValueError,TypeError,PermissionError)):
                S.validate_disposition(self.r,S.OBS|{k:v},self.log)
    def test_log_hash_or_substituted_log_refuses(self):
        for raw,r in ((self.log+b'extra',self.r),(b'other\n',self.r|{'raw_log_sha256':S.h(b'other\n')})):
            with self.assertRaises((ValueError,TypeError,PermissionError)):
                S.validate_disposition(r,S.OBS,raw)
    def test_exact_preclaim_review_not_authorization(self):
        plan={'source_lock':S.C.SOURCE_LOCK}
        b={'prereg_commit':S.PREREG,'manifest_sha256':S.PLAN_SHA,'ci_run':53126039399,'ci_head':'e80db9b4faecabb57aaa18d0f10bd766cc91ed92','source_commit':S.C.SOURCE_LOCK['source_commit']}
        tree='74af8c1406180dcad3677f3410723a13254af609'
        d={'coordinate_set_sha256':S.COORD_SHA,'live_ref_snapshot_sha256':'7'*64}
        e=S.identity(plan,b,d,S.CLAIM,S.TREE,tree)
        rows={'source_ci':{'status':'READ_ONLY_EXACT_SOURCE_CI','commit':e['source_commit'],'tree':e['source_tree']},
              'publication_ci':{'status':'READ_ONLY_EXACT_PUBLICATION_CI','commit':e['publication_commit'],'tree':e['publication_tree']},
              'refs_before':{'status':'READ_ONLY_EXACT_REFS_OBSERVED','snapshot_sha256':e['expected_ref_snapshot_sha256'],'claim_absent':True,'originals_absent':True},
              'git_fetch_review':{'status':'READ_ONLY_EXACT_PRECLAIM_GIT_REVIEW','marker_commit':e['unreferenced_marker_commit'],'marker_tree':e['unreferenced_marker_tree'],'publication_commit':e['publication_commit'],'publication_tree':e['publication_tree'],'plan_sha256':e['plan_sha256'],'reserved':False,'native_root_created':False},
              'prior_corpus_review':{'status':'READ_ONLY_EXACT_PRIOR_CORPUS_REVIEW','prior_registry_sha256':e['prior_registry_sha256'],'coordinate_set_sha256':e['coordinate_set_sha256'],'conflicts':[],'unresolved_claims':[]},
              'quota':{'status':'READ_ONLY_QUOTA_OBSERVED','remaining':39}}
        rows['refs_after']=rows['refs_before'].copy()
        r=S.F.check(e,{k:(lambda x,k=k:rows[k]) for k in S.F.ORDER})
        self.assertEqual(S.verify_readiness(r,e),r)
        self.assertIs(r['future_network_availability_established'],False)
        self.assertEqual(S.ci_receipt(plan,b,tree,r)['remaining_public_core_quota'],39)
        for k in ('reservation_authorized_by_this_receipt','future_network_availability_established'):
            with self.assertRaises((ValueError,TypeError,PermissionError)):
                S.verify_readiness(r|{k:True},e)
        mutations=[(0,'tree','0'*40),(2,'claim_absent',False),(3,'reserved',True),(4,'unresolved_claims',['old']),(5,'snapshot_sha256','0'*64),(6,'remaining',0)]
        for idx,key,val in mutations:
            q=copy.deepcopy(r);q['steps'][idx]['receipt'][key]=val
            with self.subTest(key=key),self.assertRaises((ValueError,TypeError,PermissionError)):
                S.verify_readiness(q,e)
        q=copy.deepcopy(r);q['steps'][2],q['steps'][3]=q['steps'][3],q['steps'][2]
        with self.assertRaises((ValueError,TypeError,PermissionError)):S.verify_readiness(q,e)
if __name__=='__main__':unittest.main()
