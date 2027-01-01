"""Static post hoc partition controls; no native run."""
import hashlib,json,unittest
from pathlib import Path
from tools import i3_retained_paid_frozen_geometry_reconciliation as G
ROOT=Path(__file__).resolve().parents[2]/'docs/research/studies/i3-dev-retained-paid-frozen-geometry-reconciliation-20270101'
class Geometry(unittest.TestCase):
    def setUp(self):
        raw=(ROOT/'GEOMETRY_PARTITION.json').read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),'385189b7b0d7e58c76f0a0ce0169fe3e0087c25323d154ddb698469d61305d5a')
        self.r=json.loads(raw)
    def test_exact_frozen_scope(self):
        self.assertEqual(self.r['source_sha256'],G.PIN)
        self.assertEqual(self.r['scientific_verdict'],'NOT_ISSUED')
        self.assertEqual(self.r['activation'],'NOT_AUTHORIZED')
        self.assertIn('NO_ACTUAL_ARRIVAL_EVENT_INFERRED',self.r['scope'])
    def test_exact_denominators(self):
        for k,expected in [('all',(730,119,364,558,317,201,116,163,338,21,548,222,12)),('primary',(291,116,142,216,127,85,42,57,134,7,216,84,2))]:
            q=self.r[k]
            keys=('forecasts','pairs','origin_option_selected','first_action_closer','arrival_tick_physical_origin','origin_option_selected_at_origin_at_planned_tick','other_option_at_origin_at_planned_tick','origin_option_selected_not_at_origin_at_planned_tick','arrival_tick_paid','paid_adjacent_at_planned_tick','nominal_paid','nominal_only_paid','arrival_tick_only_paid')
            self.assertEqual(tuple(q[x] for x in keys),expected)
            self.assertEqual(q['arrival_tick_paid'],q['paid_at_origin_at_planned_tick']+q['paid_adjacent_at_planned_tick'])
            self.assertEqual(q['nominal_paid']-q['nominal_only_paid'],q['arrival_tick_paid']-q['arrival_tick_only_paid'])
    def test_cell_cross_tab_partition(self):
        cells=self.r['cells']
        self.assertEqual(len({(v['block'],v['profile']) for v in cells}),10)
        for k in ('all','primary'):
            a=self.r[k];self.assertEqual(sum(v['forecasts'] for v in a['cross_tab']),a['forecasts'])
            self.assertEqual(sum(v[k]['forecasts'] for v in cells),a['forecasts'])
            for c in cells:
                q=c[k]
                self.assertEqual(sum(v['forecasts'] for v in q['cross_tab']),q['forecasts'])
                self.assertEqual(q['arrival_tick_physical_origin'],q['origin_option_selected_at_origin_at_planned_tick']+q['other_option_at_origin_at_planned_tick'])
                self.assertEqual(q['origin_option_selected'],q['origin_option_selected_at_origin_at_planned_tick']+q['origin_option_selected_not_at_origin_at_planned_tick']+q['origin_option_selected_undefined_at_planned_tick'])
if __name__=='__main__':unittest.main()
