"""Static custody and readout contracts; no native execution or external archives in CI."""
import json,tempfile,unittest,sys
from pathlib import Path
from tools import i3_internal_twenty_eight_dev_ledger as V
from tools import i3_internal_dev_ledger as L
ROOT=Path(V.__file__).resolve().parents[1]
DOC=ROOT/V.HERE
class TwentyEightLedger(unittest.TestCase):
    def setUp(self):
        self.reg=L.strict(L.read(DOC/'REGISTRY.json'))
        self.report=L.strict(L.read(DOC/'COHORT_LEDGER.json'))
    def test_exact_registry_and_prior_pins(self):
        self.assertEqual(L.h(L.read(DOC/'REGISTRY.json')),V.REGISTRY_SHA)
        self.assertEqual(self.report['registry_sha256'],V.REGISTRY_SHA)
        self.assertEqual(self.reg['twenty_seven_report_sha256'],L.h(L.read(ROOT/V.PREV/'COHORT_LEDGER.json')))
        self.assertEqual(self.reg['third_extension_sha256'],L.h(L.read(ROOT/V.THIRD/'COORDINATE_EXTENSION.json')))
        self.assertEqual(self.reg['third_registry_sha256'],L.h(L.read(ROOT/V.THIRD/'STOP_REGISTRY.json')))
    def test_totals_and_three_stops(self):
        t=self.report['totals'];self.assertEqual(t,self.reg['expected_totals'])
        self.assertEqual((t['studies'],t['assigned'],t['motor_ticks'],t['paired_seed_count'],t['numeric_study_coordinates']),(28,1728,76672,784,4144))
        self.assertEqual((t['original_files'],t['original_bytes']),(9184,236632967))
        stops=self.report['stopped_reservations'];self.assertEqual(len(stops),3)
        self.assertTrue(all(x['native_lives']==x['motor_ticks']==0 for x in stops))
        self.assertEqual(sum(x['consumed_coordinates'] for x in stops),640)
        self.assertEqual(self.report['known_consumed_coordinates'],4784)
        self.assertEqual(self.report['combined_gate'],'NONE')
        self.assertEqual(self.report['scientific_verdict'],'NOT_ISSUED')
        self.assertEqual(self.report['external_independence'],'NOT_ESTABLISHED')
    def test_prior_rows_not_changed(self):
        prior=L.strict(L.read(ROOT/V.PREV/'COHORT_LEDGER.json'))
        self.assertEqual(sum(len(self.report[k]) for k in V.CATEGORIES),27)
        for k in V.CATEGORIES:self.assertEqual(self.report[k],prior[k])
        self.assertEqual(self.report['stopped_reservations'][:2],prior['stopped_reservations'])
    def test_native_scope_and_digest(self):
        s=self.report['marginal_fresh_switch_agreement_studies'][0];n=self.reg['additional_study']
        self.assertEqual(s['plan_sha256'],n['plan_sha256'])
        self.assertEqual(s['cold_sha256'],n['cold_sha256'])
        self.assertEqual(s['custody']['inventory_sha256'],n['inventory_sha256'])
        self.assertEqual(s['custody']['files'],712);self.assertEqual(s['custody']['bytes'],19684548)
        self.assertEqual(s['decoded_original_bytes'],110168639)
        self.assertEqual(s['cross_version_cold'],n['cross_version_cold'])
        raw=L.read(DOC/'MARGINAL_FRESH_SWITCH_AGREEMENT_PAIRED_READOUT.json');w=L.strict(raw)
        self.assertEqual(L.h(raw),n['readout_sha256']);self.assertEqual(w['counts'],s['counts'])
        self.assertEqual(w['overall_descriptive']['actual_future_labels'],327)
        self.assertTrue(w['technical_parity_complete']);self.assertTrue(w['schedule_label_coverage_complete'])
        self.assertEqual((len(w['regime_blocks']),len(w['regime_block_phases'])),(4,12))
    def test_primary_coverage_not_comparator_success(self):
        n=self.reg['additional_study'];s=self.report['marginal_fresh_switch_agreement_studies'][0]
        raw=L.read(DOC/'FRESH_SWITCH_AGREEMENT_READOUT.json');v=L.strict(raw)
        self.assertEqual(L.h(raw),n['fresh_switch_agreement_sha256']);self.assertEqual(v['cells'],s['fresh_switch_agreement_cells'])
        self.assertEqual(v['cells'],n['expected_fresh_switch_agreement_cells'])
        self.assertEqual(v['overall_primary_descriptive_not_gate'],s['fresh_switch_agreement_overall_primary'])
        self.assertEqual(v['all_within_segment_gap3_secondary'],s['fresh_switch_agreement_all_within'])
        cells=[x['switch_post_both_primary'] for x in v['cells']]
        self.assertEqual(len(cells),4);self.assertEqual(sum(x['labels'] for x in cells),136)
        self.assertTrue(all(x['minimum_descriptive_coverage']==(x['pairs']>=4 and x['labels']>=16) for x in cells))
        self.assertTrue(v['switch_cells_coverage_complete'])
        ms=[x['equal_pair_mse'] for x in cells]
        self.assertEqual(sum(x['agreement']['decimal']<x['full_agreement']['decimal'] for x in ms),3)
        self.assertEqual(sum(x['agreement']['decimal']<x['constant']['decimal'] for x in ms),2)
        self.assertEqual(sum(x['agreement']['decimal']<x['oldest_disjoint']['decimal'] for x in ms),4)
        self.assertEqual(v['scope'],'DETACHED_PAID_RING_NO_NATIVE_COST_OR_POLICY_EFFECT')
        self.assertEqual(v['scientific_verdict'],'NOT_ISSUED')
    def test_source_pins(self):
        # Full-suite discovery imports unrelated native fixtures in the parent.
        # The cold dependency gate must be tested in a genuinely fresh process;
        # never clear sys.modules or relax the production guard.
        import os,subprocess
        n=self.reg['additional_study']
        self.assertTrue(set(n['transport_source_pins']).isdisjoint(n['source_pins']))
        for path,pin in n['transport_source_pins'].items():self.assertEqual(L.h(L.read(ROOT/path)),pin)
        script = '''
import pathlib,sys,json
from tools import i3_internal_twenty_eight_dev_ledger as V
repo=pathlib.Path.cwd()
assert not V.FORBIDDEN & set(sys.modules), "native import before cold pin check"
r=json.loads((repo/V.HERE/'REGISTRY.json').read_bytes())['additional_study']
V.T.source_pins(repo,r['source_pins'])
assert not V.FORBIDDEN & set(sys.modules), "native import during cold pin check"
'''
        env={**os.environ,'PYTHONPATH':str(ROOT/'src')+os.pathsep+str(ROOT)}
        run=subprocess.run([sys.executable,'-c',script],cwd=ROOT,env=env,capture_output=True,text=True,timeout=60)
        self.assertEqual(run.returncode,0,run.stdout+run.stderr)
    def test_wrong_registry_rejected_before_root_reads(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'reg.json';p.write_bytes(b'{}\n')
            with self.assertRaises((ValueError,PermissionError,AssertionError)):
                V.audit(ROOT,p,p,p,p,p,p)
    def test_missing_original_inventory_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises((FileNotFoundError,PermissionError,ValueError)):
                V.inventory(Path(d),self.reg['additional_study'],{'units':[]})
if __name__=='__main__':unittest.main()
