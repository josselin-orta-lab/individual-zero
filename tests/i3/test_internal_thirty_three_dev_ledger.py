"""Static custody and readout contracts; no native execution or external archives in CI."""
import os,subprocess,sys,tempfile,unittest
from pathlib import Path
from tools import i3_internal_thirty_three_dev_ledger as V
from tools import i3_internal_dev_ledger as L
ROOT=Path(V.__file__).resolve().parents[1]
DOC=ROOT/V.HERE
class ThirtyThreeLedger(unittest.TestCase):
    def setUp(self):
        self.reg=L.strict(L.read(DOC/'REGISTRY.json'))
        self.report=L.strict(L.read(DOC/'COHORT_LEDGER.json'))
    def test_exact_registry_and_prior_pins(self):
        self.assertEqual(L.h(L.read(DOC/'REGISTRY.json')),V.REGISTRY_SHA)
        self.assertEqual(self.report['registry_sha256'],V.REGISTRY_SHA)
        for name,key in [('REGISTRY.json','thirty_two_registry_sha256'),('COHORT_LEDGER.json','thirty_two_report_sha256')]:
            self.assertEqual(self.reg[key],L.h(L.read(ROOT/V.PREV/name)))
        self.assertEqual(self.reg['thirty_two_verifier_sha256'],L.h(L.read(ROOT/'tools/i3_internal_thirty_two_dev_ledger.py')))
    def test_totals_and_three_stops(self):
        t=self.report['totals'];self.assertEqual(t,self.reg['expected_totals'])
        self.assertEqual((t['studies'],t['assigned'],t['motor_ticks'],t['paired_seed_count'],t['numeric_study_coordinates']),(33,2368,107392,1104,5744))
        self.assertEqual((t['original_files'],t['original_bytes']),(12744,342463075))
        stops=self.report['stopped_reservations'];self.assertEqual(len(stops),3)
        self.assertTrue(all(x['native_lives']==x['motor_ticks']==0 for x in stops));self.assertEqual(sum(x['consumed_coordinates'] for x in stops),640)
        self.assertEqual(self.report['known_consumed_coordinates'],6384)
        self.assertEqual(self.report['combined_gate'],'NONE');self.assertEqual(self.report['scientific_verdict'],'NOT_ISSUED');self.assertEqual(self.report['external_independence'],'NOT_ESTABLISHED')
    def test_prior_rows_not_changed(self):
        prior=L.strict(L.read(ROOT/V.PREV/'COHORT_LEDGER.json'))
        self.assertEqual(sum(len(self.report[k]) for k in V.CATEGORIES),32)
        for k in V.CATEGORIES:self.assertEqual(self.report[k],prior[k])
        self.assertEqual(self.report['stopped_reservations'],prior['stopped_reservations'])
    def test_native_scope_and_digest(self):
        s=self.report['personal_perceptual_gap_two_stationary_stronger_signal_studies'][0];n=self.reg['additional_study']
        self.assertEqual((s['assigned'],s['sealed'],s['paired_seeds'],s['motor_ticks']),(128,128,64,6144))
        for k in ('plan_sha256','cold_sha256','cross_version_cold','readout_sha256','actual_work_sha256','funnel_sha256'):self.assertEqual(s[k],n[k])
        self.assertEqual(s['custody']['inventory_sha256'],n['inventory_sha256']);self.assertEqual((s['custody']['files'],s['custody']['bytes'],s['decoded_original_bytes']),(712,21220177,118056106))
        raw=L.read(DOC/'GAP_TWO_STATIONARY_STRONGER_PAIRED_READOUT.json');w=L.strict(raw)
        self.assertEqual(L.h(raw),n['readout_sha256']);self.assertEqual(w['cells'],s['cells']);self.assertEqual(w['total_measured_rows'],291)
        self.assertEqual(s['dev_status'],'DEV_PERCEPTUAL_FEEDBACK_PARITY_AND_PERSONAL_COVERAGE_PASS');self.assertTrue(w['coverage_only_all_four'])
        cells=[x['primary_post_both_same_segment_gap2'] for x in w['cells']]
        self.assertEqual(sum(x['measured_queries'] for x in cells),135)
        self.assertEqual(sum(x['paid_returns'] for x in cells),105)
        self.assertEqual(sum(x['engineering_feedback_coverage'] for x in w['cells']),4)
        self.assertTrue(all(x['engineering_feedback_coverage']==(z['paid_returns']>=8 and z['paid_return_pairs']>=4) for x,z in zip(w['cells'],cells)))
    def test_ancillaries_not_causal(self):
        s=self.report['personal_perceptual_gap_two_stationary_stronger_signal_studies'][0];n=self.reg['additional_study']
        raw=L.read(DOC/'GAP_TWO_STATIONARY_STRONGER_ACTUAL_WORK.json');w=L.strict(raw)
        self.assertEqual(L.h(raw),n['actual_work_sha256']);self.assertEqual(w['one_arm_per_pair'],s['actual_work_one_arm_per_pair'])
        self.assertEqual(w['scope'],'ACTUAL_RECORDED_COMPONENT_BILL_NOT_NO_FEEDBACK_COUNTERFACTUAL_NOT_CAUSAL_OR_ADAPTIVE')
        a=w['one_arm_per_pair'];self.assertEqual((a['registered'],a['settled'],a['distinct_capture'],a['missing']),(291,231,229,59))
        self.assertEqual(a['total']['work'],{'cycles':2322,'memory_items':13099,'replays':0,'simulated_steps':0});self.assertEqual(a['total']['energy_exact'],'245299/5000');self.assertEqual(a['total']['vigilance_exact'],'1161/10')
        raw=L.read(DOC/'GAP_TWO_STATIONARY_STRONGER_FUNNEL.json');f=L.strict(raw);self.assertEqual(L.h(raw),n['funnel_sha256'])
        self.assertEqual(f['all_measured'],s['all_measured_funnel']);self.assertEqual(f['primary'],s['primary_funnel'])
        self.assertEqual(f['scope'],'PAID_TARGET_AND_REGISTRATION_SELECTION_NOT_CAUSAL_UNSETTLED_NOT_ERROR')
        self.assertEqual(f['primary']['categories'],{'REGISTERED_UNSETTLED_WITHOUT_PAID_TARGET': 30, 'SETTLED_PAID_PERSONAL': 105})
        self.assertEqual(f['all_measured']['categories'],{'REGISTERED_UNSETTLED_WITHOUT_PAID_TARGET': 60, 'SETTLED_PAID_PERSONAL': 231})
        self.assertEqual(w['scientific_verdict'],f['scientific_verdict']);self.assertEqual(f['scientific_verdict'],'NOT_ISSUED')
    def test_geometry_and_probe_ancillaries(self):
        n=self.reg['additional_study'];s=self.report['personal_perceptual_gap_two_stationary_stronger_signal_studies'][0]
        g=L.read(DOC/'GAP_TWO_STATIONARY_STRONGER_GEOMETRY.json');p=L.read(DOC/'GAP_TWO_STATIONARY_STRONGER_LAG2_PROBE.json');f=L.read(DOC/'GAP_TWO_STATIONARY_STRONGER_LAG2_PROBE_DEV_FILTER.json');a=L.read(DOC/'GAP_TWO_STATIONARY_STRONGER_PRIVILEGED_BENCHMARK.json')
        for raw,key in ((g,'geometry'),(p,'probe'),(f,'filter'),(a,'privileged')):self.assertEqual(L.h(raw),n[key+'_sha256'])
        gj,pj,fj,aj=map(L.strict,(g,p,f,a))
        self.assertEqual({x:gj[x] for x in ('all','primary','cells')},s['geometry'])
        self.assertEqual({x:pj[x] for x in ('all','primary','cells')},s['probe'])
        self.assertEqual({x:aj[x] for x in ('all','cells')},s['privileged_benchmark'])
        self.assertEqual((gj['all']['nominal_paid'],gj['all']['arrival_paid_availability'],gj['all']['nominal_only_paid'],gj['all']['arrival_only_paid']),(231,156,92,17))
        self.assertEqual((gj['primary']['nominal_paid'],gj['primary']['arrival_paid_availability']),(105,63))
        self.assertEqual(fj,s['filter']);self.assertEqual((fj['coverage_cells'],fj['beat_both_cells'],fj['required_cells']),(8,6,8))
        self.assertEqual(fj['status'],'DETACHED_GAIN_NOT_CONSISTENT_NO_ACTIVATION')
        self.assertEqual((pj['primary']['external_bit']['supported_label_rows'],pj['primary']['personal_bit']['supported_label_rows']),(135,105))
        self.assertEqual((aj['all']['external_bit']['all_primary_labels']['rows'],aj['all']['personal_bit']['all_primary_labels']['rows']),(135,105))
        self.assertTrue(all(x['scientific_verdict']=='NOT_ISSUED' for x in (gj,pj,fj,aj)))
    def test_public_git_raw_proof_not_rest_pass(self):
        n=self.reg['additional_study'];r=self.report['personal_perceptual_gap_two_stationary_stronger_signal_studies'][0];m=n['remote_custody_method'];raw=L.read(DOC/'PUBLIC_GIT_CUSTODY_RECEIPT.json');p=L.strict(raw)
        self.assertEqual(m,r['remote_custody_method']);self.assertEqual(m['scope'],'PUBLIC_GIT_FETCH_RAW_BYTES_PRE_AND_POST_REF_VERIFIED_REST_TREE_404_NOT_PASSED')
        self.assertEqual(L.h(raw),m['unreferenced_raw_proof_sha256']);self.assertEqual(L.h(raw),m['fresh_branch_proof_sha256'])
        self.assertEqual((p['status'],p['commit'],p['files'],p['bytes']),('FRESH_GIT_RESTORE_BYTE_HASH_VERIFIED',n['original_commit'],712,21220177))
    def test_source_pins(self):
        n=self.reg['additional_study'];self.assertTrue(set(n['transport_source_pins']).isdisjoint(n['source_pins']))
        for path,pin in n['transport_source_pins'].items():self.assertEqual(L.h(L.read(ROOT/path)),pin)
        script='''
import pathlib,sys,json
from tools import i3_internal_thirty_three_dev_ledger as V
repo=pathlib.Path.cwd()
assert not V.FORBIDDEN & set(sys.modules)
r=json.loads((repo/V.HERE/'REGISTRY.json').read_bytes())['additional_study']
V.T.source_pins(repo,r['source_pins'])
assert not V.FORBIDDEN & set(sys.modules)
'''
        env={**os.environ,'PYTHONPATH':str(ROOT/'src')+os.pathsep+str(ROOT)}
        run=subprocess.run([sys.executable,'-c',script],cwd=ROOT,env=env,capture_output=True,text=True,timeout=60)
        self.assertEqual(run.returncode,0,run.stdout+run.stderr)
    def test_wrong_registry_rejected_before_root_reads(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'reg.json';p.write_bytes(b'{}\n')
            with self.assertRaises((ValueError,PermissionError,AssertionError)):V.audit(ROOT,p,p,p,p,p,p)
    def test_missing_original_inventory_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises((FileNotFoundError,PermissionError,ValueError)):V.inventory(Path(d),self.reg['additional_study'],{'units':[]})
if __name__=='__main__':unittest.main()
