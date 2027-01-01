"""Prospective origin arrival parity binding and Git custody tests; no native life."""
import copy
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev import contract as C
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev.stops import summary
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev.design import design
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev.prepare_claim import prepare,verify_reports,prior_refs,candidate_bytes
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev.scan_payload import candidate,patterns
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev.verify import verify
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev.inventory import seal,allowed
from tools.i3_internal_dev_ledger import strict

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
    h={'schema':'i3-internal-dev-thirty-four-plus-four-stopped-history-review/v1','status':'NO_MATCH_REVIEWED_HISTORY_ONLY','candidate_sha256':cs,
       'coordinate_set_sha256':ns,'candidate_numbers':1600,'matching_blob_ids':[],'global_freshness':'NOT_ESTABLISHED',
       'historical_bundle_sha256':'bdc24bead0fc32fbc7d1e982ffa3ac130b16a135c6014c3a0e02036f0f4e399a',
       'reviewed_live_ref_snapshot_sha256':C.h(C.canon(refs)),'reviewed_live_refs':len(refs),'reviewed_prior_internal_refs':76,'reviewed_stopped_reservations':4,
       'scope':'FORENSIC_PLUS_VERIFIED_CURRENT_REFS_REACHABLE_GIT_ONLY_NOT_GLOBAL_OR_UNTRACKED_PAYLOAD',
       'forensic_bundle_heads':1,'reachable_objects':1,'blob_count':1,'blob_bytes':1,'patterns':len({v for n in coords for v in patterns(n)})}
    receipts=[{'study':r['study'],'original_commit':r['original_commit'],'inventory_sha256':r['inventory_sha256'],
              'stored_files':r['stored_files'],'stored_bytes':r['stored_bytes'],'decoded_originals':r['units'],
              'decoded_original_bytes':r['decoded_original_bytes']} for r in C.PRIOR]
    b={'schema':'i3-internal-dev-thirty-four-plus-four-stopped-payload-exclusion-review/v1','status':'NO_MATCH_REVIEWED_RESTORED_PAYLOADS_ONLY',
       'candidate_sha256':cs,'coordinate_set_sha256':ns,'candidate_numbers':1600,'prior_coordinates':8784,
       'totals':{'stored_files':14512,'stored_bytes':395536300,'decoded_originals':2688,'decoded_original_bytes':2244244998},
       'coordinate_conflicts':[],'matches':[],'global_freshness':'NOT_ESTABLISHED',
       'scope':'EXACT_THIRTY_FOUR_RESTORED_NATIVE_CORPORA_PLUS_FOUR_CONSUMED_STOPS_NOT_LIVE_GIT_OR_GLOBAL_FRESHNESS','receipts':receipts,'stopped_reservations':[summary(x) for x in C.STOPS]}
    return h,b,refs
def ref_bytes(refs):return ''.join(f'{v}\t{k}\n' for k,v in sorted(refs.items())).encode()
class OriginMarginalTransport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan=make_plan()
    def test_exact_design_and_coordinate_roster(self):
        p=self.plan
        self.assertEqual(len(C.check_plan(p)),1600)
        self.assertEqual(len(p['units']),640)
        self.assertEqual(p['design_sha256'],C.DESIGN_SHA)
        self.assertEqual(len({(u['root'],u['alternative'],u['stock_pattern'],u['block']) for u in p['units']}),40)
        self.assertEqual(len(C.PRIOR),34)
    def test_balanced_assignments_and_local_stock_prevalences(self):
        from collections import Counter
        from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev.schedule import PATTERNS
        from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev.schedule_structures import PROFILES,agreement
        self.assertEqual(Counter(u['stock_pattern'] for u in self.plan['units']),Counter({k:128 for k in PATTERNS}))
        groups={}
        for u in self.plan['units']:
            w=u['world'];water={tuple(k):v for k,v in w['water']}
            origin=[water[(1,0)]['stock']]+[x[3] for x in w['changes'] if x[2]==[1,0]][:47]
            alt=[water[(0,1)]['stock']]+[x[3] for x in w['changes'] if x[2]==[0,1]][:47]
            self.assertEqual(len(origin),48);self.assertEqual(len(alt),48)
            self.assertEqual([sum(origin[a:b]) for a,b in ((0,12),(12,30),(30,48))],[dict(zip('LNH',rates))[c] for rates,c in zip(((3,6,9),(5,9,13),(5,9,13)),PROFILES[u['stock_pattern']])])
            self.assertEqual(sum(alt),48 if u['alternative']=='persistent-alternative' else 24)
            g=groups.setdefault((u['block'],u['root'],u['alternative'],u['replicate']),{});g[u['stock_pattern']]=(origin,alt)
        self.assertEqual(len(groups),64)
        for g in groups.values():
            self.assertEqual(len(g),5);self.assertEqual(len({tuple(v[1]) for v in g.values()}),1);self.assertEqual(len({(agreement(v[0],1),agreement(v[0],3)) for v in g.values()}),1);self.assertEqual(len({agreement(v[0],2) for v in g.values()}),1)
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
            self.assertEqual((report['assigned'],report['sealed'],report['complete_pairs'],report['motor_ticks']),(640,0,0,0))
            self.assertEqual(len(report['strata']),40)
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
    def test_fourth_stop_cannot_be_omitted(self):
        p=self.plan;h,b,refs=fabricated_reports(p)
        self.assertEqual(len(p['prior_stopped_reservations']),4)
        self.assertEqual(len(prior_refs()),76)
        q=copy.deepcopy(b);q['stopped_reservations']=q['stopped_reservations'][:3]
        with self.assertRaises((ValueError,TypeError,KeyError)):verify_reports(p,raw(h),raw(q),raw(refs))
        q=copy.deepcopy(h);q['reviewed_stopped_reservations']=3
        with self.assertRaises((ValueError,TypeError,KeyError)):verify_reports(p,raw(q),raw(b),raw(refs))
    def test_inventory_upper_bound(self):
        self.assertTrue(allowed(Path('unit-639/ORIGINAL.json.gz')))
        self.assertFalse(allowed(Path('unit-640/ORIGINAL.json.gz')))
if __name__=='__main__':unittest.main()
