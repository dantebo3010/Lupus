"""Check the inputs to each retrospective one-year forecast, without refitting."""
import csv
from datetime import date

from src.validate import ROOT, SPECIES, CUTOFF, read_data

# Publication date of the compilation only. Earlier releases need separate evidence.
TABLE_PUBLISHED = date(2024, 10, 14)


def check_input(row, cutoff):
    """Check the exact index used in the baseline, never its comparator."""
    if not row['mech_table2']:
        return 'missing'
    if int(row['year']) > cutoff.year:
        return 'future_year'
    if row['forecast_eligible'] == 'no':
        return 'excluded'
    if row['release_date'] in ('', 'unknown'):
        return 'compilation_not_yet_public' if cutoff < TABLE_PUBLISHED else 'release_unverified'
    released = date.fromisoformat(row['release_date'])
    if released > cutoff:
        return 'released_later'
    if row['forecast_eligible'] != 'yes':
        return 'review_pending'
    if not row['release_source'].startswith('https://'):
        return 'release_evidence_missing'
    return 'eligible'


def index_records(records):
    by_year = {}
    for row in records:
        key = int(row['year']), row['species']
        if key in by_year:
            raise ValueError(f'Duplicate audit entry {key}')
        by_year[key] = row
    return by_year


def training_inputs(records, baseline):
    """The fixed model was fitted once, before the first held-out year."""
    indexed = index_records(records)
    cutoff = date(CUTOFF, 12, 31)
    for year in range(min(baseline), CUTOFF + 1):
        if year not in baseline:
            raise ValueError(f'Missing training year {year}')
        for species, value in zip(SPECIES, baseline[year], strict=True):
            row = indexed.get((year, species))
            if row is None or value is None or not row['mech_table2']:
                status = 'missing'
            elif int(row['mech_table2']) != value:
                status = 'value_mismatch'
            else:
                status = check_input(row, cutoff)
            yield year, species, value, cutoff, status


def assess(records):
    by_year = index_records(records)
    for year in sorted({y for y, _ in by_year if y > CUTOFF}):
        if not any(by_year[year, s]['mech_table2'] for s in SPECIES):
            continue
        cutoff = date(year-1, 12, 31)
        for species in SPECIES:
            row = by_year[year-1, species]
            yield year, cutoff, species, row['mech_table2'], check_input(row, cutoff)


def main():
    with (ROOT/'data/audit.csv').open(newline='') as f:
        records = list(csv.DictReader(f))
    results = list(assess(records))
    training = list(training_inputs(records, read_data()))
    with (ROOT/'reports/training_availability.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['year','species','baseline_value','proposed_cutoff','status'])
        writer.writerows(training)
    verified = sum(r[-1] == 'eligible' for r in training)
    print(f'Training records verified by the fixed cutoff: {verified}/{len(training)}')
    with (ROOT/'reports/availability.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['forecast_year','proposed_cutoff','input_species','input_value','status'])
        writer.writerows(results)
    years = {r[0] for r in results}
    blocked = {r[0] for r in results if r[-1] != 'eligible'}
    print(f'Both population inputs verified for {len(years-blocked)} of {len(years)} forecast years.')


if __name__ == '__main__':
    main()
