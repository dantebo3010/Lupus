import unittest
from src import validate as v


class HistoricalTest(unittest.TestCase):
    def test_split_and_missing_data(self):
        data = v.read_data()
        training = [data[y] for y in range(1995, 2015)]
        params = v.fit(training)
        rows = v.evaluate(data, params)
        self.assertEqual(len(rows), 17)
        self.assertEqual(rows[-1][:3], (2023, 'wolves', 69))
        self.assertEqual(v.metrics(rows, 'elk', 4)[:2], (8, 87))
        self.assertAlmostEqual(v.metrics(rows, 'elk', 3)[1], 173.87, places=2)
        self.assertAlmostEqual(v.metrics(rows, 'wolves', 3)[1], 13.41, places=2)
        data[2015] = (3000, 80)
        changed = v.evaluate(data, params)
        self.assertEqual(rows[0][3], changed[0][3])
        self.assertNotEqual(rows[2][3], changed[2][3])
        self.assertEqual([r[5] for r in rows], [r[5] for r in changed])
