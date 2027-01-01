"""Prospective origin arrival parity binding and Git custody tests; no native life."""
import copy
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev import contract as C
from tools.i3_origin_arrival_v2_dev.stopped_prior import summary,verify_arrival
from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev.design import design
from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev.prepare_claim import prepare,verify_reports,prior_refs,candidate_bytes
from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev.scan_payload import candidate,patterns
from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev.verify import verify
from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev.inventory import seal,allowed
from tools.i3_internal_dev_ledger import strict
from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev import transport as T

REPO=Path(__file__).resolve().parents[2]
BASE='1'*40;PUB='2'*40;HEAD='3'*40;MARK='4'*40
def raw(x):return C.canon(x)+b'\n'
def make_plan():
    d=design()
    return {'schema':C.DOMAIN,'protocol':C.PROTOCOL,'scope':'INTERNAL_DEV_ONLY_PROSPECTIVE_NO_SCIENTIFIC_ADMISSION',
        'source_lock':C.SOURCE_LOCK,'prereg_base_commit':BASE,'python':C.PYTHON,'horizon':C.HORIZON,'units':d['units'],'design_sha256':C.h(raw(d)),
        'maximum_lives':C.UNIT_COUNT,'maximum_motor_ticks':C.MAX_TICKS,'paired_seed_count':C.PAIR_COUNT,'distinct_numeric_coordinates':C.COORD_COUNT,
        'prior_completed_studies':C.PRIOR,'prior_stopped_reservations':C.STOPS,'max_original_bytes_per_unit':16*1024*1024,'max_gzip_bytes_per_unit':2*1024*1024,
        'custody':{'claim_ref':C.CLAIM_REF,'originals_ref':C.ORIGINALS_REF,'one_shot':True,'retry':False,'external_independence':False},
        'gate':C.GATE,'disposition':'PREREGISTRATION_ONLY_NOT_CONSUMED','scientific_verdict':'NOT_ISSUED'}
def fabricated_reports(p):
    coords=candidate(candidate_bytes(p));cs=C.h(candidate_bytes(p));ns=C.h(raw(coords))
    refs=prior_refs()|{'refs/heads/main':BASE}
    h={'schema':'i3-internal-dev-thirty-two-plus-three-stopped-history-review/v1','status':'NO_MATCH_REVIEWED_HISTORY_ONLY','candidate_sha256':cs,
       'coordinate_set_sha256':ns,'candidate_numbers':320,'matching_blob_ids':[],'global_freshness':'NOT_ESTABLISHED',
       'historical_bundle_sha256':'bdc24bead0fc32fbc7d1e982ffa3ac130b16a135c6014c3a0e02036f0f4e399a',
       'reviewed_live_ref_snapshot_sha256':C.h(C.canon(refs)),'reviewed_live_refs':len(refs),'reviewed_prior_internal_refs':70,'reviewed_stopped_reservations':3,
       'scope':'FORENSIC_PLUS_VERIFIED_CURRENT_REFS_REACHABLE_GIT_ONLY_NOT_GLOBAL_OR_UNTRACKED_PAYLOAD',
       'forensic_bundle_heads':1,'reachable_objects':1,'blob_count':1,'blob_bytes':1,'patterns':len({v for n in coords for v in patterns(n)})}
    receipts=[{'study':r['study'],'original_commit':r['original_commit'],'inventory_sha256':r['inventory_sha256'],
              'stored_files':r['stored_files'],'stored_bytes':r['stored_bytes'],'decoded_originals':r['units'],
              'decoded_original_bytes':r['decoded_original_bytes']} for r in C.PRIOR]
    b={'schema':'i3-internal-dev-thirty-two-plus-three-stopped-payload-exclusion-review/v1','status':'NO_MATCH_REVIEWED_RESTORED_PAYLOADS_ONLY',
       'candidate_sha256':cs,'coordinate_set_sha256':ns,'candidate_numbers':320,'prior_coordinates':6064,
       'totals':{'stored_files':12032,'stored_bytes':321242898,'decoded_originals':2240,'decoded_original_bytes':1825989051},
       'coordinate_conflicts':[],'matches':[],'global_freshness':'NOT_ESTABLISHED',
       'scope':'EXACT_THIRTY_TWO_RESTORED_NATIVE_CORPORA_PLUS_THREE_CONSUMED_STOPS_NOT_LIVE_GIT_OR_GLOBAL_FRESHNESS','receipts':receipts,'stopped_reservations':[summary(x) for x in C.STOPS]}
    return h,b,refs
