"""Read-only interrupted stop semantics; no native, subprocess or network."""
import copy,unittest
from pathlib import Path
from tools.i3_origin_personal_perceptual_local_paid_skill_dev import stopped_prior as S

class InterruptedStop(unittest.TestCase):
    def setUp(self):
        self.log=b'From https://github.com/josselin-orta-lab/individual-zero\n'
        self.r={'schema':'i3-origin-local-paid-skill-interrupted-stop-receipt/v1','scope':'INTERNAL_DEV_ONLY','status':'STOPPED_BEFORE_NATIVE_NO_RETRY','runner_exit_code':None,'runner_exit_receipt_present':False,'runner_intent_present':True,'retry':False,'native_root_present':False,'preflight_root_present':True,'native_originals_ref_at_last_claim_snapshot':False,'native_lives_started':0,'native_lives_sealed':0,'motor_ticks':0,'scientific_verdict':'NOT_ISSUED','failure_observed':'EXEC_SESSION_NETWORK_POLICY_BLOCK_OBSERVED_ON_POLL','underlying_exact_failed_call':'NOT_ESTABLISHED','transport_stage':'GIT_PREFLIGHT_RESIDUE_PRESENT_NATIVE_ROOT_ABSENT','live_refs_after_stop':'NOT_RECHECKED_AT_CREATION_LAST_CLAIM_SNAPSHOT_ONLY','raw_log_sha256':S.h(self.log)}
    def test_exact_disposition(self):
        S.validate_disposition(self.r,S.OBS,self.log)
    def test_pin_registry(self):
        root=Path(__file__).resolve().parents[2];r=S.registry(root/S.HERE/'STOP_REGISTRY.json')
        self.assertEqual(len(r['files']),25)
        self.assertNotIn('stopped-before-native/ACTUAL_RUNNER_EXIT.txt',r['files'])
    def test_no_invented_exit(self):
        for k,v in (('runner_exit_code',0),('runner_exit_code',1),('runner_exit_receipt_present',True)):
            with self.subTest(k=k,v=v),self.assertRaises((ValueError,TypeError,PermissionError)):
                S.validate_disposition(self.r|{k:v},S.OBS,self.log)
    def test_no_native_or_retry(self):
        for k,v in (('native_lives_started',1),('native_lives_sealed',1),('motor_ticks',False),('motor_ticks',1),('retry',True),('native_root_present',True),('preflight_root_present',False),('native_originals_ref_at_last_claim_snapshot',True),('scientific_verdict','PASS')):
            with self.subTest(k=k,v=v),self.assertRaises((ValueError,TypeError,PermissionError)):
                S.validate_disposition(self.r|{k:v},S.OBS,self.log)
    def test_no_inferred_failed_call_or_fresh_snapshot(self):
        for k,v in (('failure_observed','GITHUB_PUBLIC_CI_HTTP_403_FORBIDDEN'),('underlying_exact_failed_call','GET'),('live_refs_after_stop','EXACT_FULL_POSTSTOP'),('transport_stage','NATIVE_RUNNING')):
            with self.subTest(k=k,v=v),self.assertRaises((ValueError,TypeError,PermissionError)):
                S.validate_disposition(self.r|{k:v},S.OBS,self.log)
    def test_observation_mutations(self):
        for k,v in (('process_running_observed',True),('native_root_exists',True),('preflight_git_exists',False),('external_session_result','HTTP 403'),('network_block_exact_operation','GET'),('runner_exit_receipt_exists',True),('retry',True)):
            with self.subTest(k=k,v=v),self.assertRaises((ValueError,TypeError,PermissionError)):
                S.validate_disposition(self.r,S.OBS|{k:v},self.log)
    def test_log_hash_or_missing_fetch_refuses(self):
        for raw,r in ((self.log+b'extra',self.r),(b'other\n',self.r|{'raw_log_sha256':S.h(b'other\n')})):
            with self.assertRaises((ValueError,TypeError,PermissionError)):
                S.validate_disposition(r,S.OBS,raw)
if __name__=='__main__':unittest.main()
