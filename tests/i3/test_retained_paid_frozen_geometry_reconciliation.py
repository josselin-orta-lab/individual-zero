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
    def test_all_cell_joint_paid_margins_and_additive_fields(self):
        # The cells are disjoint by block/profile, not independent samples.
        # Counts of paid occurrences are not counts of distinct arrivals or pairs.
        fields=('forecasts','pairs','nominal_paid','nominal_only_paid',
                'arrival_tick_only_paid','arrival_tick_paid',
                'arrival_tick_physical_origin','origin_option_selected',
                'first_action_closer','origin_option_selected_at_origin_at_planned_tick',
                'other_option_at_origin_at_planned_tick',
                'origin_option_selected_not_at_origin_at_planned_tick',
                'origin_option_selected_undefined_at_planned_tick',
                'paid_at_origin_at_planned_tick','paid_adjacent_at_planned_tick',
                'undefined_at_planned_tick')
        cells=self.r['cells']
        self.assertEqual({(v['block'],v['profile']) for v in cells},
                         {(b,p) for b in ('primary','technical-repeat')
                          for p in ('stable-low','balanced-lag2-neutral','stable-high',
                                    'switch-low-high','switch-high-low')})
        self.assertEqual(len(cells),10)
        for k in ('all','primary'):
            a=self.r[k]
            for field in fields:
                self.assertEqual(sum(v[k][field] for v in cells),a[field],(k,field))
            for q in [a]+[v[k] for v in cells]:
                both=q['nominal_paid']-q['nominal_only_paid']
                neither=q['forecasts']-both-q['nominal_only_paid']-q['arrival_tick_only_paid']
                self.assertEqual(both,q['arrival_tick_paid']-q['arrival_tick_only_paid'])
                self.assertTrue(all(type(n) is int and n>=0 for n in
                                    (both,neither,q['nominal_only_paid'],q['arrival_tick_only_paid'])))
        for v in cells:
            for field in fields:
                self.assertLessEqual(v['primary'][field],v['all'][field],(v['block'],v['profile'],field))

    def test_all_cell_cross_tab_margins(self):
        for k in ('all','primary'):
            for q in [self.r[k]]+[v[k] for v in self.r['cells']]:
                t=q['cross_tab']
                self.assertEqual(len(t),len({(r['selected_origin'],r['first_action_closer'],
                                              r['position_at_planned_tick'],r['storage']) for r in t}))
                self.assertTrue(all(type(r['forecasts']) is int and r['forecasts']>0 for r in t))
                self.assertTrue(all(type(r['selected_origin']) is bool and
                                    type(r['first_action_closer']) is bool for r in t))
                def n(predicate):
                    return sum(r['forecasts'] for r in t if predicate(r))
                self.assertEqual(n(lambda r:r['selected_origin']),q['origin_option_selected'])
                self.assertEqual(n(lambda r:r['first_action_closer']),q['first_action_closer'])
                self.assertEqual(n(lambda r:r['position_at_planned_tick']=='ORIGIN'),q['arrival_tick_physical_origin'])
                self.assertEqual(n(lambda r:r['position_at_planned_tick']=='UNDEFINED'),q['undefined_at_planned_tick'])
                self.assertEqual(n(lambda r:r['storage']=='STAMP_STORED'),q['arrival_tick_paid'])
                for pos,field in [('ORIGIN','paid_at_origin_at_planned_tick'),('ADJACENT','paid_adjacent_at_planned_tick')]:
                    self.assertEqual(n(lambda r:r['storage']=='STAMP_STORED' and
                                          r['position_at_planned_tick']==pos),q[field])
                self.assertEqual(n(lambda r:r['selected_origin'] and
                                      r['position_at_planned_tick']=='ORIGIN'),
                                 q['origin_option_selected_at_origin_at_planned_tick'])
                self.assertEqual(n(lambda r:not r['selected_origin'] and
                                      r['position_at_planned_tick']=='ORIGIN'),
                                 q['other_option_at_origin_at_planned_tick'])
                self.assertEqual(n(lambda r:r['selected_origin'] and
                                      r['position_at_planned_tick'] in ('ADJACENT','ELSEWHERE')),
                                 q['origin_option_selected_not_at_origin_at_planned_tick'])
                self.assertEqual(n(lambda r:r['selected_origin'] and
                                      r['position_at_planned_tick']=='UNDEFINED'),
                                 q['origin_option_selected_undefined_at_planned_tick'])
if __name__=='__main__':unittest.main()
