"""Fixed internal DEV registry and fabricated custody only; no native exposure."""
import copy
import os
import tempfile
import unittest
from pathlib import Path
from tools import i3_internal_dev_ledger as L
from tools import i3_internal_thirteen_dev_ledger as T

REPO = Path(__file__).resolve().parents[2]
DOC = REPO / 'docs/research/studies/i3-internal-thirteen-cohort-ledger-20261231'


class Ledger(unittest.TestCase):
    def test_exact_registry_and_distinct_classes(self):
        raw = (DOC/'REGISTRY.json').read_bytes()
        registry = L.strict(raw)
        report = L.strict((DOC/'COHORT_LEDGER.json').read_bytes())
        self.assertEqual(L.h(raw), T.REGISTRY_SHA)
        self.assertEqual(report['registry_sha256'], T.REGISTRY_SHA)
        self.assertEqual(report['totals'], registry['expected_totals'])
        self.assertEqual([len(report[k]) for k in ('ordinary_studies','matched_observer_controls','paid_content_studies')], [7,5,1])
        self.assertEqual(report['matched_observer_controls'][-1]['secondary_coverage']['return_support_coverage'],
                         'DEV_NONPERIODIC_MIXED_RETURN_CONTRAST_COVERAGE_PASS')
        self.assertEqual(report['paid_content_studies'][0]['contrasting_pairs'], 13)
        self.assertEqual(report['totals']['paired_seed_count'], 64)
        self.assertEqual(report['combined_gate'], 'NONE')
        self.assertEqual(report['scientific_verdict'], 'NOT_ISSUED')
        self.assertEqual(report['external_independence'], 'NOT_ESTABLISHED')

    def test_exact_source_pins(self):
        registry = L.strict((DOC/'REGISTRY.json').read_bytes())
        T.source_pins(REPO,registry['supplemental_source_pins'])
        T.source_pins(REPO,registry['additional_studies'][1]['source_pins'])
        pins = copy.deepcopy(registry['additional_studies'][1]['source_pins'])
        pins[next(iter(pins))] = '0'*64
        with self.assertRaises(PermissionError):
            T.source_pins(REPO,pins)

    def test_inventory_rejects_foreign_paths_and_tamper(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as d:
            root = Path(d).resolve()
            plan = {'units':[{'index':1},{'index':2}]}
            spec = {'plan_sha256':'a'*64}
            names = set(L.ROOT_MEMBERS)
            for i, unit in enumerate(plan['units']):
                base = f'unit-{i:02}'
                key = L.h(L.canon([spec['plan_sha256'],unit['index']])[:-1])
                names |= {base+'/'+n for n in L.UNIT_MEMBERS}
                names |= {base+'/'+key+'/'+n for n in ('CLAIM.json','ENTERED.json')}
                if i % 2: names.add(base+'/PAIR.json')
            files = []
            for name in sorted(names):
                p=root/name; p.parent.mkdir(parents=True,exist_ok=True)
                b=name.encode();p.write_bytes(b)
                files.append({'path':name,'bytes':len(b),'sha256':L.h(b),'git_blob_sha1':L.blob(b)})
            v={'schema':'i3-private-transition-originals-inventory/v1','classification':'INTERNAL_DEV_ORIGINALS_NO_EXTERNAL_ATTESTATION',
               'scientific_verdict':'NOT_ISSUED','files':files,'total_bytes':sum(x['bytes'] for x in files)}
            ib=L.canon(v); (root/'CUSTODY_INVENTORY.json').write_bytes(ib)
            spec.update(inventory_sha256=L.h(ib),total_bytes=v['total_bytes']+len(ib),files=len(files)+1)
            self.assertEqual(T.private_inventory(root,spec,plan)['files'],len(files)+1)
            extra=root/'unit-00'/'foreign';extra.mkdir()
            with self.assertRaises(PermissionError): T.private_inventory(root,spec,plan)
            extra.rmdir()
            member=root/'unit-01'/'PAIR.json';old=member.read_bytes();member.write_bytes(b'x')
            with self.assertRaises(PermissionError): T.private_inventory(root,spec,plan)
            member.write_bytes(old);member.unlink()
            with self.assertRaises(PermissionError): T.private_inventory(root,spec,plan)

    def test_foreign_registry_refused_before_originals(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'reg.json';p.write_bytes(b'{}\n')
            with self.assertRaises(PermissionError):
                T.audit(REPO,p,Path(d)/'not_read',Path(d)/'not_read_either')


if __name__ == '__main__': unittest.main()
