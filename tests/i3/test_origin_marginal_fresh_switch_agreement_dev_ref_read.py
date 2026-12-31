"""Synthetic read-only failure policy, no network/native execution."""
import subprocess,unittest
from unittest.mock import Mock,patch
from tools.i3_origin_marginal_fresh_switch_agreement_dev.ref_read import read_remote_refs,COMMAND
from tools.i3_origin_marginal_fresh_switch_agreement_dev import transport as T,contract as C

def result(code,out=b'',err=b''):return subprocess.CompletedProcess(COMMAND,code,out,err)
E503=b'fatal: unable to access repository: The requested URL returned error: 503'
class RefRead(unittest.TestCase):
    def test_transient_discards_failed_bytes_then_recovers(self):
        run=Mock(side_effect=[result(128,b'partial invalid snapshot',E503),result(0,b'exact')]);sleep=Mock()
        self.assertEqual(read_remote_refs(run=run,sleep=sleep),b'exact');self.assertEqual(run.call_count,2);sleep.assert_called_once_with(2)
        self.assertTrue(all(c.args==(COMMAND,) and c.kwargs=={'capture_output':True,'timeout':45,'check':False} for c in run.call_args_list))
    def test_persistent_503_stops_after_three_reads(self):
        run=Mock(return_value=result(128,b'partial',E503));sleep=Mock()
        with self.assertRaises(subprocess.CalledProcessError):read_remote_refs(run=run,sleep=sleep)
        self.assertEqual(run.call_count,3);self.assertEqual([x.args[0] for x in sleep.call_args_list],[2,5])
    def test_permission_and_other_failures_never_retry(self):
        for error in (b'401',b'403',b'404',b'502',b'could not resolve host'):
            run=Mock(return_value=result(128,b'',error));sleep=Mock()
            with self.assertRaises(subprocess.CalledProcessError):read_remote_refs(run=run,sleep=sleep)
            self.assertEqual(run.call_count,1);sleep.assert_not_called()
    def test_timeout_not_retried(self):
        run=Mock(side_effect=subprocess.TimeoutExpired(COMMAND,45));sleep=Mock()
        with self.assertRaises(subprocess.TimeoutExpired):read_remote_refs(run=run,sleep=sleep)
        self.assertEqual(run.call_count,1);sleep.assert_not_called()
    def test_malformed_success_never_retried(self):
        run=Mock(return_value=result(0,b''));sleep=Mock()
        with self.assertRaises(ValueError):read_remote_refs(run=run,sleep=sleep)
        self.assertEqual(run.call_count,1);sleep.assert_not_called()
    def test_changed_ref_is_not_a_transport_failure_to_retry(self):
        refs=T.prior_refs()|{'refs/heads/main':'a'*40,C.CLAIM_REF:'b'*40};raw=''.join(f'{v}\t{k}\n' for k,v in sorted(refs.items())).encode()
        with patch.object(T,'read_remote_refs',return_value=raw) as read:
            with self.assertRaises(ValueError):T.current_refs('c'*40)
            read.assert_called_once()
    def test_valid_snapshot_preserves_exact_prior_refs(self):
        refs=T.prior_refs()|{'refs/heads/main':'a'*40,C.CLAIM_REF:'b'*40};raw=''.join(f'{v}\t{k}\n' for k,v in sorted(refs.items())).encode()
        with patch.object(T,'read_remote_refs',return_value=raw) as read:
            self.assertEqual(T.current_refs('b'*40),T.prior_refs()|{'refs/heads/main':'a'*40});read.assert_called_once()
if __name__=='__main__':unittest.main()
