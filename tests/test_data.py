import csv
import unittest
from src.validate import ROOT, read_data


def rows(name):
    with (ROOT/'data'/name).open() as f:
        return list(csv.DictReader(f))


class SourceChecks(unittest.TestCase):
    def test_climate(self):
        old = {r['year']: r['snow_mm'] for r in rows('winter.csv')}
        climate = rows('climate.csv')
        self.assertEqual([int(r['year']) for r in climate], list(range(1995, 2026)))
        for r in climate:
            if r['year'] in old:
                self.assertEqual(float(r['mean_depth_mm'] or -1), float(old[r['year']] or -1))
            self.assertEqual(bool(r['precip_mm']), r['prcp_days'] == r['days'])
            for k, v in [('tmin_days','mean_min_c'), ('tmax_days','mean_max_c'), ('snow_days','mean_depth_mm')]:
                self.assertEqual(bool(r[v]), int(r[k]) >= .9*int(r['days']))

    def test_demography(self):
        wolves = rows('wolves.csv')
        self.assertEqual(int(wolves[0]['total']), read_data()[2023][1])
        for r in wolves:
            self.assertEqual(int(r['adults']) + int(r['pups']), int(r['total']))
        elk = rows('elk.csv')
        self.assertEqual([int(r['year']) for r in elk], list(range(1995, 2020)))
        for r in elk:
            self.assertEqual(bool(r['range_calves_per_100_cows']), r['coverage']=='range')

    def test_wolf_age_and_group_totals(self):
        records = rows('wolf_demography.csv')
        self.assertEqual([int(r['year']) for r in records], list(range(2005, 2026)))
        dated = {r['date'][:4]:r for r in rows('wolves.csv')}
        for r in records:
            year = r['year']
            self.assertIn('#page=', r['source'])
            if year == '2014':
                self.assertEqual((r['adults'], r['surviving_pups'], r['total']), ('','17',''))
                continue
            groups = r['group_sizes'].split()
            self.assertEqual('?' in groups, year=='2009')
            self.assertEqual(sum(int(n) for n in groups if n!='?'), int(r['total']))
            self.assertEqual(int(r['adults']) + int(r['surviving_pups']), int(r['total']))
            if year in dated:
                self.assertEqual(r['total'], dated[year]['total'])
                self.assertEqual(r['surviving_pups'], dated[year]['pups'])

    def test_telemetry_and_prey_accounting(self):
        causes = ('wolf', 'cougar', 'hunter', 'vehicle', 'nutrition_or_exposure',
                  'unknown_natural', 'unknown')
        for r in rows('elk_telemetry.csv'):
            counts = [int(r[k]) for k in causes]
            self.assertGreaterEqual(min(counts), 0)
            self.assertEqual(sum(counts), int(r['deaths']))
        for r in rows('wolf_kills.csv'):
            self.assertLessEqual(int(r['elk'])+int(r['bison']), int(r['detected_kills']))
        survey = next(r for r in rows('elk.csv') if r['year']=='2019')
        self.assertEqual(round(100*629/(5510-629-214-524), 1),
                         float(survey['range_calves_per_100_cows']))

    def test_harvest_series_are_separate(self):
        early = rows('early_harvest.csv')
        self.assertEqual([int(r['winter_end']) for r in early], list(range(1995, 2005)))
        for r in early:
            self.assertEqual(bool(r['fall']), bool(r['total']))
            if r['total']:
                self.assertEqual(int(r['total']), int(r['fall']) + int(r['winter_or_late']))
        chart = rows('hd313_harvest.csv')
        self.assertEqual([int(r['license_year']) for r in chart], list(range(2017, 2023)))
        for r in chart:
            for k in ('antlered_approx', 'antlerless_approx'):
                self.assertEqual(int(r[k]) % 10, 0)
            self.assertEqual(bool(r['hunters']), bool(r['hunter_days']))
            if r['hunters']:
                self.assertGreaterEqual(int(r['hunter_days']), int(r['hunters']))
        overlap = sum(int(chart[0][k]) for k in ('antlered_approx','antlerless_approx'))
        self.assertLessEqual(abs(overlap-int(rows('harvest.csv')[-1]['total'])), 10)
