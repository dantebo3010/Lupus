"""Regenerate seasonal summaries from NOAA's GHCN-Daily fixed-width file."""
import calendar
import csv
from pathlib import Path
from statistics import mean
from urllib.request import urlopen

URL = 'https://www.ncei.noaa.gov/pub/data/ghcn/daily/all/USC00489905.dly'


def winters(lines):
    readings = {y: [] for y in range(1995, 2023)}
    for line in lines:
        month = int(line[15:17])
        year = int(line[11:15])
        end = year + (month == 12)
        if end not in readings or month not in (12, 1, 2, 3) or line[17:21] != 'SNWD':
            continue
        for day in range(calendar.monthrange(year, month)[1]):
            i = 21 + 8*day
            depth = int(line[i:i+5])
            if depth >= 0 and line[i+6] == ' ':
                readings[end].append(depth)
    for year, values in readings.items():
        days = 121 + calendar.isleap(year)
        yield year, len(values), days, round(mean(values), 3) if len(values) >= .9*days else ''


if __name__ == '__main__':
    with urlopen(URL, timeout=40) as response:
        rows = list(winters(response.read().decode('ascii').splitlines()))
    with Path(__file__).resolve().parents[1].joinpath('data', 'winter.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['year', 'valid_days', 'days', 'snow_mm'])
        writer.writerows(rows)
