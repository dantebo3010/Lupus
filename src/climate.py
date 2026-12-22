"""Build a review dataset from NOAA Mammoth daily observations."""
import calendar
import csv
from pathlib import Path
from urllib.request import urlopen
from src.winter import URL

FIELDS = ('TMIN', 'TMAX', 'PRCP', 'SNWD')


def summarize(lines):
    records = {y: {k: {} for k in FIELDS} for y in range(1995, 2026)}
    for line in lines:
        year, month, field = int(line[11:15]), int(line[15:17]), line[17:21]
        end = year + (month == 12)
        if end not in records or field not in FIELDS or month not in (12, 1, 2, 3):
            continue
        for day in range(calendar.monthrange(year, month)[1]):
            i = 21 + day*8
            value = int(line[i:i+5])
            if value == -9999 or line[i+6] != ' ':
                continue
            key = (month, day)
            if key in records[end][field]:
                raise ValueError('Duplicate station day')
            records[end][field][key] = value
    for year, series in records.items():
        days = 121 + calendar.isleap(year)
        row = [year, days]
        for field, data in series.items():
            n = len(data)
            divisor = 10 if field == 'PRCP' else n if field == 'SNWD' else 10*n
            required = days if field == 'PRCP' else days*.9
            row.extend([n, round(sum(data.values())/divisor, 3) if n >= required else ''])
        yield row


if __name__ == '__main__':
    with urlopen(URL, timeout=40) as f:
        rows = list(summarize(f.read().decode('ascii').splitlines()))
    with Path(__file__).resolve().parents[1].joinpath('data').joinpath('climate.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['year','days','tmin_days','mean_min_c','tmax_days','mean_max_c',
                         'prcp_days','precip_mm','snow_days','mean_depth_mm'])
        writer.writerows(rows)
