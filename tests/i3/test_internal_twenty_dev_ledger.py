"""Fixed twenty-study evidence ledger and fabricated custody negatives only."""
import copy
import os
import tempfile
import unittest
from pathlib import Path
from tools import i3_internal_dev_ledger as L
from tools import i3_internal_thirteen_dev_ledger as T
from tools import i3_internal_twenty_dev_ledger as F

REPO=Path(__file__).resolve().parents[2]
DOC=REPO/'docs/research/studies/i3-internal-twenty-cohort-ledger-20261231'

class Twenty(unittest.TestCase):
    def test_exact_registry_marginal_coverage_and_two_stops(self):
        raw=(DOC/'REGISTRY.json').read_bytes();r=L.strict(raw);x=L.strict((DOC/'COHORT_LEDGER.json').read_bytes())
        self.assertEqual(L.h(raw),F.REGISTRY_SHA);self.assertEqual(x['registry_sha256'],F.REGISTRY_SHA);self.assertEqual(x['totals'],r['expected_totals'])
        self.assertEqual([len(x[k]) for k in F.CATEGORIES+('marginal_masked_studies',)],[7,5,1,1,1,1,1,1,1,1])
        s=x['marginal_masked_studies'][0];self.assertEqual(s['dev_status'],'DEV_MARGINAL_PARITY_PASS_LABEL_COVERAGE_INCOMPLETE');self.assertEqual(s['counts'],r['additional_study']['expected_counts']);self.assertEqual(s['overall_descriptive'],r['additional_study']['expected_overall'])
        self.assertEqual(s['paired_seeds'],32);self.assertEqual(s['counts']['supported_schedule_labeled'],139);self.assertEqual(s['overall_descriptive']['current_vs_future_bit_changed'],68);self.assertEqual(s['overall_descriptive']['planned_physical_distance_counts'],{'2':134,'3':5});self.assertTrue(s['cross_version_cold']['exact'])
        self.assertEqual(x['known_consumed_coordinates'],1984);self.assertEqual(len(x['stopped_reservations']),2);self.assertTrue(all(v['native_lives']==0 and v['consumed_coordinates']==160 for v in x['stopped_reservations']));self.assertEqual(x['totals']['paired_seed_count'],288)
        self.assertEqual(x['combined_gate'],'NONE');self.assertEqual(x['scientific_verdict'],'NOT_ISSUED');self.assertEqual(x['external_independence'],'NOT_ESTABLISHED')
        self.assertEqual(L.h((DOC/'MARGINAL_PAIRED_READOUT.json').read_bytes()),s['readout_sha256'])
        w=L.strict((DOC/'MARGINAL_PAIRED_READOUT.json').read_bytes());self.assertTrue(w['technical_parity_complete']);self.assertFalse(w['schedule_label_coverage_complete'])
        self.assertEqual(sum(v['counts']['supported_schedule_labeled']>0 for v in w['strata']),14)
        self.assertEqual(sum(v['counts']['supported_schedule_labeled']>0 for v in w['pairs']),24)
        mse=w['overall_descriptive']['future_mse_all_schedule_labels'];self.assertLess(mse['marginal_raw_p'],mse['baseline_p']);self.assertLess(mse['marginal_beta11_p'],mse['baseline_p']);self.assertGreater(mse['marginal_beta11_p'],.25);self.assertEqual(w['counts']['measured_insufficient_support'],0);self.assertEqual(w['paid_stamp_and_measured_query_work']['measured_queries'],141)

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
            v={'schema':'i3-origin-marginal-masked-originals-inventory/v1','classification':'INTERNAL_DEV_ORIGINALS_NO_EXTERNAL_ATTESTATION',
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
            with self.assertRaises(PermissionError):F.audit(REPO,p,Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read')

if __name__=='__main__':unittest.main()
