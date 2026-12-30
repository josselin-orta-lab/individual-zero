from dataclasses import asdict,replace
from pathlib import Path
from tempfile import TemporaryDirectory
from concurrent.futures import ThreadPoolExecutor
from unittest import TestCase
from tools.i3_optional_acquisition_dev.native_admission_fixture import Review,LocalEntry,inspect,PROTOCOL,project_native_manifest
from tools.i3_optional_acquisition_dev.bound_gate import digest

def review():
    return Review('1'*64,'2'*64,'3'*64,'4'*40,'5'*40,'6'*64,0,100,200,300,'7'*64,'8'*64,32,'dev_personal_transition_visible_v1')

class NativeAdmissionFixture(TestCase):
    def setUp(self):
        self.temp=TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name).resolve();self.r=review();self.sha=digest(asdict(self.r))
    def entry(self,r=None):
        r=r or self.r;return LocalEntry(self.root,r,digest(asdict(r)))
    def test_exact_identity_and_cold(self):
        result=self.entry().enter(self.r.runtime_identity())
        self.assertEqual(inspect(self.root,self.r,self.sha)['entry_sha256'],result['entry_sha256'])
        self.assertEqual(result['entry']['native_life'],'NOT_RUN')
    def test_all_runtime_fields_and_type_changes_rejected(self):
        for k in self.r.runtime_identity():
            with self.subTest(k=k):
                bad=self.r.runtime_identity();bad[k]=None
                with self.assertRaises(PermissionError):self.entry().enter(bad)
        self.assertEqual(list(self.root.iterdir()),[])
    def test_external_review_binding_every_field(self):
        for k in ('allocation_sha256','exclusion_sha256','binding_sha256','marker_commit','source_commit','source_sha256','arm_index','world_seed','genome_seed','life_seed','world_sha256','genome_sha256','horizon','policy'):
            with self.subTest(k=k):
                old=getattr(self.r,k);new=(old+1 if type(old) is int else 'dev_personal_transition_masked_v1' if k=='policy' else '9'*len(old))
                with self.assertRaises(PermissionError):LocalEntry(self.root,replace(self.r,**{k:new}),self.sha)
    def test_reference_scientific_and_bool_coordinates_rejected(self):
        for kwargs in ({'policy':'reference'},{'protocol':'STAGE2'},{'life_seed':True},{'horizon':65}):
            with self.assertRaises(PermissionError):replace(self.r,**kwargs)
    def test_same_object_and_independent_ticket_reject_repeat(self):
        t=self.entry();t.enter(self.r.runtime_identity())
        with self.assertRaises(PermissionError):t.enter(self.r.runtime_identity())
        with self.assertRaises(FileExistsError):self.entry().enter(self.r.runtime_identity())
    def test_mode_cannot_rekey_but_distinct_allocated_arm_can(self):
        self.entry().enter(self.r.runtime_identity());m=replace(self.r,policy='dev_personal_transition_masked_v1')
        with self.assertRaises(FileExistsError):self.entry(m).enter(m.runtime_identity())
        m=replace(m,arm_index=1);self.entry(m).enter(m.runtime_identity())
    def test_concurrent_exact_coordinate_one_entry(self):
        def run(_):
            try:self.entry().enter(self.r.runtime_identity());return 'entered'
            except FileExistsError:return 'consumed'
        with ThreadPoolExecutor(max_workers=2) as pool:out=list(pool.map(run,range(2)))
        self.assertCountEqual(out,['entered','consumed'])
    def test_crash_empty_directory_burns(self):
        (self.root/self.r.key()).mkdir(mode=0o700)
        self.assertEqual(inspect(self.root,self.r,self.sha)['status'],'EMPTY_CONSUMED_DIRECTORY_STOP')
        with self.assertRaises(FileExistsError):self.entry().enter(self.r.runtime_identity())
    def test_partial_claim_burns_and_tamper_rejected(self):
        self.entry().enter(self.r.runtime_identity());p=self.root/self.r.key()
        (p/'ENTERED.json').unlink()
        self.assertEqual(inspect(self.root,self.r,self.sha)['status'],'PARTIAL_CLAIM_STOP')
        (p/'CLAIM.json').write_text('{}\n')
        with self.assertRaises(PermissionError):inspect(self.root,self.r,self.sha)
    def test_actual_pre_world_manifest_projection_and_falsifiers(self):
        from copy import deepcopy
        from i3.runtime.provenance import build_manifest
        from i3.modules.world import WorldSpec
        from i3.modules.genome import midpoint
        from unittest.mock import patch
        spec=WorldSpec('synthetic-pre-world-manifest',3,2,(0,0),(80.,65.,45.,95.,90.))
        with patch('i3.modules.world.World',side_effect=AssertionError('World must not be constructed')):
            actual=build_manifest(midpoint(),spec,300,32,PROTOCOL)
            identity=project_native_manifest(actual,self.r.policy)
        r=replace(self.r,**identity);self.entry(r).enter(identity)
        self.assertEqual(inspect(self.root,r,digest(asdict(r)))['status'],'ENTRY_BOUNDARY_FIXTURE_VERIFIED')
        for change in ('source-file','dirty','world','seed-bool','protocol'):
            m=deepcopy(actual)
            if change=='source-file':m['source']['files'][next(iter(m['source']['files']))]='0'*64
            elif change=='dirty':m['source']['working_tree_dirty']=True
            elif change=='world':m['world']['width']+=1
            elif change=='seed-bool':m['life_seed']=True
            else:m['protocol']='NOT_INTERNAL_DEV'
            with self.subTest(change=change),self.assertRaises(PermissionError):project_native_manifest(m,self.r.policy)

    def test_numeric_type_alteration_not_python_equality(self):
        import json
        from tools.i3_optional_acquisition_dev.bound_gate import canon
        self.entry().enter(self.r.runtime_identity());path=self.root/self.r.key()/'ENTERED.json'
        entry=json.loads(path.read_bytes());entry['actual_identity']['life_seed']=300.0
        path.write_bytes(canon(entry)+b'\n')
        with self.assertRaises(PermissionError):inspect(self.root,self.r,self.sha)
