import unittest
from datetime import date

from src.survey_calendar import compare, flight_dates, winter_year
from tests.test_data import rows


class CalendarTests(unittest.TestCase):
    def test_winter_boundary(self):
        self.assertEqual(winter_year(date(1994,12,21)), 1995)
        self.assertEqual(winter_year(date(1995,3,31)), 1995)
        with self.assertRaises(ValueError):
            winter_year(date(1995,4,1))
        self.assertEqual(flight_dates('12/21-23/2001'), [date(2001,12,21),date(2001,12,23)])
        with self.assertRaises(ValueError):
            flight_dates('12/23-21/2001')

    def test_conflicting_dates_and_unobserved_years(self):
        records = {r['winter_year']:r for r in rows('elk_survey_comparison.csv')}
        survey = records['1999']
        self.assertEqual(compare(survey, None)[3], 'date_conflict')
        sector = next(r for r in rows('elk_sectors.csv') if r['winter_year']=='1999')
        self.assertEqual(compare(survey, sector)[1:4],
                         (date(1999,1,30), date(1999,2,11), 'sector_dates_differ'))
        with self.assertRaises(ValueError):
            compare(survey, sector | {'inside_date':'1998-01-30'})
        self.assertEqual(compare(records['1997'], None)[1:4], ('', '', 'interpolated'))
