"""Fixed twenty-seven-study evidence ledger and fabricated custody negatives only."""
import copy
import os
import tempfile
import unittest
from pathlib import Path
from tools import i3_internal_dev_ledger as L
from tools import i3_internal_thirteen_dev_ledger as T
from tools import i3_internal_twenty_seven_dev_ledger as F

REPO=Path(__file__).resolve().parents[2]
DOC=REPO/'docs/research/studies/i3-internal-twenty-seven-cohort-ledger-20261231'

class TwentySeven(unittest.TestCase):
    def test_exact_registry_early_lag_agreement_coverage_and_two_stops(self):
        raw=(DOC/'REGISTRY.json').read_bytes();r=L.strict(raw);x=L.strict((DOC/'COHORT_LEDGER.json').read_bytes())
        self.assertEqual(L.h(raw),F.REGISTRY_SHA);self.assertEqual(x['registry_sha256'],F.REGISTRY_SHA);self.assertEqual(x['totals'],r['expected_totals'])
        self.assertEqual([len(x[k]) for k in F.CATEGORIES+('marginal_early_lag_agreement_studies',)],[7,5,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1])
        s=x['marginal_early_lag_agreement_studies'][0];self.assertEqual(s['dev_status'],r['additional_study']['expected_status']);self.assertEqual(s['counts'],r['additional_study']['expected_counts']);self.assertEqual(s['overall_descriptive'],r['additional_study']['expected_overall']);self.assertEqual(s['regime_blocks'],r['additional_study']['expected_regime_blocks'])
        self.assertEqual(s['assigned'],128);self.assertEqual(s['paired_seeds'],64);self.assertEqual(len(s['strata']),32);self.assertTrue(s['cross_version_cold']['exact'])
        self.assertEqual(x['known_consumed_coordinates'],4144);self.assertEqual(len(x['stopped_reservations']),2);self.assertTrue(all(v['native_lives']==0 and v['consumed_coordinates']==160 for v in x['stopped_reservations']));self.assertEqual(x['totals']['paired_seed_count'],720);self.assertEqual(x['totals']['assigned'],1600)
        self.assertEqual(x['combined_gate'],'NONE');self.assertEqual(x['scientific_verdict'],'NOT_ISSUED');self.assertEqual(x['external_independence'],'NOT_ESTABLISHED')
        self.assertEqual(L.h((DOC/'MARGINAL_EARLY_LAG_AGREEMENT_PAIRED_READOUT.json').read_bytes()),s['readout_sha256'])
        w=L.strict((DOC/'MARGINAL_EARLY_LAG_AGREEMENT_PAIRED_READOUT.json').read_bytes());self.assertTrue(w['technical_parity_complete']);self.assertEqual(w['schedule_label_coverage_complete'],r['additional_study']['expected_coverage'])
        self.assertEqual(len(w['regime_blocks']),8);self.assertEqual(sum(v['assigned_pairs'] for v in w['regime_blocks']),64);self.assertEqual(sum(v['verified_pairs'] for v in w['regime_blocks']),64);self.assertEqual(sum(v['description']['schedule_labels'] for v in w['regime_blocks']),w['overall_descriptive']['schedule_labels'])
        self.assertEqual(s['regime_block_phases'],r['additional_study']['expected_regime_block_phases']);self.assertEqual(w['regime_block_phases'],s['regime_block_phases']);self.assertEqual(len(w['regime_block_phases']),24)
        self.assertEqual(sum(v['description']['schedule_labels'] for v in w['regime_block_phases']),w['overall_descriptive']['schedule_labels'])
        for v in w['regime_block_phases']:
            self.assertEqual(v['description']['schedule_labels'],v['cross_boundary']['description']['schedule_labels']+v['same_side']['description']['schedule_labels'])
            self.assertEqual(v['assigned_target_rate_external_only'],.5)
            self.assertEqual(v['description']['constant_no_information_mse'],.25 if v['description']['schedule_labels'] else None)
        self.assertEqual(w['paid_stamp_and_measured_query_work'],r['additional_study']['expected_work'])
        rr=(DOC/'EARLY_LAG_AGREEMENT_READOUT.json').read_bytes();self.assertEqual(L.h(rr),s['early_lag_agreement_sha256']);lag=L.strict(rr)
        self.assertEqual(lag['native_complete_pairs'],64);self.assertEqual(sum(v['all']['labels'] for v in lag['cells']),w['overall_descriptive']['actual_future_labels'])
        self.assertEqual(lag['cells'],s['early_lag_agreement_cells']);self.assertEqual(lag['cells'],r['additional_study']['expected_early_lag_agreement_cells'])
        self.assertEqual(lag['overall_primary_descriptive_not_gate'],s['early_lag_agreement_overall_primary']);self.assertEqual(lag['overall_primary_descriptive_not_gate'],r['additional_study']['expected_early_lag_agreement_overall_primary']);self.assertEqual(len(lag['cells']),8)
        self.assertEqual(lag['all_within_segment_gap3_secondary'],s['early_lag_agreement_all_within']);self.assertEqual(lag['all_within_segment_gap3_secondary'],r['additional_study']['expected_early_lag_agreement_all_within'])
        sw=[v['switch_post_both_primary'] for v in lag['cells'] if v['profile'] in ('high-to-low','low-to-high')]
        self.assertEqual(len(sw),4);self.assertEqual(sum(v['labels'] for v in sw),lag['overall_primary_descriptive_not_gate']['labels'])
        self.assertEqual(lag['switch_cells_coverage_complete'],all(v['minimum_descriptive_coverage'] for v in sw));self.assertEqual(s['switch_cells_coverage_complete'],lag['switch_cells_coverage_complete'])
        self.assertEqual(sum(v['primary_gap3_within_segment']['labels'] for v in lag['cells']),lag['all_within_segment_gap3_secondary']['labels'])
        for v in lag['cells']:
            for z in (v['primary_gap3_within_segment'],v['switch_post_both_primary']):
                self.assertEqual(z['minimum_descriptive_coverage'],z['pairs']>=4 and z['labels']>=16)
                self.assertIn('oldest_disjoint',z['equal_pair_mse'])
            self.assertEqual(v['all']['labels'],v['primary_gap3_within_segment']['labels']+v['gap3_cross_segment']['labels']+v['other_gaps']['labels'])
        self.assertEqual(lag['scientific_verdict'],'NOT_ISSUED');self.assertEqual(lag['scope'],'DETACHED_PAID_RING_NO_NATIVE_COST_OR_POLICY_EFFECT')

    def test_source_pins(self):
        p=L.strict((DOC/'REGISTRY.json').read_bytes())['additional_study']['source_pins']
        T.source_pins(REPO,p)
        bad=copy.deepcopy(p);bad[next(iter(bad))]='0'*64
        with self.assertRaises(PermissionError):T.source_pins(REPO,bad)

    def test_exact_nested_inventory_rejects_foreign_or_missing_member(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as d:
            root=Path(d).resolve();spec={'plan_sha256':'a'*64};plan={'units':[{'index':1},{'index':2}]}
            names=set(L.ROOT_MEMBERS)
            for i,u in enumerate(plan['units']):
                base=f'unit-{i:02}';key=L.h(L.canon([spec['plan_sha256'],u['index']])[:-1])
                names|={base+'/'+n for n in L.UNIT_MEMBERS};names|={base+'/'+key+'/'+n for n in ('CLAIM.json','ENTERED.json')}
                if i%2:names.add(base+'/PAIR.json')
            files=[]
            for n in sorted(names):
                p=root/n;p.parent.mkdir(parents=True,exist_ok=True);b=n.encode();p.write_bytes(b)
                files.append({'path':n,'bytes':len(b),'sha256':L.h(b),'git_blob_sha1':L.blob(b)})
            v={'schema':'i3-origin-marginal-early-lag-agreement-originals-inventory/v1','classification':'INTERNAL_DEV_ORIGINALS_NO_EXTERNAL_ATTESTATION',
               'scientific_verdict':'NOT_ISSUED','files':files,'total_bytes':sum(x['bytes'] for x in files)}
            ib=L.canon(v);(root/'CUSTODY_INVENTORY.json').write_bytes(ib)
            spec.update(inventory_sha256=L.h(ib),total_bytes=len(ib)+v['total_bytes'],files=len(files)+1)
            self.assertEqual(F.inventory(root,spec,plan)['files'],len(files)+1)
            extra=root/'unit-00'/'unknown';extra.mkdir()
            with self.assertRaises(PermissionError):F.inventory(root,spec,plan)
            extra.rmdir()
            p=root/'unit-01'/'PAIR.json';old=p.read_bytes();p.write_bytes(b'tampered')
            with self.assertRaises(PermissionError):F.inventory(root,spec,plan)
            p.write_bytes(old);p.unlink()
            with self.assertRaises(PermissionError):F.inventory(root,spec,plan)

    def test_foreign_registry_refused_before_any_original_reads(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'reg.json';p.write_bytes(b'{}\n')
            with self.assertRaises(PermissionError):F.audit(REPO,p,Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read')

if __name__=='__main__':unittest.main()
