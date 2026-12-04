import unittest
from i3.lab.binary_forecast_reduction import Event, reduce_forecasts


class BinaryForecastReductionTests(unittest.TestCase):
    def test_equal_unit_weights_ignore_revisit_density(self):
        rich = tuple(f"r{i}" for i in range(80))
        events = [Event("rich", e, "OBSERVED", .26 ** .5, .5, False) for e in rich]
        events.append(Event("sparse", "s", "OBSERVED", 0., .7, False))
        r = reduce_forecasts(assigned={"rich": rich, "sparse": ("s",)}, events=events)
        self.assertAlmostEqual(r["unit_mean_observed_delta"], .24)
        self.assertEqual(r["observed_units"], 2)

    def test_label_bounds_do_not_treat_nonexistent_label_as_dry(self):
        names = ("sampled", "lost", "dead", "unseen", "unfunded", "unsupported")
        rows = [Event("u", "sampled", "OBSERVED", .5, .8, True),
                Event("u", "lost", "DEFINED_LABEL_MISSING", .5, .8),
                Event("u", "dead", "DEAD_BEFORE_OPPORTUNITY", .5, .8),
                Event("u", "unseen", "NOT_REVISITED", .5, .8),
                Event("u", "unfunded", "DENIED_FUNDING"),
                Event("u", "unsupported", "NO_SUPPORT")]
        r = reduce_forecasts(assigned={"u": names}, events=reversed(rows))
        self.assertEqual(r["per_unit"][0]["defined_outcome_count"], 2)
        self.assertEqual(r["per_unit"][0]["observed_count"], 1)
        self.assertAlmostEqual(r["unit_mean_defined_lower"], -.21)
        self.assertAlmostEqual(r["unit_mean_defined_upper"], .09)
        self.assertEqual(len(r["per_unit"][0]["status_counts"]), 6)

    def test_completeness_and_identity_fail_closed(self):
        row = Event("u", "e", "OBSERVED", .5, .6, True)
        for assigned, events in (({"u": ("e",)}, []),
                                 ({"u": ("e",)}, [row, row]),
                                 ({"x": ("e",)}, [row]),
                                 ({"u": ("e", "e")}, [row])):
            with self.subTest(assigned=assigned, events=events), self.assertRaises(ValueError):
                reduce_forecasts(assigned=assigned, events=events)

    def test_labels_and_probabilities_must_be_explicit(self):
        for row in (Event("u", "e", "OBSERVED", .5, .6, 1),
                    Event("u", "e", "NOT_REVISITED", .5, .6, False),
                    Event("u", "e", "DEFINED_LABEL_MISSING", .5),
                    Event("u", "e", "OBSERVED", .5, float("nan"), True),
                    Event("u", "e", "OBSERVED", True, .6, True)):
            with self.subTest(row=row), self.assertRaises(ValueError):
                reduce_forecasts(assigned={"u": ("e",)}, events=[row])

    def test_all_unscored_keeps_units_not_zero_success(self):
        r = reduce_forecasts(assigned={"u": ("e",)}, events=[Event("u", "e", "NO_SUPPORT")])
        self.assertEqual(r["assigned_units"], 1)
        self.assertEqual(r["observed_units"], 0)
        self.assertIsNone(r["unit_mean_observed_delta"])
        self.assertIsNone(r["unit_mean_defined_lower"])

    def test_equal_forecast_negative_control_with_missing_label(self):
        rows = [Event("u", "e", "OBSERVED", .8, .8, False),
                Event("u", "f", "DEFINED_LABEL_MISSING", .8, .8)]
        r = reduce_forecasts(assigned={"u": ("e", "f")}, events=rows)
        for field in ("observed_delta","defined_lower","defined_upper"):
            self.assertEqual(r["per_unit"][0][field], 0.)
