"""Static exact custody, prior chain, and detached filter; no native execution."""
import os,subprocess,sys,tempfile,unittest
from pathlib import Path
from tools import i3_internal_thirty_four_dev_ledger as V
from tools import i3_internal_dev_ledger as L
from tools.i3_origin_personal_perceptual_gap_two_retained_paid_dev import retention_filter
ROOT=Path(V.__file__).resolve().parents[1]
DOC=ROOT/V.HERE
class ThirtyFourLedger(unittest.TestCase):
    def setUp(self):
        self.reg=L.strict(L.read(DOC/'REGISTRY.json'))
        self.report=L.strict(L.read(DOC/'COHORT_LEDGER.json'))
    def test_exact_registry_and_prior_pins(self):
        self.assertEqual(L.h(L.read(DOC/'REGISTRY.json')),V.REGISTRY_SHA)
        self.assertEqual(self.report['registry_sha256'],V.REGISTRY_SHA)
        for name,key in [('REGISTRY.json','thirty_three_registry_sha256'),('COHORT_LEDGER.json','thirty_three_report_sha256')]:
            self.assertEqual(self.reg[key],L.h(L.read(ROOT/V.PREV/name)))
        self.assertEqual(self.reg['thirty_three_verifier_sha256'],L.h(L.read(ROOT/'tools/i3_internal_thirty_three_dev_ledger.py')))
    def test_totals_and_three_stops(self):
        t=self.report['totals'];self.assertEqual(t,self.reg['expected_totals'])
        self.assertEqual((t['studies'],t['assigned'],t['motor_ticks'],t['paired_seed_count'],t['numeric_study_coordinates']),(34,2688,122752,1264,6544))
        self.assertEqual((t['original_files'],t['original_bytes']),(14512,395536300))
        stops=self.report['stopped_reservations'];self.assertEqual(len(stops),3)
        self.assertTrue(all(x['native_lives']==x['motor_ticks']==0 for x in stops));self.assertEqual(sum(x['consumed_coordinates'] for x in stops),640)
        self.assertEqual(self.report['known_consumed_coordinates'],7184)
        self.assertEqual(self.report['combined_gate'],'NONE');self.assertEqual(self.report['scientific_verdict'],'NOT_ISSUED');self.assertEqual(self.report['external_independence'],'NOT_ESTABLISHED')
    def test_prior_rows_not_changed(self):
        prior=L.strict(L.read(ROOT/V.PREV/'COHORT_LEDGER.json'))
        self.assertEqual(sum(len(self.report[k]) for k in V.CATEGORIES),33)
        for k in V.CATEGORIES:self.assertEqual(self.report[k],prior[k])
        self.assertEqual(self.report['stopped_reservations'],prior['stopped_reservations'])
    def test_native_scope_and_digest(self):
        s=self.report['personal_perceptual_gap_two_retained_paid_studies'][0];n=self.reg['additional_study']
        self.assertEqual((s['assigned'],s['sealed'],s['paired_seeds'],s['motor_ticks']),(320,320,160,15360))
        for k in ('plan_sha256','cold_sha256','cross_version_cold','readout_sha256','actual_work_sha256','funnel_sha256'):self.assertEqual(s[k],n[k])
        self.assertEqual(s['custody']['inventory_sha256'],n['inventory_sha256']);self.assertEqual((s['custody']['files'],s['custody']['bytes'],s['decoded_original_bytes']),(1768,53073225,300199841))
        raw=L.read(DOC/'GAP_TWO_RETAINED_PAID_PAIRED_READOUT.json');w=L.strict(raw)
        self.assertEqual(L.h(raw),n['readout_sha256']);self.assertEqual(w['cells'],s['cells']);self.assertEqual(w['total_measured_rows'],730)
        self.assertEqual(s['dev_status'],'DEV_PERCEPTUAL_FEEDBACK_PARITY_AND_PERSONAL_COVERAGE_PASS');self.assertTrue(w['coverage_only_all_ten'])
        cells=[x['primary_post_both_same_segment_gap2'] for x in w['cells']]
        self.assertEqual(sum(x['measured_queries'] for x in cells),291)
        self.assertEqual(sum(x['paid_returns'] for x in cells),216)
        self.assertEqual(sum(x['engineering_feedback_coverage'] for x in w['cells']),10)
        self.assertTrue(all(x['engineering_feedback_coverage']==(z['paid_returns']>=8 and z['paid_return_pairs']>=4) for x,z in zip(w['cells'],cells)))
    def test_ancillaries_not_causal(self):
        s=self.report['personal_perceptual_gap_two_retained_paid_studies'][0];n=self.reg['additional_study']
        wraw=L.read(DOC/'GAP_TWO_RETAINED_PAID_ACTUAL_WORK.json');w=L.strict(wraw)
        self.assertEqual(L.h(wraw),n['actual_work_sha256']);self.assertEqual(w['one_arm_per_pair'],s['actual_work_one_arm_per_pair'])
        a=w['one_arm_per_pair'];self.assertEqual((a['registered'],a['settled'],a['distinct_capture'],a['missing']),(730,547,540,179))
        self.assertEqual(a['total']['work'],{'cycles':5809,'memory_items':32866,'replays':0,'simulated_steps':0});self.assertEqual(a['total']['energy_exact'],'306883/2500');self.assertEqual(a['total']['vigilance_exact'],'5809/20')
        raw=L.read(DOC/'GAP_TWO_RETAINED_PAID_FUNNEL.json');f=L.strict(raw);self.assertEqual(L.h(raw),n['funnel_sha256'])
        self.assertEqual(f['all_measured'],s['all_measured_funnel']);self.assertEqual(f['primary'],s['primary_funnel'])
        self.assertEqual(f['primary']['categories'],{'REGISTERED_UNSETTLED_WITHOUT_PAID_TARGET':75,'SETTLED_PAID_PERSONAL':216})
        self.assertEqual(w['scientific_verdict'],f['scientific_verdict']);self.assertEqual(f['scientific_verdict'],'NOT_ISSUED')
    def test_geometry_and_retained_comparison(self):
        n=self.reg['additional_study'];s=self.report['personal_perceptual_gap_two_retained_paid_studies'][0]
        g=L.read(DOC/'GAP_TWO_RETAINED_PAID_GEOMETRY.json');p=L.read(DOC/'GAP_TWO_RETAINED_PAID_RETAINED_COMPARISON.json');f=L.read(DOC/'GAP_TWO_RETAINED_PAID_RETAINED_FILTER.json')
        for raw,key in ((g,'geometry'),(p,'probe'),(f,'filter')):self.assertEqual(L.h(raw),n[key+'_sha256'])
        gj,pj,fj=map(L.strict,(g,p,f))
        self.assertEqual({x:gj[x] for x in ('all','primary','cells')},s['geometry'])
        self.assertEqual({x:pj[x] for x in ('all','primary')},s['probe'])
        self.assertEqual((gj['all']['nominal_paid'],gj['all']['arrival_paid_availability'],gj['all']['nominal_only_paid'],gj['all']['arrival_only_paid']),(548,338,222,12))
        self.assertEqual((gj['primary']['nominal_paid'],gj['primary']['arrival_paid_availability']),(216,134))
        self.assertEqual(fj,s['filter']);self.assertEqual((fj['covered_comparisons'],fj['passed_comparisons'],fj['required_comparisons']),(20,4,20))
        self.assertEqual(fj,retention_filter.summarize(pj)|{'dual_readout_sha256':n['probe_sha256']})
        self.assertEqual(fj['status'],'DETACHED_FILTER_NO_POSITIVE_ELIGIBILITY_NO_ACTIVATION')
        self.assertEqual(fj['activation'],'NOT_AUTHORIZED')
        self.assertTrue(all(x['scientific_verdict']=='NOT_ISSUED' for x in (gj,pj,fj)))
        rows=[z for z in pj['rows'] if z['primary'] and z['personal_bit'] is not None]
        self.assertEqual((len(rows),sum(z['retained_disjoint']>=3 for z in rows),sum(z['recent_disjoint']>=3 for z in rows)),(216,213,113))
    def test_public_git_raw_proof(self):
        n=self.reg['additional_study'];r=self.report['personal_perceptual_gap_two_retained_paid_studies'][0];m=n['remote_custody_method'];raw=L.read(DOC/'PUBLIC_GIT_CUSTODY_RECEIPT.json');p=L.strict(raw)
        self.assertEqual(m,r['remote_custody_method']);self.assertEqual(m['scope'],'PUBLIC_GIT_FETCH_RAW_BYTES_PRE_AND_POST_REF_VERIFIED')
        self.assertEqual(L.h(raw),m['unreferenced_raw_proof_sha256']);self.assertEqual(L.h(raw),m['fresh_branch_proof_sha256'])
        self.assertEqual((p['status'],p['commit'],p['files'],p['bytes']),('FRESH_GIT_RESTORE_BYTE_HASH_VERIFIED',n['original_commit'],1768,53073225))
    def test_source_pins(self):
        n=self.reg['additional_study'];self.assertTrue(set(n['transport_source_pins']).isdisjoint(n['source_pins']))
        for path,pin in n['transport_source_pins'].items():self.assertEqual(L.h(L.read(ROOT/path)),pin)
        script="""
import pathlib,sys,json
from tools import i3_internal_thirty_four_dev_ledger as V
repo=pathlib.Path.cwd()
assert not V.FORBIDDEN & set(sys.modules)
r=json.loads((repo/V.HERE/'REGISTRY.json').read_bytes())['additional_study']
V.T.source_pins(repo,r['source_pins'])
assert not V.FORBIDDEN & set(sys.modules)
"""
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
