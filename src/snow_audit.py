"""Compare daily GHCN snow depth across Northern Range stations."""
import calendar
import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean
from urllib.request import urlopen

STATIONS = {'mammoth':'USC00489905', 'tower':'USC00489025', 'gardiner':'USC00243378'}
BASE = 'https://www.ncei.noaa.gov/pub/data/ghcn/daily/all/'


def collect(lines, station):
    winters = defaultdict(dict)
    seen = set()
    for line in lines:
        if line[:11] != station:
            raise ValueError('Unexpected station')
        year, month = int(line[11:15]), int(line[15:17])
        end = year + (month == 12)
        if line[17:21] != 'SNWD' or month not in (12,1,2,3) or not 1995 <= end <= 2025:
            continue
        if (year, month) in seen:
            raise ValueError('Duplicate snow month')
        seen.add((year, month))
        for day in range(calendar.monthrange(year, month)[1]):
            i = 21 + day*8
            depth = int(line[i:i+5])
            if depth >= 0 and line[i+6] == ' ':
                winters[end][month,day+1] = depth, line[i+5]
    return winters


def compare(stations):
    for y in range(1995, 2026):
        days = 121 + calendar.isleap(y)
        row = {'year':y, 'days':days}
        clean = {}
        for name in STATIONS:
            obs = stations[name].get(y, {})
            values = {d:v for d,(v,flag) in obs.items() if flag != 'P'}
            clean[name] = values
            row[name+'_days'] = len(values)
            row[name+'_presumed_zero'] = len(obs)-len(values)
            row[name+'_trace'] = sum(flag == 'T' for _,flag in obs.values())
            row[name+'_mm'] = round(mean(values.values()), 3) if len(values) >= .9*days else ''
        for name in ('tower', 'gardiner'):
            shared = clean[name].keys() & clean['mammoth'].keys()
            row[name+'_paired_days'] = len(shared)
            row[name+'_minus_mammoth_mm'] = (
                round(mean(clean[name][d]-clean['mammoth'][d] for d in shared), 3)
                if len(shared) >= .9*days else '')
        yield row


if __name__ == '__main__':
    stations = {}
    for name, station in STATIONS.items():
        with urlopen(BASE + station + '.dly', timeout=45) as f:
            stations[name] = collect(f.read().decode('ascii').splitlines(), station)
    result = list(compare(stations))
    path = Path(__file__).resolve().parents[1]/'data'/'snow_comparison.csv'
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, result[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(result)
