"""Retrospective one-year forecasts using lagged environmental indicators."""
import csv
from math import exp, log
from statistics import mean, pstdev
from src.validate import ROOT, SPECIES, CUTOFF, read_data
from src.model import advance, fit


def series(file, field):
    with (ROOT/'data'/file).open() as f:
        return {int(r['year']): float(r[field]) for r in csv.DictReader(f) if r[field]}


def adjustment(errors, features):
    """Ridge regression of log forecast errors, with an unpenalized intercept."""
    years = sorted(errors)
    intercept = mean(errors.values())
    columns = []
    for feature in features:
        values = [feature[y] for y in years]
        center, scale = mean(values), pstdev(values)
        columns.append({y: (v-center)/scale for y, v in feature.items()})
    # Coordinate descent, penalty equal to sample size for standardized columns.
    beta = [0.] * len(columns)
    def predict(y):
        return intercept + sum(b*x[y] for b, x in zip(beta, columns))
    for _ in range(40):
        for i, col in enumerate(columns):
            beta[i] = 0
            beta[i] = mean(col[y]*(errors[y]-predict(y)) for y in years)/2
    return predict


def experiment(data, snow, hunt):
    params = fit([data[y] for y in sorted(data) if y <= CUTOFF])
    for window, years in [('paired', sorted(snow.keys() & hunt.keys())),
                          ('snow_only', sorted(snow))]:
        base = {y: advance(data[y], params) for y in years}
        methods = {'bias_only': [], 'snow': [snow]}
        if window == 'paired':
            methods.update(harvest=[hunt], both=[snow, hunt])
        for i, species in enumerate(SPECIES):
            errors = {y: log(data[y+1][i]/base[y][i]) for y in years if y+1 <= CUTOFF}
            corrections = {name: adjustment(errors, xs) for name, xs in methods.items()}
            for y in years:
                actual = data[y+1][i]
                if y+1 <= CUTOFF or actual is None:
                    continue
                forecasts = {'unchanged': data[y][i], 'original': base[y][i]}
                forecasts.update({name: base[y][i]*exp(fn(y)) for name, fn in corrections.items()})
                for method, prediction in forecasts.items():
                    yield (window, species, y+1, method, actual, prediction, abs(actual-prediction))


def main():
    rows = list(experiment(read_data(), series('winter.csv','snow_mm'), series('harvest.csv','total')))
    with (ROOT/'reports/driver_predictions.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['window','species','year','method','published','forecast','absolute_error'])
        writer.writerows(rows)
    page = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Winter and harvest test</title>
<style>body{max-width:740px;margin:auto;font:15px/1.5 var(--font-sans,system-ui)}
section{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}
div{display:grid;grid-template-columns:6em 1fr 3.4em;align-items:center;font-size:14px}
i{height:10px;background:var(--chart-1,#19796f)}span{text-align:right;font-variant-numeric:tabular-nums}
h3{margin-bottom:4px}@media(max-width:510px){section{grid-template-columns:1fr}}</style>
<body><strong>Northern Range · Mean absolute error in animals</strong>
<br>Shorter bars indicate better one-year forecasts. Each panel has its own scale."""
    for window, title in [('paired','Shared test years · 2015–2018'),('snow_only','Longer snow test · 2015–2022 for elk, through 2023 for wolves')]:
        page += f'<h3>{title}</h3><section>'
        for species in SPECIES:
            groups = {}
            for w, s, year, method, actual, prediction, error in rows:
                if (w,s) == (window,species):
                    groups.setdefault(method, []).append(error)
            scores = {k:mean(v) for k,v in groups.items()}
            print(window,species,{k:round(v,2) for k,v in scores.items()})
            page += f'<article><b>{species.title()}</b>'
            for k, v in scores.items():
                label = k.replace('_',' ').capitalize()
                page += f'<div>{label}<i style="width:{100*v/max(scores.values())}%"></i><span>{v:.1f}</span></div>'
            page += '</article>'
        page += '</section>'
    page += """<p>Unchanged repeats last year's count. Original uses the fitted predator–prey equations.
Bias only corrects their average log error. Snow, harvest and both include that correction.
Each window fits corrections separately using only pre-2015 outcomes.</p>
<p>Four paired years give limited evidence. Snow is a single-station proxy and harvest covers a wider herd.</p></body></html>"""
    (ROOT/'reports/drivers.html').write_text(page, encoding='utf8')


if __name__ == '__main__':
    main()
