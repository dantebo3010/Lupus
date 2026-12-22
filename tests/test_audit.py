import unittest
from tests.test_data import rows


class AuditChecks(unittest.TestCase):
    def test_reference_and_comparators(self):
        audit = rows('audit.csv')
        keys = {(int(r['year']), r['species']) for r in audit}
        self.assertEqual(len(keys), len(audit))
        self.assertEqual(keys, {(y,s) for y in range(1995,2026) for s in ('wolves','elk')})
        original = {r['year']: r for r in rows('northern_range.csv')}
        for r in audit:
            expected = original.get(r['year'], {}).get(r['species'], '')
            self.assertEqual(r['mech_table2'], expected)
            if r['comparator']:
                self.assertIn('#page=', r['source'])
                self.assertTrue(r['method'] and r['comparator_area'])
                self.assertEqual(bool(r['observed']), r['reconciliation'] != 'interpolated_comparator')
            if r['reconciliation'] == 'numeric_match':
                self.assertEqual(expected, r['comparator'])
            if r['release_date'] == 'unknown':
                self.assertNotEqual(r['forecast_eligible'], 'yes')

    def test_early_winter_chart(self):
        chart = [r for r in rows('audit.csv') if r['early_winter_bar_units']]
        self.assertEqual([int(r['year']) for r in chart], list(range(1995, 2015)))
        for r in chart:
            self.assertEqual(r['species'], 'wolves')
            self.assertEqual(round(int(r['early_winter_bar_units'])*200/326),
                             int(r['early_winter_approx']))
            self.assertTrue(r['early_winter_source'].endswith('#page=2'))
        self.assertEqual([int(r['year']) for r in chart
                          if r['comparator'] and r['comparator'] != r['early_winter_approx']],
                         [2000, 2001, 2008])

    def test_elk_comparison(self):
        comparison = rows('elk_survey_comparison.csv')
        self.assertEqual([int(r['winter_year']) for r in comparison], list(range(1995, 2016)))
        audit = {r['year']:r for r in rows('audit.csv') if r['species']=='elk'}
        for r in comparison:
            y = r['winter_year']
            gap = int(y) in (1996, 1997, 2006, 2014)
            self.assertEqual(r['basis']=='full_series_interpolation', gap)
            self.assertEqual(bool(r['survey_dates_as_printed']), not gap)
            self.assertEqual(audit[y]['comparator'], r['park'])
            self.assertEqual(audit[y]['observed'], r['survey_dates_as_printed'])
            self.assertLessEqual(int(r['park']), int(r['total']))
            self.assertLessEqual(int(r['corrected_park']), int(r['corrected_total']))
            if gap:
                self.assertEqual(audit[y]['reconciliation'], 'interpolated_comparator')
                self.assertNotEqual(audit[y]['forecast_eligible'], 'yes')
