import unittest
from datetime import date

from src.availability import assess, check_input
from tests.test_data import rows


class AvailabilityTests(unittest.TestCase):
    def test_release_and_review_are_both_required(self):
        cutoff = date(2014, 12, 31)
        row = dict(year='2014', mech_table2='42', release_date='2014-12-31',
                   release_source='https://example.org/record', forecast_eligible='yes')
        self.assertEqual(check_input(row, cutoff), 'eligible')
        for changes, status in [
            (dict(mech_table2=''), 'missing'),
            (dict(year='2015'), 'future_year'),
            (dict(forecast_eligible='pending'), 'review_pending'),
            (dict(forecast_eligible='no'), 'excluded'),
            (dict(release_date='2015-01-01'), 'released_later'),
            (dict(release_source=''), 'release_evidence_missing'),
            (dict(release_date='unknown'), 'compilation_not_yet_public'),
        ]:
            self.assertEqual(check_input(row | changes, cutoff), status)

    def test_both_inputs_even_for_wolf_only_outcome(self):
        audit = rows('audit.csv')
        result = list(assess(audit))
        self.assertEqual(len(result), 18)
        self.assertEqual([(r[2], r[3]) for r in result if r[0]==2023],
                         [('elk', '1727'), ('wolves', '60')])
        with self.assertRaises(ValueError):
            list(assess(audit + audit[:1]))

    def test_reviewed_release_has_evidence(self):
        for row in rows('audit.csv'):
            if row['forecast_eligible']=='yes':
                self.assertTrue(row['release_source'].startswith('https://'))
                date.fromisoformat(row['release_date'])

    def test_training_uses_fixed_cutoff_and_exact_values(self):
        from src.availability import training_inputs
        baseline = {2014: (2179, 42), 2015: (2119, 50)}
        row = dict(year='2014', species='wolves', mech_table2='42',
                   release_date='2015-01-01', release_source='https://example.org',
                   forecast_eligible='yes')
        result = list(training_inputs([row], baseline))
        self.assertEqual([r[-1] for r in result], ['missing', 'released_later'])
        row['release_date'] = '2014-12-31'
        self.assertEqual(list(training_inputs([row], baseline))[1][-1], 'eligible')
        row['mech_table2'] = '41'
        self.assertEqual(list(training_inputs([row], baseline))[1][-1], 'value_mismatch')
        with self.assertRaises(ValueError):
            list(training_inputs([row], {2013: (2287, 34)}))
