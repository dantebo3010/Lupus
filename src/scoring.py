"""Shared target selection for retrospective point and interval scores."""
from math import isfinite


def matched_groups(predictions, outcomes, *, intervals=False):
    """Match methods within species, horizon and optional interval level."""
    groups = {}
    for p in predictions:
        if type(p.origin) is not int or type(p.horizon) is not int or p.horizon < 1:
            raise ValueError('Expected an integer origin and positive integer horizon')
        key = (p.species, p.horizon)
        if intervals:
            if not 0 < p.level < 1 or not (0 <= p.lower <= p.upper and isfinite(p.upper)):
                raise ValueError('Invalid interval level or count bounds')
            key += (p.level,)
        elif not isfinite(p.predicted) or p.predicted < 0:
            raise ValueError('Invalid predicted count')
        by_year = groups.setdefault(key, {}).setdefault(p.method, {})
        year = p.origin + p.horizon
        if year in by_year:
            raise ValueError('Duplicate prediction for one target')
        by_year[year] = p

    for key, methods in groups.items():
        targets = set.intersection(*(set(values) for values in methods.values()))
        observed = {}
        for year in sorted(targets):
            actual = outcomes.get((year, key[0]))
            if actual is None:
                continue
            if not isfinite(actual) or actual < 0:
                raise ValueError('Invalid observed count')
            observed[year] = actual
        yield key, methods, observed
