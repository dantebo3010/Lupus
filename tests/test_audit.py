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

    def test_pack_reconstructions(self):
        packs = rows('wolf_packs.csv')
        self.assertEqual(len({(p['year'], p['group']) for p in packs}), len(packs))
        totals = {}
        for p in packs:
            self.assertGreater(int(p['size']), 0)
            self.assertIn('#page=', p['source'])
            year = int(p['year'])
            totals[year] = totals.get(year, 0) + int(p['size'])
        reference = {int(r['year']): int(r['wolves']) for r in rows('northern_range.csv')}
        self.assertEqual(set(totals), {1995,1996,1997,1998,1999,2000,2001,2008,2014})
        differences = {y: n-reference[y] for y,n in totals.items() if n != reference[y]}
        self.assertEqual(differences, {1996: 1, 2008: -1, 2014: -3})

    def test_elk_sector_evidence(self):
        from datetime import date
        sectors = rows('elk_sectors.csv')
        self.assertEqual([r['winter_year'] for r in sectors], ['1999', '2023'])
        for row in sectors:
            for key in ('inside_date','outside_date'):
                d = date.fromisoformat(row[key])
                self.assertEqual(d.year + (d.month == 12), int(row['winter_year']))
            gap = int(row['total']) - int(row['inside']) - int(row['outside'])
            self.assertEqual(gap, 180 if row['winter_year']=='2023' else 0)
        self.assertEqual(sectors[0]['inside_date'], '1999-01-30')
        self.assertEqual(sectors[0]['outside_date'], '1999-02-11')
        missing = {r['winter'].split('-')[1] for r in rows('elk_winters.csv')}
        interpolated = {r['winter_year'] for r in rows('elk_survey_comparison.csv')
                        if r['basis']=='full_series_interpolation'}
        self.assertEqual(missing, interpolated)

    def test_district_years_and_sector_crosscheck(self):
        reports = {int(r['report_year']): r for r in rows('elk_hd313_counts.csv')}
        self.assertEqual(set(reports), {2020, 2021, 2022, 2023})
        self.assertEqual({r['district'] for r in reports.values()}, {'313'})
        self.assertEqual(reports[2020]['count_year'], '2018')
        self.assertEqual(reports[2020]['observed_elk'], '5738')
        counts = {int(r['count_year']): int(r['observed_elk']) for r in reports.values()}
        self.assertNotIn(2020, counts)
        self.assertEqual(round(sum(counts[y] for y in (2021, 2022, 2023))/3),
                         int(reports[2023]['three_year_average']))
        audit = {int(r['year']): r for r in rows('audit.csv') if r['species']=='elk'}
        self.assertEqual(audit[2020]['comparator'], '')
        self.assertEqual(audit[2021]['comparator_area'], 'Montana HD313')
        self.assertEqual(int(audit[2021]['comparator']), counts[2021])
        self.assertEqual(audit[2021]['reconciliation'], 'different_scope')
        flight = next(r for r in rows('elk_sectors.csv') if r['winter_year']=='2023')
        self.assertEqual(flight['outside_date'], '2022-12-16')
        self.assertEqual(int(flight['outside']), counts[2023])
        self.assertNotEqual(int(flight['outside']), counts[2022])
