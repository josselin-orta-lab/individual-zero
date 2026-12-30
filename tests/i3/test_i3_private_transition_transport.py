"""Transport contract fixtures; all remote authority simulated, no native life."""
from unittest import TestCase
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
from copy import deepcopy
import json
from tools.i3_private_transition_dev import plan as pm,transport as tr
from tools.i3_private_transition_dev.contract import *
from tools.i3_private_transition_dev.verify import verify
from tools.i3_private_transition_dev.prior import PRIOR
from tools.i3_private_transition_dev.scan_history import BUNDLE
from tools.i3_private_transition_dev.scan_prior_payload import INVENTORY
from tools.i3_private_transition_dev.prepare_claim import prepare,PREREG_REF,compare_ref_delta,HISTORY_REFS

def mock_plan():
    lock={'source_commit':'a'*40,'source_sha256':SOURCE_SHA,'engine_files':ENGINE_FILES,'ci_head':'b'*40,'ci_run':123,'ci_tree':'c'*40}
    src={'git_head':lock['source_commit'],'sha256':SOURCE_SHA,'files':{str(i):'x' for i in range(ENGINE_FILES)},'working_tree_dirty':False}
    with patch.object(pm,'source_snapshot',return_value=src),patch.object(pm.platform,'python_version',return_value='3.12.16'),patch.object(pm.platform,'python_implementation',return_value='CPython'):
        return pm.build_plan(lock)

def mock_bundle(root):
    p=mock_plan();pr=canon(p)+b'\n';cp=digest(sorted(coordinate_set(p['units'])))
    oldrefs={r['claim_ref']:r['consumed_commit'] for r in PRIOR}|{r['originals_ref']:r['original_commit'] for r in PRIOR}|{'refs/heads/main':p['source_lock']['source_commit']}
    newrefs=oldrefs|{'refs/heads/main':'f'*40,PREREG_REF:'1'*40}
    old_raw=canon(oldrefs)+b'\n'
    new_raw=''.join(v+'\t'+k+'\n' for k,v in sorted(newrefs.items())).encode()
    hist={'status':'NO_MATCH_REVIEWED_HISTORY','candidate_plan_sha256':h(pr),'candidate_numbers':80,'candidate_numbers_sha256':cp,'matching_blob_ids':[],'global_freshness':'NOT_ESTABLISHED','historical_bundle_sha256':BUNDLE,'reviewed_live_ref_snapshot_sha256':h(canon(oldrefs)),'patterns':400,'reviewed_live_refs':len(oldrefs),'reachable_objects':37024,'blob_count':11456,'blob_bytes':272264948}
    pay={'status':'NO_MATCH_IN_EXACT_RESTORED_PREVIOUS_TWELVE','candidate_plan_sha256':h(pr),'candidate_numbers':80,'candidate_numbers_sha256':cp,'prior_numeric_coordinates':464,'decoded_originals':256,'stored_files':960,'stored_bytes':16697206,'decoded_original_bytes':97328563,'matches':[],'global_freshness':'NOT_ESTABLISHED'}
    receipts=[]
    for i,old in enumerate(PRIOR):
        name=old['schema'].removeprefix('i3-native-').removesuffix('-dev-20261230/v1')
        entry={'study':name,'original_commit':old['original_commit'],'inventory_sha256':INVENTORY[name],'decoded_originals':old['units'],'stored_files':960 if i==0 else 0,'stored_bytes':16697206 if i==0 else 0,'decoded_original_bytes':97328563 if i==0 else 0}
        receipts.append(entry)
    pay['inventory_receipts']=receipts
    hr,rr=canon(hist)+b'\n',canon(pay)+b'\n';pins={'synthetic-only.py':'d'*64}
    br,dr,mr=prepare(pr,hr,rr,old_raw,new_raw,'f'*40,'1'*40,456,789,pins,root);commit='2'*40
    ext={'marker_commit':commit,'plan_sha256':h(pr),'marker_sha256':h(mr),'binding_sha256':h(br),'delta_sha256':h(dr)}
    return p,pr,br,dr,mr,commit,pins,hr,rr,ext,old_raw,newrefs

