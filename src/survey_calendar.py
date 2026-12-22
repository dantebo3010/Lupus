"""Compare winter-year labels with flight dates without modifying source records."""
import csv
from datetime import date

from src.validate import ROOT


def flight_dates(printed):
    """Parse US dates, comma-separated flights and within-month ranges."""
    if not printed:
        return []
    result = []
    for token in printed.split(','):
        month, days, year = token.strip().split('/')
        first, *end = days.split('-')
        if len(end) > 1 or (end and int(end[0]) < int(first)):
            raise ValueError(f'Invalid day range: {token}')
        result.extend(date(int(year), int(month), int(d)) for d in [first, *end])
    return sorted(result)


def winter_year(day):
    if day.month not in (12, 1, 2, 3):
        raise ValueError(f'Outside December–March audit window: {day}')
    return day.year + (day.month == 12)


def compare(survey, sector):
    year = int(survey['winter_year'])
    printed = flight_dates(survey['survey_dates_as_printed'])
    if not printed:
        if survey['basis'] != 'full_series_interpolation':
            raise ValueError(f'Undated survey for {year}')
        return year, '', '', 'interpolated', ''
    dates = printed
    status = 'aligned' if all(winter_year(d) == year for d in dates) else 'date_conflict'
    source = ''
    if sector:
        dates = sorted(date.fromisoformat(sector[k]) for k in ('inside_date', 'outside_date'))
        source = sector['source']
        if int(sector['winter_year']) != year or any(winter_year(d) != year for d in dates):
            raise ValueError(f'Sector dates outside winter {year}')
        if dates != printed:
            status = 'sector_dates_differ'
    return year, dates[0], dates[-1], status, source


def main():
    with (ROOT/'data/elk_sectors.csv').open() as f:
        sectors = {r['winter_year']: r for r in csv.DictReader(f)}
    with (ROOT/'data/elk_survey_comparison.csv').open() as f:
        results = [compare(r, sectors.get(r['winter_year'])) for r in csv.DictReader(f)]
    with (ROOT/'reports/survey_calendar.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['winter_year','first_flight','last_flight','status','sector_source'])
        writer.writerows(results)


if __name__ == '__main__':
    main()