def ref_bytes(refs):return ''.join(f'{v}\t{k}\n' for k,v in sorted(refs.items())).encode()
class OriginMarginalTransport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if C.SOURCE_LOCK is None:
            from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev import prepare_claim as PC,verify as V,transport as T,plan as P
            lock={'source_commit':'a'*40,'source_sha256':'b'*64,'engine_files':278,'ci_head':'c'*40,'ci_run':1,'ci_tree':'d'*40}
            for module in (C,PC,V,T,P):
                p=patch.object(module,'SOURCE_LOCK',lock);p.start();cls.addClassCleanup(p.stop)
        cls.plan=make_plan()
    def test_exact_design_and_coordinate_roster(self):
        p=self.plan
        self.assertEqual(len(C.check_plan(p)),320)
        self.assertEqual(len(p['units']),128)
        self.assertEqual(p['design_sha256'],'65040526619c55718d54c8f7ed1352a39e4732fe31dc1612132c2b56d2d1c61b')
        self.assertEqual(len({(u['root'],u['alternative'],u['stock_pattern'],u['block']) for u in p['units']}),16)
        self.assertEqual(len(C.PRIOR),32)
    def test_balanced_assignments_and_local_stock_prevalences(self):
        from collections import Counter
        from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev.schedule import PATTERNS
        from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev.schedule_structures import agreement
        self.assertEqual(Counter(u['stock_pattern'] for u in self.plan['units']),Counter({k:64 for k in PATTERNS}))
        groups={}
        for u in self.plan['units']:
            w=u['world'];water={tuple(k):v for k,v in w['water']}
            origin=[water[(1,0)]['stock']]+[x[3] for x in w['changes'] if x[2]==[1,0]][:47]
            alt=[water[(0,1)]['stock']]+[x[3] for x in w['changes'] if x[2]==[0,1]][:47]
            self.assertEqual(len(origin),48);self.assertEqual(len(alt),48)
            self.assertEqual([sum(origin[a:b]) for a,b in ((0,12),(12,30),(30,48))],[6,9,9])
            self.assertEqual(sum(alt),48 if u['alternative']=='persistent-alternative' else 24)
            g=groups.setdefault((u['block'],u['root'],u['alternative'],u['replicate']),{});g[u['stock_pattern']]=(origin,alt)
        self.assertEqual(len(groups),32)
        for g in groups.values():
            self.assertEqual(len(g),2);self.assertEqual(len({tuple(v[1]) for v in g.values()}),1);self.assertEqual(len({(agreement(v[0],1),agreement(v[0],3)) for v in g.values()}),1);self.assertEqual(agreement(g['steady-strong-high'][0],2)-agreement(g['steady-strong-low'][0],2),24)
    def test_tampered_coordinate_world_policy_and_laws_rejected(self):
        for kind in ('index','ecology','stock','law','base','policy','gate','source','stopped'):
            p=copy.deepcopy(self.plan);u=p['units'][0]
            if kind=='index':u['index']+=1
            if kind=='ecology':u['alternative']=C.ALTERNATIVES[1]
            if kind=='policy':u['policy']='reference'
            if kind=='stock':u['world']['changes'][0][-1]^=1;u['world_sha256']=C.digest(u['world'])
            if kind=='law':u['world']['laws']['water_decay']=.5;u['world_sha256']=C.digest(u['world'])
            if kind=='base':p['prereg_base_commit']='0'*40
            if kind=='gate':p['gate']['retry']=True
            if kind=='source':p['source_lock']['source_sha256']='0'*64
            if kind=='stopped':p['prior_stopped_reservations']=[]
            with self.subTest(kind=kind),self.assertRaises((ValueError,TypeError,KeyError)):C.check_plan(p)
    def test_synthetic_binding_and_incomplete_readback_no_native(self):
        p=self.plan;h,b,refs=fabricated_reports(p)
        with tempfile.TemporaryDirectory() as td:
            root=Path(td).resolve()/'not_launched'
            br,dr,mr=prepare(raw(p),raw(h),raw(b),raw(refs),ref_bytes(refs|{'refs/heads/main':PUB}),PUB,HEAD,1,1,{'fake-pin':'a'*64},root)
            self.assertFalse(root.exists())
            root.mkdir()
            for n,data in (('PLAN.json',raw(p)),('BINDING.json',br),('EXCLUSION_DELTA.json',dr),('REMOTE_MARKER.json',mr),('REMOTE_COMMIT.txt',(MARK+'\n').encode())):
                (root/n).write_bytes(data)
            external={'marker_commit':MARK,'plan_sha256':C.h(raw(p)),'marker_sha256':C.h(mr),'binding_sha256':C.h(br),'delta_sha256':C.h(dr)}
            report=verify(root,external)
            self.assertEqual(report['status'],'DEV_INCOMPLETE_STOP_NO_RETRY')
            self.assertEqual((report['assigned'],report['sealed'],report['complete_pairs'],report['motor_ticks']),(128,0,0,0))
            self.assertEqual(len(report['strata']),16)
            self.assertTrue(all(s['primary']['external_actual_labels']==0 and s['primary']['paid_returns']==0 for s in report['strata']))
            self.assertEqual(seal(root,external,writer_stopped=True)['cold_status'],'DEV_INCOMPLETE_STOP_NO_RETRY')
            with self.assertRaises((ValueError,TypeError,KeyError)): seal(root,external,writer_stopped=True)
    def test_report_and_reference_fail_closed(self):
        p=self.plan;h,b,refs=fabricated_reports(p)
        for key in ('candidate_sha256','coordinate_set_sha256','reviewed_live_ref_snapshot_sha256','patterns','reviewed_prior_internal_refs'):
            hh=copy.deepcopy(h);hh[key]=0
            with self.assertRaises((ValueError,TypeError,KeyError)):verify_reports(p,raw(hh),raw(b),raw(refs))
        with tempfile.TemporaryDirectory() as td:
            rood=Path(td).resolve()/'never'
            for changes in ({'refs/heads/main':PUB,C.CLAIM_REF:MARK},{'refs/heads/main':PUB,'refs/heads/i3-dev-unknown-consumed-once':MARK},
                            {'refs/heads/main':PUB,'refs/heads/another':'f'*40},{'refs/heads/main':PUB,C.STOPS[1]['forbidden_originals_ref']:'f'*40}):
                with self.assertRaises((ValueError,TypeError,KeyError,PermissionError)):
                    prepare(raw(p),raw(h),raw(b),raw(refs),ref_bytes(refs|changes),PUB,HEAD,1,1,{'fake-pin':'a'*64},rood)
                self.assertFalse(rood.exists())
    def test_cold_error_and_stopped_root_contract(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td).resolve()/'root';root.mkdir()
            with self.assertRaises(ValueError):seal(root,{},writer_stopped=False)
            self.assertEqual(seal(root,{},writer_stopped=True)['cold_status'],'COLD_REJECTED_PRESERVE_RAW_NO_RETRY')
            self.assertFalse((root/'COLD_REPORT.json').exists())
            self.assertTrue((root/'COLD_ERROR.json').is_file())
    def test_pre_native_remote_failure_does_not_create_root_or_retry_runner(self):
        p=self.plan;h,b,refs=fabricated_reports(p)
        with tempfile.TemporaryDirectory() as td:
            base=Path(td).resolve();root=base/'not_launched'
            br,dr,mr=prepare(raw(p),raw(h),raw(b),raw(refs),ref_bytes(refs|{'refs/heads/main':PUB}),PUB,HEAD,1,1,{'fake-pin':'a'*64},root)
            paths=[base/x for x in ('PLAN.json','BINDING.json','EXCLUSION_DELTA.json','CONSUMED_ONCE.json')]
            for path,data in zip(paths,(raw(p),br,dr,mr)):path.write_bytes(data)
            fail=subprocess.CalledProcessError(128,['git','ls-remote'],stderr=b'The requested URL returned error: 503')
            with patch.object(T,'validate_plan_shape'),patch.object(T,'verify_remote_marker',side_effect=fail) as remote:
                with self.assertRaises(subprocess.CalledProcessError):T.execute(*paths,MARK,root)
                remote.assert_called_once()
            self.assertFalse(root.exists());self.assertFalse(Path(str(root)+'.preflight-git').exists())
    def test_inventory_upper_bound(self):
        self.assertTrue(allowed(Path('unit-63/ORIGINAL.json.gz')))
        self.assertTrue(allowed(Path('unit-127/ORIGINAL.json.gz')))
        self.assertFalse(allowed(Path('unit-128/ORIGINAL.json.gz')))
        self.assertFalse(allowed(Path('unit-63/'+('a'*64)+'/other.json')))
    def test_git_preflight_exact_refs_and_path(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td).resolve();src=p/'src';src.mkdir()
            def gg(*args):return subprocess.check_output(['git','-C',str(src),*args],stderr=subprocess.DEVNULL).decode().strip()
            gg('init','-b','main');gg('config','user.email','fixture@example.invalid');gg('config','user.name','fixture')
            (src/'published.txt').write_text('published');gg('add','.');gg('commit','-m','published');pub=gg('rev-parse','HEAD')
            gg('checkout','-b',C.CLAIM_REF.removeprefix('refs/heads/'))
            (src/'marker.txt').write_text('consumed');gg('add','.');gg('commit','-m','marker');mark=gg('rev-parse','HEAD')
            refs={'refs/heads/main':pub}
            with patch.object(T,'URL',src.as_uri()),patch.object(T,'prior_refs',return_value={}):
                root=p/'not_launched'
                gitroot=T.fetch_exact(root,mark,pub,refs)
                self.assertFalse(root.exists())
                self.assertEqual(T.read_tree_blob(gitroot,mark,'marker.txt'),b'consumed')
                with self.assertRaises((ValueError,TypeError,KeyError)):T.fetch_exact(root,mark,pub,refs)
                with self.assertRaises((ValueError,TypeError,KeyError)):T.read_tree_blob(gitroot,mark,'../marker.txt')

    def test_consumed_stop_not_a_native_result(self):
        from tools import i3_internal_thirty_two_dev_ledger as L
        registry=Path(L.__file__).resolve().parents[1]/'docs/research/studies/i3-internal-thirty-two-cohort-three-stops-ledger-20270101/REGISTRY.json'
        raw_registry=registry.read_bytes()
        self.assertEqual(C.h(raw_registry),L.REGISTRY_SHA)
        v=json.loads(raw_registry)
        self.assertEqual(v['stopped_reservations'],C.STOPS)
        self.assertEqual(v['known_consumed_coords'],6064)
        self.assertEqual(v['expected_totals']['studies'],32)
        refs=prior_refs();self.assertEqual(len(refs),70)
        for stopped in C.STOPS:
            self.assertEqual(refs[stopped['claim_ref']],stopped['claim_commit'])
            self.assertEqual(refs[stopped['stop_ref']],stopped['stop_commit'])
            self.assertNotIn(stopped['forbidden_originals_ref'],refs)
            self.assertEqual((stopped['native_lives'],stopped['motor_ticks']),(0,0))
            self.assertIn(stopped['consumed_coordinates'],(160,320))
        with self.assertRaises(ValueError):verify_arrival(lambda p:b'{}',set())
        p=self.plan;h,b,refs=fabricated_reports(p);b['stopped_reservations']=[]
        with self.assertRaises(ValueError):verify_reports(p,raw(h),raw(b),raw(refs))

    def test_shared_preclaim_and_runner_handoff_byte_roundtrip(self):
        from tools.i3_hydration_load_v2_dev.marker_handoff import writer,expected_from_inputs,read
        from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev.launch_gate import review_bytes
        p=self.plan;h,b,refs=fabricated_reports(p)
        with tempfile.TemporaryDirectory() as td:
            root=Path(td).resolve()/'not_launched';handoff=root.parent/'EXPECTED_MARKER.json'
            br,dr,mr=prepare(raw(p),raw(h),raw(b),raw(refs),ref_bytes(refs|{'refs/heads/main':PUB}),PUB,HEAD,1,1,{'fake-pin':'a'*64},root)
            expected=expected_from_inputs(MARK,raw(p),br,dr,mr)
            writer(handoff,expected)
            self.assertEqual(read(handoff),expected)
            self.assertTrue(handoff.read_bytes().endswith(b'\n'))
            a=review_bytes(handoff,MARK,root,raw(p),br,dr,mr,{'fake-pin':'a'*64})
            self.assertEqual(a[0],expected);self.assertFalse(root.exists())
            with self.assertRaises(ValueError):writer(handoff,expected)
            raw_good=handoff.read_bytes()
            # Exact historical failure recreated only in disposable software fixture.
            handoff.write_bytes(raw_good[:-1])
            with self.assertRaises(ValueError):review_bytes(handoff,MARK,root,raw(p),br,dr,mr,{'fake-pin':'a'*64})
            handoff.write_bytes(raw_good)
            with self.assertRaises(ValueError):review_bytes(handoff,MARK,root,raw(p),br,dr,mr+b'x',{'fake-pin':'a'*64})
            handoff.chmod(0o644)
            with self.assertRaises(ValueError):read(handoff)
            self.assertFalse(root.exists())

    def test_operator_preclaim_and_runner_share_actual_file_gate_fixture_only(self):
        from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev import operator_preclaim as O,operator_runner as U,launch_gate as G
        p=self.plan;h,b,refs=fabricated_reports(p)
        with tempfile.TemporaryDirectory() as td:
            repo=Path(td).resolve()/'repo';repo.mkdir();claim=Path(td).resolve()/'claim';claim.mkdir()
            root=Path(td).resolve()/'not_launched';(claim/'claim-prep').mkdir()
            br,dr,mr=prepare(raw(p),raw(h),raw(b),raw(refs),ref_bytes(refs|{'refs/heads/main':PUB}),PUB,HEAD,1,1,{'fake-pin':'a'*64},root)
            study=repo/C.STUDY;study.mkdir(parents=True)
            (study/'PLAN.json').write_bytes(raw(p))
            files=[]
            for n,data in (('BINDING.json',br),('EXCLUSION_DELTA.json',dr),('CONSUMED_ONCE.json',mr)):
                (claim/'claim-prep'/n).write_bytes(data)
                files.append({'path':C.STUDY+'/'+n,'relative':n,'sha':'b'*40,'sha256':C.h(data),'bytes':len(data)})
            before=refs|{'refs/heads/main':PUB}
            (claim/'CURRENT_REFS_AFTER.txt').write_bytes(ref_bytes(before))
            tree='c'*40
            (claim/'LOCAL_MARKER_TREE.json').write_bytes(raw({'status':'LOCAL_MARKER_TREE_VERIFIED_NO_RESERVATION','parent':PUB,'tree_sha':tree,'files':files}))
            def response(url):
                if '/git/commits/' in url:return {'sha':MARK,'tree':{'sha':tree},'parents':[{'sha':PUB}]}
                if '/compare/' in url:return {'ahead_by':1,'behind_by':0,'files':[{'filename':f['path'],'status':'added','sha':f['sha']} for f in files]}
                if url.endswith('/rate_limit'):return {'resources':{'core':{'remaining':60}}}
                raise AssertionError(url)
            live=[before]
            def git(args,**kw):
                if 'ls-remote' in args:return ref_bytes(live[0])
                if 'rev-parse' in args:return (PUB+'\n').encode()
                if 'status' in args:return b''
                raise AssertionError(args)
            cwd=Path.cwd()
            try:
                os.chdir(repo)
                with patch.object(O,'get',side_effect=response),patch.object(O,'verify_ci',side_effect=lambda *a:a[-1]),patch.object(O,'validate_plan_shape'),patch.object(G,'validate_plan_shape'),patch.object(O,'pins',return_value={'fake-pin':'a'*64}),patch.object(G,'pins',return_value={'fake-pin':'a'*64}),patch.object(O.subprocess,'check_output',side_effect=git),patch.object(O,'read_remote_refs',side_effect=lambda:ref_bytes(live[0])),patch.object(U,'read_remote_refs',side_effect=lambda:ref_bytes(live[0])):
                    # A denied exact CI request must fail before marker/handoff creation.
                    from urllib.error import HTTPError
                    with patch.object(O,'verify_ci',side_effect=HTTPError('https://api.github.com/example',403,'Forbidden',{},None)) as denied:
                        with self.assertRaises(HTTPError):O.verify(claim,root,MARK)
                        self.assertEqual(denied.call_count,1)
                        self.assertFalse((claim/'EXPECTED_MARKER.json').exists())
                        self.assertFalse((claim/'RUNNER_ONCE_ENTERED.json').exists())
                        self.assertFalse(root.exists())
                    prereq=O.verify(claim,root,MARK)
                    self.assertEqual(prereq['status'],'PRECLAIM_CANONICAL_HANDOFF_AND_SHARED_LOCAL_GATE_VERIFIED_NOT_CONSUMED')
                    self.assertTrue(prereq['pre_reservation_ci']['runner_ci_verification_still_required'])
                    (claim/'PRECLAIM_RESULT.json').write_bytes(raw(prereq));(claim/'PRECLAIM_RESULT.json').chmod(0o600)
                    def token(v):
                        ar={'status':'REMOTE_MARKER_CREATED_ONCE_AND_REFS_VERIFIED','marker_commit':MARK,'preclaim_result_sha256':C.h(raw(v)),'expected_marker_sha256':C.h((claim/'EXPECTED_MARKER.json').read_bytes())}
                        (claim/'LAUNCH_AUTHORIZATION.json').write_bytes(raw(ar));(claim/'LAUNCH_AUTHORIZATION.json').chmod(0o600)
                    token(prereq)
                    self.assertFalse(root.exists())
                    self.assertFalse((claim/'RUNNER_ONCE_ENTERED.json').exists())
                    live[0]=before|{C.CLAIM_REF:MARK}
                    # No native run: mocked actual entry confirms single invocation
                    # only after the actual common handoff reader passes.
                    with patch.object(U,'execute',return_value=['synthetic-only']) as run:
                        damaged=copy.deepcopy(prereq);damaged['pre_reservation_ci']['source']['tree']='0'*40
                        (claim/'PRECLAIM_RESULT.json').write_bytes(raw(damaged))
                        # First reject changed bytes with stale authorization, then
                        # reject a self-consistent token over a false CI witness.
                        with self.assertRaises(ValueError):U.run(claim,root,MARK)
                        token(damaged)
                        with self.assertRaises(ValueError):U.run(claim,root,MARK)
                        self.assertEqual(run.call_count,0)
                        self.assertFalse((claim/'RUNNER_ONCE_ENTERED.json').exists())
                        (claim/'PRECLAIM_RESULT.json').write_bytes(raw(prereq));token(prereq)
                        self.assertEqual(U.run(claim,root,MARK),['synthetic-only'])
                        self.assertEqual(run.call_count,1)
                        self.assertTrue((claim/'RUNNER_ONCE_ENTERED.json').exists())
                        with self.assertRaises(FileExistsError):U.run(claim,root,MARK)
                        self.assertEqual(run.call_count,1)
                    self.assertFalse(root.exists())
            finally:os.chdir(cwd)

class UnqualifiedSource(unittest.TestCase):
    def test_source_lock_absent_refuses_before_source_snapshot(self):
        from tools.i3_origin_personal_perceptual_gap_two_stationary_stronger_dev import plan as P
        with patch.object(P,'SOURCE_LOCK',None),patch.object(P,'source_snapshot',side_effect=AssertionError('source snapshot must not run')):
            with self.assertRaises(ValueError):P.build_plan(BASE)

if __name__=='__main__':unittest.main()
