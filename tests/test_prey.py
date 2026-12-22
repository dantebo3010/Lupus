from collections import Counter
from datetime import date
import unittest

from tests.test_data import rows


class PreyRecords(unittest.TestCase):
    def test_flight_dates_and_optional_age_counts(self):
        flights = rows('bison_northern.csv')
        dates = [date.fromisoformat(r['date']) for r in flights]
        self.assertEqual(dates, sorted(set(dates)))
        self.assertEqual(Counter(d.year for d in dates),
                         {y: 2 if y == 2001 else 3 for y in range(2000, 2015)})
        for d, row in zip(dates, flights):
            self.assertIn(d.month, (6,7,8))
            self.assertEqual(bool(row['adults']), bool(row['calves']))
            if row['adults']:
                self.assertEqual(int(row['adults'])+int(row['calves']), int(row['observed']))

    def test_detections(self):
        records = rows('wolf_kills.csv')
        self.assertEqual([int(r['year']) for r in records], list(range(2000, 2026)))
        for row in records:
            self.assertIn('#page=', row['source'])
            self.assertGreater(int(row['detected_kills']), 0)
            self.assertGreaterEqual(min(int(row['elk']),int(row['bison'])), 0)
        self.assertEqual([int(r['detected_kills']) for r in records[:4]],
                         [113+210, 161+196, 132+206+8, 99+239+37])
