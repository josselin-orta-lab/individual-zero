"""Fixed local ledger registry and synthetic custody roster; no native life."""
import collections,copy,json,tempfile,unittest
from pathlib import Path
from tools import i3_internal_eleven_dev_ledger as E
from tools import i3_internal_dev_ledger as L
ROOT=Path(__file__).resolve().parents[2];DOC=ROOT/'docs/research/studies/i3-internal-eleven-cohort-ledger-20261230'
class Ledger(unittest.TestCase):
    def test_exact_registry_and_nonpooled_results(self):
        rb=(DOC/'REGISTRY.json').read_bytes();r=L.strict(rb);x=L.strict((DOC/'COHORT_LEDGER.json').read_bytes());self.assertEqual(L.h(rb),E.REGISTRY_SHA);self.assertEqual(x['registry_sha256'],E.REGISTRY_SHA);self.assertEqual(x['totals'],r['expected_totals']);self.assertEqual(len(x['ordinary_studies']),7);self.assertEqual(len(x['paired_studies']),4);self.assertEqual(x['combined_gate'],'NONE');self.assertEqual(x['scientific_verdict'],'NOT_ISSUED');self.assertEqual(x['external_independence'],'NOT_ESTABLISHED');self.assertEqual(x['ordinary_studies'][2]['dev_status'],'DEV_INSUFFICIENT_COVERAGE');self.assertEqual(x['paired_studies'][-1]['secondary_coverage']['return_support_coverage'],'DEV_MIXED_RETURN_CONTRAST_INSUFFICIENT_COVERAGE');self.assertEqual(x['totals']['paired_seed_count'],32)
    def test_paired_source_pins(self):
        r=L.strict((DOC/'REGISTRY.json').read_bytes());seen=set()
        for s in r['paired_studies']:
            E.pins(ROOT,s);p=ROOT/'docs/research/studies'/('i3-native-'+s['study']+'-dev-20261230')/'PLAN.json';raw=p.read_bytes();self.assertEqual(L.h(raw),s['plan_sha256']);plan=L.strict(raw);_,roster=E.pins(ROOT,s);coords=roster.check_plan_pairs(plan);self.assertEqual(len(coords),24);self.assertFalse(seen&coords);seen|=coords
        self.assertEqual(len(seen),96)
    def test_paired_inventory_exact_bytes_and_roster(self):
        with tempfile.TemporaryDirectory() as d:
            r=Path(d);names=L.ROOT_MEMBERS|{f'unit-{i:02}/{f}' for i in range(2) for f in L.UNIT_MEMBERS|{'PROFILE.json'}};files=[]
            for name in sorted(names):
                p=r/name;p.parent.mkdir(parents=True,exist_ok=True);b=name.encode();p.write_bytes(b);files.append({'path':name,'bytes':len(b),'sha256':L.h(b),'git_blob_sha1':L.blob(b)})
            v={'files':files,'total_bytes':sum(x['bytes'] for x in files),'scientific_verdict':'NOT_ISSUED'};ib=L.canon(v);(r/'CUSTODY_INVENTORY.json').write_bytes(ib);s={'assigned':2,'inventory_sha256':L.h(ib),'total_bytes':v['total_bytes']+len(ib),'files':len(files)+1};self.assertEqual(E.paired_inventory(r,s)['files'],len(files)+1);extra=r/'EXTRA';extra.write_bytes(b'x');self.assertRaises(PermissionError,E.paired_inventory,r,s);extra.unlink();p=r/'unit-00/PROFILE.json';p.write_bytes(b'changed');self.assertRaises(PermissionError,E.paired_inventory,r,s)
    def test_foreign_registry_refused_before_any_original_reads(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'registry.json';p.write_bytes(b'{}\n');self.assertRaises(PermissionError,E.audit,ROOT,p,Path(d)/'never_read.json')
if __name__=='__main__':unittest.main()
