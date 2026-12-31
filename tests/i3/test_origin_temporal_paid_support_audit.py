"""Frozen diagnostic and synthetic history checks, no native exposure."""
import hashlib,json,tempfile,unittest
from pathlib import Path
from tools.i3_origin_temporal_dev.paid_support_audit import audit,canon,matching_pairs,disjoint_support
REPO=Path(__file__).resolve().parents[2]
DOC=REPO/'docs/research/studies/i3-native-personal-temporal-masked-dev-20261231/posthoc-paid-support-audit/PAID_SUPPORT_AUDIT.json'
class PaidSupportAudit(unittest.TestCase):
    def test_exact_frozen_report_and_denominators(self):
        b=DOC.read_bytes();p=json.loads(b);s=p['summary'];rows=p['rows']
        self.assertEqual(hashlib.sha256(b).hexdigest(),'f50518a1c0887f0e09b5480deb5c814c9e1665b685fc88ba161328c9a62510a8')
        self.assertEqual(canon(p),b);self.assertEqual(len(rows),149);self.assertEqual(s['supported'],52);self.assertEqual(sum(r['support']>=2 for r in rows),52)
        self.assertEqual(s['insufficient_partition'],{'gap_only_insufficient':35,'bit_condition_loses_support':62})
        self.assertEqual(s['extreme_q'],{'count':27,'incorrect':20})
        self.assertEqual(s['stamp_truth'],{'False:False':328,'False:True':1,'True:True':394})
        self.assertEqual(s['supported_disjoint_hist'],{'1':9,'2':37,'3':6})
        self.assertGreater(s['mse_on_supported']['q'],s['mse_on_supported']['baseline'])
    def test_gap_and_condition_are_separate(self):
        history=[(0,False),(1,True),(3,True),(4,False),(6,False)]
        pairs,conditioned=matching_pairs(history,3,False)
        self.assertEqual(len(pairs),3);self.assertEqual(len(conditioned),1)
    def test_overlap_not_independence(self):
        _,p=matching_pairs([(0,True),(2,True),(4,False)],2,True)
        self.assertEqual(len(p),2);self.assertEqual(disjoint_support(p),1)
        _,p=matching_pairs([(0,True),(2,False),(4,True),(6,False)],2,True)
        self.assertEqual(len(p),2);self.assertEqual(disjoint_support(p),2)
    def test_invalid_history(self):
        for h,g,b in (([(0,True),(0,False)],1,True), ([(0,1)],1,True), ([(0,True)],0,True), ([(0,True)],1,1)):
            with self.assertRaises(ValueError):matching_pairs(h,g,b)
    def test_wrong_corpus_refused(self):
        with tempfile.TemporaryDirectory() as d:
            r=Path(d).resolve();(r/'COLD_REPORT.json').write_bytes(b'{}\n')
            with self.assertRaises(ValueError):audit(r)
if __name__=='__main__':unittest.main()
