import csv
import unittest
from validate import ROOT, read_data


def rows(name):
    with (ROOT/name).open() as f:
        return list(csv.DictReader(f))


class SourceChecks(unittest.TestCase):
    def test_climate(self):
        old = {r['year']: r['snow_mm'] for r in rows('winter.csv')}
        climate = rows('data/climate.csv')
        self.assertEqual([int(r['year']) for r in climate], list(range(1995, 2026)))
        for r in climate:
            if r['year'] in old:
                self.assertEqual(float(r['mean_depth_mm'] or -1), float(old[r['year']] or -1))
            self.assertEqual(bool(r['precip_mm']), r['prcp_days'] == r['days'])
            for k, v in [('tmin_days','mean_min_c'), ('tmax_days','mean_max_c'), ('snow_days','mean_depth_mm')]:
                self.assertEqual(bool(r[v]), int(r[k]) >= .9*int(r['days']))

    def test_demography(self):
        wolves = rows('data/wolves.csv')
        self.assertEqual(int(wolves[0]['total']), read_data()[2023][1])
        for r in wolves:
            self.assertEqual(int(r['adults']) + int(r['pups']), int(r['total']))
        elk = rows('data/elk.csv')
        self.assertEqual([int(r['year']) for r in elk], list(range(1995, 2020)))
        for r in elk:
            self.assertEqual(bool(r['range_calves_per_100_cows']), r['coverage']=='range')
