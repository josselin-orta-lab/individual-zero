"""Fixed seventeen-study evidence ledger and fabricated custody negatives only."""
import copy
import os
import tempfile
import unittest
from pathlib import Path
from tools import i3_internal_dev_ledger as L
from tools import i3_internal_thirteen_dev_ledger as T
from tools import i3_internal_seventeen_dev_ledger as F

REPO=Path(__file__).resolve().parents[2]
DOC=REPO/'docs/research/studies/i3-internal-seventeen-cohort-ledger-20261231'

class Seventeen(unittest.TestCase):
    def test_exact_registry_and_stock_coverage_and_stopped_separated(self):
        raw=(DOC/'REGISTRY.json').read_bytes();r=L.strict(raw)
        x=L.strict((DOC/'COHORT_LEDGER.json').read_bytes())
        self.assertEqual(L.h(raw),F.REGISTRY_SHA)
        self.assertEqual(x['registry_sha256'],F.REGISTRY_SHA)
        self.assertEqual(x['totals'],r['expected_totals'])
        self.assertEqual([len(x[k]) for k in ('ordinary_studies','matched_observer_controls','paid_content_studies','selection_boundary_studies','origin_truth_observer_studies','hydration_load_studies','stock_predictability_studies')],[7,5,1,1,1,1,1])
        s=x['stock_predictability_studies'][0]
        self.assertEqual(s['dev_status'],'DEV_STOCK_PREDICTABILITY_SUPPORTED_LABEL_COVERAGE_PASS')
        self.assertEqual(s['counts_by_stock'],r['additional_study']['expected_counts'])
        self.assertEqual(s['paired_seeds'],32)
        self.assertEqual(x['known_consumed_coordinates'],1344)
        self.assertEqual(x['stopped_reservations'][0]['native_lives'],0)
        self.assertEqual(x['stopped_reservations'][0]['consumed_coordinates'],160)
        self.assertEqual(x['totals']['paired_seed_count'],192)
        self.assertFalse(s['raw_dev_screen'])
        self.assertEqual(s['comparable_pairs'],25)
        self.assertEqual(s['passed_cells'],2)
        self.assertEqual(x['combined_gate'],'NONE')
        self.assertEqual(x['scientific_verdict'],'NOT_ISSUED')
        self.assertEqual(x['external_independence'],'NOT_ESTABLISHED')

    def test_rounding_scope_is_narrow_not_generic_tolerance(self):
        import math
        a={'strata':[{'arms':{'scattered-stock':{'squared_error_sums':{'empirical_q':1.}}}}],'receipts':[{'native_head':'a'*64}]}
        b=copy.deepcopy(a);b['strata'][0]['arms']['scattered-stock']['squared_error_sums']['empirical_q']=math.nextafter(1.,2.)
        d=F.scoped_rounding(a,b)
        self.assertEqual(len(d),1);self.assertEqual(d[0]['ulp_distance'],1.)
        b['receipts'][0]['native_head']='b'*64
        with self.assertRaises(PermissionError):F.scoped_rounding(a,b)
        b=copy.deepcopy(a);b['strata'][0]['arms']['scattered-stock']['squared_error_sums']['empirical_q']=2.
        with self.assertRaises(PermissionError):F.scoped_rounding(a,b)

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
            v={'schema':'i3-stock-predictability-originals-inventory/v1','classification':'INTERNAL_DEV_ORIGINALS_NO_EXTERNAL_ATTESTATION',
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
            with self.assertRaises(PermissionError):F.audit(REPO,p,Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read')

if __name__=='__main__':unittest.main()
