"""Evaluate central prediction intervals against held-out counts."""
from dataclasses import dataclass
from math import isfinite
from statistics import mean


@dataclass(frozen=True)
class Interval:
    origin: int
    horizon: int
    species: str
    method: str
    level: float
    lower: float
    upper: float


def evaluate_intervals(intervals, outcomes):
    """Score only matched targets within each species, horizon and level."""
    groups = {}
    for p in intervals:
        if not 0 < p.level < 1 or p.horizon < 1:
            raise ValueError('Invalid interval level or horizon')
        if not (0 <= p.lower <= p.upper and isfinite(p.upper)):
            raise ValueError('Expected ordered, finite, nonnegative count bounds')
        methods = groups.setdefault((p.species, p.horizon, p.level), {})
        by_year = methods.setdefault(p.method, {})
        year = p.origin + p.horizon
        if year in by_year:
            raise ValueError('Duplicate interval for one target')
        by_year[year] = p

    results = {}
    for (species, horizon, level), methods in groups.items():
        targets = set.intersection(*(set(values) for values in methods.values()))
        years = sorted(y for y in targets if outcomes.get((y, species)) is not None)
        for method, by_year in methods.items():
            hits, widths, scores = [], [], []
            for year in years:
                actual = outcomes[year, species]
                if not isfinite(actual) or actual < 0:
                    raise ValueError('Invalid observed count')
                p = by_year[year]
                width = p.upper - p.lower
                miss = max(p.lower - actual, actual - p.upper, 0)
                hits.append(miss == 0)
                widths.append(width)
                scores.append(width + 2 * miss / (1-level))
            results[species, horizon, level, method] = {
                'years': tuple(years), 'n': len(years),
                'coverage': mean(hits) if years else None,
                'mean_width': mean(widths) if years else None,
                'interval_score': mean(scores) if years else None,
            }
    return results
