import csv
import unittest
from src.drivers import ROOT, experiment, read_data, series


class DriverTest(unittest.TestCase):
    def test_sources_and_forecasts(self):
        snow = series('winter.csv', 'snow_mm')
        harvest = series('harvest.csv', 'total')
        self.assertNotIn(2006, snow)
        self.assertEqual(len(snow), 27)
        with (ROOT/'data/harvest.csv').open() as f:
            for r in csv.DictReader(f):
                self.assertEqual(int(r['late'])+int(r['general']), int(r['total']))
        data = read_data()
        rows = list(experiment(data, snow, harvest))
        self.assertEqual(len(rows), 4*2*6 + 17*4)
        self.assertEqual({r[2] for r in rows if r[0]=='paired'}, set(range(2015,2019)))
        harvest[2017] += 100
        changed = list(experiment(data, snow, harvest))
        differences = [r for r, s in zip(rows, changed) if r != s]
        self.assertEqual(len(differences), 4)
        self.assertTrue(all(r[2]==2018 and r[3] in ('both','harvest') for r in differences))
