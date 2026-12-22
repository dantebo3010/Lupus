"""Evaluate central prediction intervals against held-out counts."""
from dataclasses import dataclass
from src.scoring import matched_groups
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
    results = {}
    for (species, horizon, level), methods, observed in matched_groups(
        intervals, outcomes, intervals=True
    ):
        for method, by_year in methods.items():
            hits, widths, scores = [], [], []
            for year, actual in observed.items():
                p = by_year[year]
                width = p.upper - p.lower
                miss = max(p.lower - actual, actual - p.upper, 0)
                hits.append(miss == 0)
                widths.append(width)
                scores.append(width + 2 * miss / (1-level))
            results[species, horizon, level, method] = {
                'years': tuple(observed), 'n': len(observed),
                'coverage': mean(hits) if observed else None,
                'mean_width': mean(widths) if observed else None,
                'interval_score': mean(scores) if observed else None,
            }
    return results
