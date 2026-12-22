import unittest

from tests.test_data import rows


class SourceComparisons(unittest.TestCase):
    def test_annual_chart_labels(self):
        ledger = {r['year']: r for r in rows('audit.csv') if r['species'] == 'wolves'}
        charts = rows('wolf_charts.csv')
        self.assertEqual([int(r['year']) for r in charts], list(range(1995, 2003)))
        differences = {}
        for r in charts:
            year = r['year']
            for area in ('north', 'park'):
                earlier = r[area + '_fig5_2001']
                later = r[area + '_fig6_2002']
                self.assertEqual(earlier, '' if year == '2002' else later)
            delta = int(r['north_fig6_2002']) - int(ledger[year]['early_winter_approx'])
            if delta:
                differences[int(year)] = delta
        self.assertEqual(differences, {1996: 5, 1998: 6, 1999: 9, 2000: 7, 2001: 7, 2002: 6})
        # Non-northern estimates from the two narratives on PDF page 12.
        for r, old, new in zip(charts[-3:], (52, 61, None), (None, 55, 70)):
            northern = int(ledger[r['year']]['comparator'])
            park = int(r['park_fig6_2002'])
            if old is not None:
                self.assertGreater(northern + old, park)
            if new is not None:
                self.assertEqual(northern + new, park)

    def test_1996_monitoring_vs_roster(self):
        roster = {p['group']: int(p['size']) for p in rows('wolf_packs.csv')
                  if p['year'] == '1996'}
        self.assertEqual(roster, {'Rose Creek': 10, 'Druid Peak': 5, 'Leopold': 5})
        monitoring = {'Rose Creek': 11, 'Druid Peak': 5, 'Leopold': 5}
        self.assertEqual({k: monitoring[k] - roster[k] for k in roster},
                         {'Rose Creek': 1, 'Druid Peak': 0, 'Leopold': 0})
