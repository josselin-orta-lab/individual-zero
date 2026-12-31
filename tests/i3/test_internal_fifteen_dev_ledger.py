"""Fixed fifteen-study evidence ledger and fabricated custody negatives only."""
import copy
import os
import tempfile
import unittest
from pathlib import Path
from tools import i3_internal_dev_ledger as L
from tools import i3_internal_thirteen_dev_ledger as T
from tools import i3_internal_fifteen_dev_ledger as F

REPO=Path(__file__).resolve().parents[2]
DOC=REPO/'docs/research/studies/i3-internal-fifteen-cohort-ledger-20261231'

class Fifteen(unittest.TestCase):
    def test_exact_registry_and_insufficient_truth_coverage_retained(self):
        raw=(DOC/'REGISTRY.json').read_bytes();r=L.strict(raw)
        x=L.strict((DOC/'COHORT_LEDGER.json').read_bytes())
        self.assertEqual(L.h(raw),F.REGISTRY_SHA)
        self.assertEqual(x['registry_sha256'],F.REGISTRY_SHA)
        self.assertEqual(x['totals'],r['expected_totals'])
        self.assertEqual([len(x[k]) for k in ('ordinary_studies','matched_observer_controls','paid_content_studies','selection_boundary_studies','origin_truth_observer_studies')],[7,5,1,1,1])
        s=x['origin_truth_observer_studies'][0]
        self.assertEqual(s['dev_status'],'DEV_INSUFFICIENT_TRUTH_LABEL_COVERAGE')
        self.assertEqual(s['supported_labeled'],65)
        self.assertEqual(s['supported_missing_truth'],0)
        self.assertEqual(s['labels'],{'dry':34,'wet':31})
        self.assertEqual([(t['block'],t['root'],t['ecology']) for t in s['strata'] if not t['supported_labeled']],[('primary','compact4x2','intermittent-alternative')])
        self.assertEqual(x['totals']['paired_seed_count'],128)
        self.assertEqual(x['combined_gate'],'NONE')
        self.assertEqual(x['scientific_verdict'],'NOT_ISSUED')
        self.assertEqual(x['external_independence'],'NOT_ESTABLISHED')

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
            v={'schema':'i3-origin-truth-originals-inventory/v1','classification':'INTERNAL_DEV_ORIGINALS_NO_EXTERNAL_ATTESTATION',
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
            with self.assertRaises(PermissionError):F.audit(REPO,p,Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read',Path(d)/'never_read')

if __name__=='__main__':unittest.main()
