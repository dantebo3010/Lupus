import unittest
from src.snow_audit import STATIONS, collect, compare
from tests.test_data import rows


class SnowAuditTests(unittest.TestCase):
    def test_flags_and_dates(self):
        station = STATIONS['mammoth']
        line = station+'200512SNWD'+'    0T  '+'    0P  '+'   50 X '+'-9999   '*28
        obs = collect([line], station)
        self.assertEqual(obs[2006], {(12,1):(0,'T'), (12,2):(0,'P')})
        with self.assertRaises(ValueError):
            collect([line,line], station)
        with self.assertRaises(ValueError):
            collect([line], STATIONS['tower'])

    def test_paired_means_need_shared_days(self):
        stations = {name:{2006:{i:(v,' ') for i in range(start,start+110)}}
                    for name,start,v in [('mammoth',0,5), ('tower',0,10), ('gardiner',10,1)]}
        row = list(compare(stations))[11]
        self.assertEqual(row['tower_minus_mammoth_mm'], 5)
        self.assertEqual(row['gardiner_mm'], 1)
        self.assertEqual(row['gardiner_paired_days'], 100)
        self.assertEqual(row['gardiner_minus_mammoth_mm'], '')

    def test_coverage_and_missing_winter(self):
        records = rows('snow_comparison.csv')
        self.assertEqual([int(r['year']) for r in records], list(range(1995,2026)))
        for r in records:
            for station in STATIONS:
                self.assertEqual(bool(r[station+'_mm']), int(r[station+'_days']) >= .9*int(r['days']))
        winter = records[11]
        self.assertEqual(winter['gardiner_presumed_zero'], '13')
        self.assertTrue(all(winter[s+'_mm']=='' for s in STATIONS))

    def test_rebuild_and_detect_changed_source(self):
        import json
        from src.snow_audit import SNAPSHOT, rebuild
        payload = json.loads(SNAPSHOT.read_text())
        rebuilt = [{k:str(v) for k,v in row.items()} for row in rebuild(payload)]
        self.assertEqual(rebuilt, rows('snow_comparison.csv'))
        payload[STATIONS['tower']]['records'].pop()
        with self.assertRaisesRegex(ValueError, 'checksum'):
            rebuild(payload)
