"""Synthetic full preclaim transport ordering; no external access or native life."""
import copy,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev import preclaim_full_transport as R
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev import contract as C
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev.prepare_claim import prior_refs
from tools.i3_pre_reservation_transport_readiness_fixture import ORDER
class FullReadiness(unittest.TestCase):
    def setUp(self):
        self.plan={'source_lock':C.SOURCE_LOCK}
        self.plan_raw=C.canon(self.plan)+b'\n'
        self.pub='a'*40;self.tree='b'*40;self.head='c'*40;self.marker='d'*40;self.marker_tree='e'*40
        self.b={'prereg_commit':self.pub,'manifest_sha256':C.h(self.plan_raw),'ci_run':123456,'ci_head':self.head}
        self.refs=prior_refs()|{'refs/heads/main':self.pub}
        self.ref_bytes=''.join(v+'\t'+k+'\n' for k,v in sorted(self.refs.items())).encode()
        self.d={'coordinate_set_sha256':'f'*64,'live_ref_snapshot_sha256':C.h(C.canon(self.refs))}
    def context(self,base,fail=None,changed=False):
        root=base/'not_launched';claim=base/'claim';claim.mkdir()
        log=[]
        def ci(run,head,commit,tree):
            k='source_ci' if run==C.SOURCE_LOCK['ci_run'] else 'publication_ci';log.append(k)
            if k==fail:raise PermissionError('synthetic denied')
            return tree
        def refs():
            k='refs_before' if 'refs_before' not in log else 'refs_after';log.append(k)
            if k==fail:raise PermissionError('synthetic denied')
            if changed and k=='refs_after':return self.ref_bytes+b'a'*40+b'\trefs/heads/unexpected\n'
            return self.ref_bytes
        def fetch(p,*a):
            log.append('git_fetch_review')
            if fail=='git_fetch_review':raise PermissionError('synthetic denied')
            return p
        def prior(*a):
            log.append('prior_corpus_review')
            if fail=='prior_corpus_review':raise PermissionError('synthetic denied')
        def quota():
            log.append('quota')
            if fail=='quota':raise PermissionError('synthetic denied')
            return 38
        kwargs=dict(plan=self.plan,plan_raw=self.plan_raw,binding_raw=b'fixture',delta_raw=b'fixture',marker_raw=b'fixture',marker=self.marker,marker_tree=self.marker_tree,pub_tree=self.tree,claim=claim,root=root,transport_pins={'fixture':'a'*64},read_refs=refs,verify_ci=ci,read_quota=quota)
        return root,log,kwargs,fetch,prior
    def execute_review(self,base,fail=None,changed=False):
        root,log,k,fetch,prior=self.context(base,fail,changed)
        with patch.object(R.T,'validate_binding',return_value=(self.b,self.d)),patch.object(R,'fetch_preclaim',side_effect=fetch),patch.object(R.T,'git',return_value=self.marker_tree.encode()),patch.object(R.T,'verify_fetched') as proof,patch.object(R.T,'verify_prior',side_effect=prior):
            if fail or changed:
                with self.assertRaises((PermissionError,ValueError)):R.review(**k)
                self.assertFalse(root.exists())
                return log,None
            v,ci=R.review(**k)
            proof.assert_called_once()
            self.assertFalse(root.exists());self.assertFalse(Path(str(root)+'.preflight-git').exists())
            return log,(v,ci)
    def test_exact_full_sequence(self):
        with tempfile.TemporaryDirectory() as td:
            log,x=self.execute_review(Path(td).resolve())
        self.assertEqual(log,list(ORDER));r,ci=x;self.assertEqual(ci['remaining_public_core_quota'],38)
        self.assertIs(r['reservation_authorized_by_this_receipt'],False)
        self.assertIs(r['post_claim_native_transport_required'],True)
        e=R.identity(self.plan,self.b,self.d,self.marker,self.marker_tree,self.tree)
        self.assertEqual(R.verify_readiness(r,e),r)
    def test_denial_each_boundary_stops(self):
        for i,k in enumerate(ORDER):
            with self.subTest(k=k),tempfile.TemporaryDirectory() as td:
                log,_=self.execute_review(Path(td).resolve(),fail=k)
                self.assertEqual(log,list(ORDER[:i+1]))
    def test_refs_move_refuses_before_quota(self):
        with tempfile.TemporaryDirectory() as td:
            log,_=self.execute_review(Path(td).resolve(),changed=True)
            self.assertEqual(log,list(ORDER[:-1]))
    def test_receipt_mutation_refuses(self):
        with tempfile.TemporaryDirectory() as td:
            _,(r,_)=self.execute_review(Path(td).resolve())
        e=R.identity(self.plan,self.b,self.d,self.marker,self.marker_tree,self.tree)
        for k in ('reservation_authorized_by_this_receipt','future_network_availability_established'):
            with self.assertRaises(ValueError):R.verify_readiness(r|{k:True},e)
        q=copy.deepcopy(r);q['steps'].pop()
        with self.assertRaises(ValueError):R.verify_readiness(q,e)
        q=copy.deepcopy(r);q['steps'][3]['receipt']['marker_tree']='a'*40
        with self.assertRaises(ValueError):R.verify_readiness(q,e)
    def test_fetch_only_expected_refs_and_unreferenced_sha(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td).resolve()/'preclaim-review'
            def git(repo,*args):
                k=args[1].removesuffix('^{commit}')
                if k=='refs/check/prospective-marker':return self.marker.encode()
                return self.refs[k.replace('refs/check/','refs/',1)].encode()
            with patch.object(R.subprocess,'check_call') as calls,patch.object(R.T,'git',side_effect=git):
                self.assertEqual(R.fetch_preclaim(path,self.marker,self.pub,self.refs),path)
                args=calls.call_args_list[-1].args[0]
                self.assertEqual(args[:6],['git','--git-dir='+str(path),'fetch','--no-tags','--depth=2',R.T.URL])
                self.assertIn(self.marker+':refs/check/prospective-marker',args)
                self.assertFalse(any('push'==v for v in args))
                self.assertFalse(any(C.CLAIM_REF in v for v in args))
    def test_native_entry_requires_full_readiness_and_still_checks_remote(self):
        with tempfile.TemporaryDirectory() as td:
            base=Path(td).resolve();_,(r,_)=self.execute_review(base)
            paths=[base/x for x in ('PLAN.json','BINDING.json','EXCLUSION_DELTA.json','CONSUMED_ONCE.json')]
            for p,b in zip(paths,(self.plan_raw,b'fixture',b'fixture',b'fixture')):p.write_bytes(b)
            root=base/'not_launched'
            with patch.object(R.T,'validate_plan_shape'),patch.object(R.T,'validate_binding',return_value=(self.b,self.d)),patch.object(R.T,'pins',return_value={}),patch.object(R.T,'verify_remote_marker',side_effect=PermissionError('synthetic postclaim denial')) as remote:
                with self.assertRaises((ValueError,TypeError)):R.T.execute(*paths,self.marker,root,readiness=None)
                remote.assert_not_called()
                with self.assertRaises(PermissionError):R.T.execute(*paths,self.marker,root,readiness=r)
                remote.assert_called_once()
            self.assertFalse(root.exists())
            with patch.object(R.T,'validate_plan_shape'),patch.object(R.T,'validate_binding',return_value=(self.b,self.d)),patch.object(R.T,'pins',return_value={}),patch.object(R.T,'verify_remote_marker',return_value=(self.tree,'0'*40)) as remote:
                with self.assertRaises(ValueError):R.T.execute(*paths,self.marker,root,readiness=r)
                remote.assert_called_once()
            self.assertFalse(root.exists())
if __name__=='__main__':unittest.main()
