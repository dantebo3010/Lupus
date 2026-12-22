"""Expanding-window evaluation. Callers supply the records and evaluation years."""
from dataclasses import dataclass
from datetime import date
from math import sqrt
from statistics import mean

from src.availability import check_input, index_records
from src.scoring import matched_groups
from src.model import advance, fit
from src.validate import SPECIES


@dataclass(frozen=True)
class Prediction:
    origin: int
    horizon: int
    species: str
    method: str
    predicted: float


@dataclass(frozen=True)
class Blocked:
    origin: int
    year: int
    species: str
    reason: str


def forecast(records, start, origins, horizons=(1, 3, 5), calibrate=fit):
    """Fit once per valid origin. Return predictions and explicit exclusions."""
    origins, horizons = tuple(origins), tuple(horizons)
    if not horizons or len(set(horizons)) != len(horizons) or any(
        type(h) is not int or h < 1 for h in horizons
    ):
        raise ValueError('Expected unique positive integer horizons')
    if len(set(origins)) != len(origins) or any(y < start + 1 for y in origins):
        raise ValueError('Expected distinct origins with at least two training years')
    indexed = index_records(records)
    predictions, blocked = [], []
    for origin in sorted(origins):
        cutoff = date(origin, 12, 31)
        training = []
        exclusions = []
        for year in range(start, origin + 1):
            pair = []
            for species in SPECIES:
                row = indexed.get((year, species))
                status = check_input(row, cutoff) if row else 'missing'
                if status == 'eligible' and int(row['mech_table2']) <= 0:
                    status = 'nonpositive_for_log_fit'
                if status != 'eligible':
                    exclusions.append(Blocked(origin, year, species, status))
                else:
                    pair.append(int(row['mech_table2']))
            if len(pair) == len(SPECIES):
                training.append(tuple(pair))
        if exclusions:
            blocked.extend(exclusions)
            continue

        params = calibrate(tuple(training))
        state = latest = training[-1]
        # Average annual change over at most three recent transitions.
        span = min(3, len(training)-1)
        slopes = [(a-b)/span for a,b in zip(latest, training[-span-1])]
        for step in range(1, max(horizons)+1):
            state = advance(state, params)
            if step not in horizons:
                continue
            for i, species in enumerate(SPECIES):
                values = {'persistence': latest[i],
                          'trend': max(0, latest[i] + step*slopes[i]),
                          'predator_prey': state[i]}
                for method, value in values.items():
                    predictions.append(Prediction(origin, step, species, method, value))
    return predictions, blocked


def score(predictions, outcomes):
    """Join independently reviewed outcomes keyed by (year, species) after fitting."""
    results = {}
    for key, methods, observed in matched_groups(predictions, outcomes):
        if not observed:
            continue
        for method, by_year in methods.items():
            errors = {y: by_year[y].predicted - actual for y, actual in observed.items()}
            results[key + (method,)] = {
                'n': len(errors),
                'errors': errors,
                'mae': mean(map(abs, errors.values())),
                'rmse': sqrt(mean(x*x for x in errors.values())),
            }
    return results
