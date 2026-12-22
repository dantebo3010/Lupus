"""Historical evaluation of the simulator. Python 3, standard library only."""
import csv
from math import sqrt
from src.model import advance, fit
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
CUTOFF = 2014
SPECIES = ('elk', 'wolves')


def read_data():
    with (ROOT/'data/northern_range.csv').open() as f:
        return {int(r['year']): tuple(int(r[s]) if r[s] else None for s in SPECIES)
                for r in csv.DictReader(f)}


def evaluate(data, params):
    trajectory = data[CUTOFF]
    rows = []
    for year in range(CUTOFF+1, max(data)+1):
        previous = data[year-1]
        step = advance(previous, params)
        trajectory = advance(trajectory, params)
        for i, species in enumerate(SPECIES):
            actual = data[year][i]
            if actual is not None:
                rows.append((year, species, actual, step[i], previous[i],
                             trajectory[i], data[CUTOFF][i]))
    return rows


def metrics(rows, species, column):
    errors = [r[column]-r[2] for r in rows if r[1] == species]
    return len(errors), mean(map(abs, errors)), sqrt(mean(x*x for x in errors))


def main():
    data = read_data()
    params = fit([data[y] for y in sorted(data) if y <= CUTOFF])
    print('growth, capacity, kills, loss', params)
    rows = evaluate(data, params)
    methods = ['one_year', 'previous_count', 'from_2014', 'constant_2014']
    with (ROOT/'reports/predictions.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['year','species','published',*methods])
        writer.writerows(rows)
    print('species method n MAE RMSE')
    for species in SPECIES:
        for col, method in enumerate(methods, 3):
            print(species, method, *metrics(rows, species, col))
    report(rows, params)


def report(rows, params):
    page = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Northern Range forecast test</title>
<style>
body{max-width:780px;margin:auto;font:15px/1.5 var(--font-sans,system-ui)}
svg{width:100%;height:auto;display:block}text{fill:currentColor;font-size:15px}
table{width:100%;font-variant-numeric:tabular-nums;border-collapse:collapse}
td,th{text-align:right;padding:4px;border-bottom:1px solid var(--border,#9996)}
td:first-child,th:first-child{text-align:left}
h3{margin:12px 0 0}p{margin:6px 0}
</style><body><strong>Yellowstone Northern Range · Forecast test</strong>
<p>Fitted on 1995–2014. Lower errors are better.</p>
<b>● Published</b> &nbsp; <b style="color:var(--chart-1,#178578)">━ One year ahead</b>
&nbsp; <b style="color:var(--chart-2,#c06727)">┅ From 2014</b>"""
    for species in SPECIES:
        subset = [r for r in rows if r[1] == species]
        low, high = (1200, 2400) if species == 'elk' else (0, 90)
        def x(i):
            return 65 + 536*i/(len(subset)-1)
        def y(n):
            return 156 - 138*(n-low)/(high-low)
        page += f'<h3>{species.title()}</h3><svg viewBox="0 0 640 190" role="img" aria-label="{species} forecasts and published counts">'
        for j in range(4):
            n = low+(high-low)*j/3
            page += f'<path d="M54 {y(n)}h568" stroke="currentColor" opacity=".18"/><text x="1" y="{y(n)+5}">{n:.0f}</text>'
        for i, row in enumerate(subset):
            page += f'<text x="{x(i)}" y="182" text-anchor="middle">{row[0]}</text>'
        for col, color, dash in [(5,'var(--chart-2,#c06727)','7 4'),
                                 (3,'var(--chart-1,#178578)','none'), (2,'currentColor','none')]:
            points = ' '.join(f'{x(i)},{y(r[col])}' for i,r in enumerate(subset))
            page += f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2.5" stroke-dasharray="{dash}"/>'
            for i,r in enumerate(subset):
                page += f'<circle cx="{x(i)}" cy="{y(r[col])}" r="3.4" fill="{color}"><title>{r[0]} · {r[col]:.1f}</title></circle>'
        page += '</svg><table><tr><th>Mean absolute error</th><th>Model</th><th>Unchanged count</th></tr>'
        for col, name in [(3,'One year ahead'), (5,'From 2014')]:
            page += f'<tr><td>{name}</td><td>{metrics(rows,species,col)[1]:.1f}</td><td>{metrics(rows,species,col+1)[1]:.1f}</td></tr>'
        page += '</table>'
    page += """<p>One-year forecasts start from last year's published figures. The longer forecast starts in 2014 and receives no updates. Both lose to holding the starting count constant.</p>
<p>Source · <a href="https://doi.org/10.1002/wlb3.01358">Mech (2024), Table 2</a>. No 2023 elk value. These are regional indices, with uncertain survey comparability.</p>"""
    page += '<details><summary>Fitted simulator parameters</summary>'
    for label, value in zip(['Elk growth','Capacity','Maximum kills','Wolf loss'], params):
        page += f'<p>{label} = {value:.5g}</p>'
    (ROOT/'reports/validation.html').write_text(page+'</details></body></html>', encoding='utf8')


if __name__ == '__main__':
    main()