class PrivateTransportContract(TestCase):
    def setUp(self):
        self.temp=TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name).resolve()/'new-root'
        self.p,self.pr,self.br,self.dr,self.mr,self.commit,self.pins,self.hr,self.rr,self.ext,self.old_raw,self.newrefs=mock_bundle(self.root)
    def test_exact_shape_coordinates_and_actual_spec_rebuild_no_life(self):
        self.assertEqual(len(check_plan(self.p)),80);self.assertEqual(sum(r['distinct_numeric_coordinates'] for r in PRIOR),464)
        for u in self.p['units']:pm.spec_from_unit(u)
        review=review_for(self.p,self.p['units'][0],self.commit,self.pr,self.br,self.dr)
        self.assertEqual(review['marker_commit'],self.commit);self.assertEqual(review['allocation_sha256'],h(self.pr))
    def test_mutated_roster_and_binding_rejected(self):
        for mutation in ('seed','arm','world'):
            p=deepcopy(self.p)
            if mutation=='seed':p['units'][1]['life_seed']+=1
            elif mutation=='arm':p['units'][1]['arm']=p['units'][0]['arm']
            else:p['units'][0]['world']['width']+=1
            with self.subTest(mutation=mutation),self.assertRaises(ValueError):check_plan(p)
        with self.assertRaises(ValueError):validate_binding(self.p,self.pr,self.br,self.dr,self.pins,self.root/'wrong')
        self.assertEqual(validate_binding(self.p,self.pr,self.br,self.dr,self.pins,self.root)[0]['source_commit'],self.p['source_lock']['source_commit'])
    def test_mock_remote_marker_binding_dual_ci_and_reports(self):
        pub=json.loads(self.br)['prereg_commit']
        def get(path):
            if path.startswith('/git/ref/'):return {'ref':CLAIM_REF,'object':{'sha':self.commit,'type':'commit'}}
            if path.startswith('/git/commits/'):return {'sha':self.commit,'parents':[{'sha':pub}]}
            if path=='/pulls/789':return {'number':789,'state':'closed','merged':True,'merge_commit_sha':pub,'head':{'sha':'1'*40,'ref':PREREG_REF.removeprefix('refs/heads/')},'base':{'ref':'main','repo':{'full_name':tr.REPO}}}
            if path.startswith('/compare/'):return {'ahead_by':1,'behind_by':0,'files':[{'filename':x,'status':'added'} for x in (tr.MARKER,tr.BINDING,tr.DELTA)]}
            raise AssertionError(path)
        # Pins are a fake file for this isolated contract fixture.
        raw_pin=b'synthetic transport';self.pins={'fake.py':h(raw_pin)}
        b=json.loads(self.br);b['transport_pins']=self.pins;self.br=canon(b)+b'\n';self.mr=canon(marker_payload(self.p,self.pr,self.br,self.dr,self.pins,self.root))+b'\n'
        files={tr.MARKER:self.mr,tr.BINDING:self.br,tr.DELTA:self.dr,tr.PLAN_PATH:self.pr,tr.HISTORY:self.hr,tr.PAYLOAD:self.rr,HISTORY_REFS:self.old_raw,'fake.py':raw_pin}
        with patch.object(tr,'get',side_effect=get),patch.object(tr,'read_remote',side_effect=lambda path,commit:files[path]),patch.object(tr,'verify_ci') as ci,patch.object(tr,'check_prior',return_value={}),patch.object(tr,'live_refs',return_value=self.newrefs):
            tr.verify_remote_marker(self.p,self.pr,self.br,self.dr,self.mr,self.commit,self.root,self.pins)
            self.assertEqual(ci.call_count,2)
            files[tr.MARKER]=b'invalid'
            with self.assertRaises(ValueError):tr.verify_remote_marker(self.p,self.pr,self.br,self.dr,self.mr,self.commit,self.root,self.pins)
        self.assertFalse(self.root.exists())
    def test_execute_never_creates_workroot_on_failed_remote_proof(self):
        d=self.root.parent
        for n,b in [('plan',self.pr),('binding',self.br),('delta',self.dr),('marker',self.mr)]:(d/n).write_bytes(b)
        with patch.object(tr,'validate_plan_shape'),patch.object(tr,'pins',return_value=self.pins),patch.object(tr,'verify_remote_marker',side_effect=ValueError('synthetic denied remote proof')):
            with self.assertRaises(ValueError):tr.execute(d/'plan',d/'binding',d/'delta',d/'marker',self.commit,self.root)
        self.assertFalse(self.root.exists())
    def test_cold_unentered_and_partial_prefix_external_binding_only(self):
        self.root.mkdir()
        for n,b in [('PLAN.json',self.pr),('BINDING.json',self.br),('EXCLUSION_DELTA.json',self.dr),('REMOTE_MARKER.json',self.mr),('REMOTE_COMMIT.txt',(self.commit+'\n').encode())]:(self.root/n).write_bytes(b)
        report=verify(self.root,self.ext);self.assertEqual(report['status'],'DEV_INCOMPLETE_STOP_NO_RETRY');self.assertEqual(report['sealed'],0)
        x=self.root/'unit-00';x.mkdir();(x/'ATTEMPT_ENTERED.json').write_bytes(canon(self.p['units'][0])+b'\n')
        report=verify(self.root,self.ext);self.assertEqual(report['partial_originals'][0]['status'],'ATTEMPT_ENTERED')
        bad=deepcopy(self.ext);bad['marker_sha256']='0'*64
        with self.assertRaises(ValueError):verify(self.root,bad)
        (self.root/'unit-02').mkdir()
        with self.assertRaises(ValueError):verify(self.root,self.ext)
    def test_ci_rejects_nonfirst_attempt_or_skipped_required_job(self):
        head='a'*40;commit='b'*40;tree='c'*40;ci={'id':123,'head_sha':head,'event':'pull_request','status':'completed','conclusion':'success','name':'I3 proposal software checks','run_attempt':1,'repository':{'full_name':tr.REPO}}
        jobs={'total_count':2,'jobs':[{'name':f'I3 software (Python {v})','status':'completed','conclusion':'success'} for v in ('3.11','3.12')]}
        def get(p):
            if p=='/actions/runs/123':return ci
            if 'jobs?' in p:return jobs
            return {'sha':p.rsplit('/',1)[1],'tree':{'sha':tree}}
        with patch.object(tr,'get',side_effect=get):
            self.assertEqual(tr.verify_ci(123,head,commit,tree),tree)
            ci['run_attempt']=2
            with self.assertRaises(ValueError):tr.verify_ci(123,head,commit,tree)
            ci['run_attempt']=1;jobs['jobs'][1]['conclusion']='skipped'
            with self.assertRaises(ValueError):tr.verify_ci(123,head,commit,tree)
    def test_exact_ref_delta_rejects_unreviewed_branch_or_operational_claim(self):
        old=json.loads(self.old_raw);current=deepcopy(self.newrefs)
        self.assertEqual(len(compare_ref_delta(old,current,self.p['source_lock']['source_commit'],'f'*40,'1'*40)),2)
        deleted=deepcopy(current);deleted.pop(PREREG_REF)
        self.assertEqual(len(compare_ref_delta(old,deleted,self.p['source_lock']['source_commit'],'f'*40,'1'*40)),1)
        for k in ('refs/heads/unrelated','refs/heads/i3-dev-unknown-consumed-once','refs/heads/i3-dev-unknown-originals'):
            bad=current|{k:'6'*40}
            with self.subTest(k=k),self.assertRaises(ValueError):compare_ref_delta(old,bad,self.p['source_lock']['source_commit'],'f'*40,'1'*40)
        mutated=current|{PRIOR[0]['claim_ref']:'7'*40}
        with self.assertRaises(ValueError):compare_ref_delta(old,mutated,self.p['source_lock']['source_commit'],'f'*40,'1'*40)
    def test_inventory_preserves_incomplete_original_root_without_overwrite(self):
        from tools.i3_private_transition_dev.inventory import seal
        self.root.mkdir()
        for n,b in [('PLAN.json',self.pr),('BINDING.json',self.br),('EXCLUSION_DELTA.json',self.dr),('REMOTE_MARKER.json',self.mr),('REMOTE_COMMIT.txt',(self.commit+'\n').encode())]:(self.root/n).write_bytes(b)
        with self.assertRaises(ValueError):seal(self.root,self.ext,writer_stopped=False)
        out=seal(self.root,self.ext,writer_stopped=True)
        self.assertEqual(out['cold_status'],'DEV_INCOMPLETE_STOP_NO_RETRY');self.assertEqual(out['stored_files'],7)
        inv=json.loads((self.root/'CUSTODY_INVENTORY.json').read_bytes());self.assertEqual(len(inv['files']),6);self.assertEqual(h((self.root/'CUSTODY_INVENTORY.json').read_bytes()),out['inventory_sha256'])
        with self.assertRaises(ValueError):seal(self.root,self.ext,writer_stopped=True)
    def test_inventory_cold_rejection_and_unsafe_member(self):
        from tools.i3_private_transition_dev.inventory import seal
        self.root.mkdir()
        for n,b in [('PLAN.json',self.pr),('BINDING.json',self.br),('EXCLUSION_DELTA.json',self.dr),('REMOTE_MARKER.json',self.mr),('REMOTE_COMMIT.txt',(self.commit+'\n').encode())]:(self.root/n).write_bytes(b)
        (self.root/'unexpected.txt').write_text('not original')
        with self.assertRaises(ValueError):seal(self.root,self.ext,writer_stopped=True)
        (self.root/'unexpected.txt').unlink()
        bad=self.ext|{'marker_sha256':'0'*64}
        result=seal(self.root,bad,writer_stopped=True)
        self.assertEqual(result['cold_status'],'COLD_REJECTED_PRESERVE_RAW_NO_RETRY');self.assertTrue((self.root/'COLD_ERROR.json').is_file());self.assertFalse((self.root/'COLD_REPORT.json').exists())
