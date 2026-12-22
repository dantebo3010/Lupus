import unittest
from dataclasses import replace

from src.intervals import Interval, evaluate_intervals

BASE = Interval(2000, 1, 'wolves', 'model', .8, 40, 60)


class IntervalTests(unittest.TestCase):
    def test_known_errors_and_inclusive_bounds(self):
        forecasts = [replace(BASE, origin=2000+i) for i in range(4)]
        outcomes = {(2001+i,'wolves'): n for i,n in enumerate([40,60,35,65])}
        result = evaluate_intervals(forecasts, outcomes)['wolves',1,.8,'model']
        self.assertEqual(result['coverage'], .5)
        self.assertEqual(result['mean_width'], 20)
        self.assertAlmostEqual(result['interval_score'], 45)

    def test_compare_identical_years_and_penalize_width(self):
        wide = replace(BASE, method='wide', lower=0, upper=100)
        result = evaluate_intervals([BASE, wide, replace(BASE, origin=2001)],
                                    {(2001,'wolves'):50, (2002,'wolves'):75})
        narrow = result['wolves',1,.8,'model']
        broad = result['wolves',1,.8,'wide']
        self.assertEqual(narrow['years'], (2001,))
        self.assertEqual(narrow['years'], broad['years'])
        self.assertEqual(narrow['coverage'], broad['coverage'])
        self.assertLess(narrow['interval_score'], broad['interval_score'])

    def test_missing_target_is_not_a_miss(self):
        result = evaluate_intervals([BASE], {})['wolves',1,.8,'model']
        self.assertEqual(result['n'], 0)
        self.assertIsNone(result['coverage'])
        self.assertIsNone(result['interval_score'])

    def test_invalid_forecasts(self):
        for changes in [dict(level=1), dict(lower=-1), dict(lower=61),
                        dict(upper=float('inf')), dict(horizon=0)]:
            with self.assertRaises(ValueError):
                evaluate_intervals([replace(BASE, **changes)], {})
        with self.assertRaises(ValueError):
            evaluate_intervals([BASE, BASE], {})
