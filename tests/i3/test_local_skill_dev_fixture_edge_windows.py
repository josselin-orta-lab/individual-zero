import unittest
from tools.i3_local_skill_dev_fixture.edge_windows import Edge,append_edge,local_witness
class Test(unittest.TestCase):
    def setup_rows(self):
        return tuple(Edge(i*3,i*3+2,i<6) for i in range(12))
    def test_strong_contradiction(self):
        self.assertEqual(local_witness(self.setup_rows(),36,37).status,'LOCAL_COMPATIBILITY_CONTRADICTION_REFUSE_POOLING')
    def test_current_source_excluded(self):
        self.assertEqual(local_witness(self.setup_rows(),35,36).status,'INSUFFICIENT_LOCAL_EDGE_EVIDENCE_REFUSE_POOLING')
    def test_future_rejected(self):
        with self.assertRaises(ValueError):local_witness(self.setup_rows(),34,35)
    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError):append_edge(self.setup_rows(),Edge(33,35,True))
    def test_eviction(self):
        a=self.setup_rows();b=append_edge(a,Edge(36,38,False));self.assertEqual(len(b),12);self.assertEqual(b[:-1],a[1:])
    def test_typed_and_exact_gap(self):
        for e in (Edge(36,39,False),Edge(36,38,1),Edge(True,3,False)):
            with self.assertRaises(ValueError):append_edge(self.setup_rows(),e)
    def test_overlap_even_if_ordered(self):
        with self.assertRaises(ValueError):append_edge((Edge(0,2,True),),Edge(2,4,False))
if __name__=='__main__':unittest.main()
