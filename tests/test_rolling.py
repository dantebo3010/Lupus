import unittest
from unittest.mock import Mock

from src.rolling import Blocked, forecast, score


def synthetic():
    return [dict(year=str(y), species=s, mech_table2=str(n),
                 forecast_eligible='yes', release_source='https://example.org',
                 release_date=f'{y}-12-31')
            for y in range(2000, 2007)
            for s,n in [('elk', 1000+10*(y-2000)), ('wolves', 50)]]


PARAMS = (.18, 16000, 24, .25)


class RollingTests(unittest.TestCase):
    def test_no_future_data_and_no_teacher_forcing(self):
        data = synthetic()
        calibrate = Mock(return_value=PARAMS)
        forecasts, blocked = forecast(data, 2000, [2002, 2004], calibrate=calibrate)
        self.assertFalse(blocked)
        self.assertEqual(len(forecasts), 36)
        self.assertEqual([len(c.args[0]) for c in calibrate.call_args_list], [3, 5])
        data[6]['mech_table2'] = '99999'
        changed, _ = forecast(data, 2000, [2002], calibrate=calibrate)
        self.assertEqual(changed, [p for p in forecasts if p.origin==2002])
        self.assertEqual(calibrate.call_args_list[0], calibrate.call_args_list[-1])

    def test_missing_or_unverified_training_data_blocks_all_methods(self):
        for patch, reason in [({'forecast_eligible':'pending'}, 'review_pending'),
                              ({'mech_table2':'0'}, 'nonpositive_for_log_fit'),
                              ({'release_source':''}, 'release_evidence_missing'),
                              (None, 'missing')]:
            data = synthetic()
            if patch:
                data[1].update(patch)
            else:
                data.pop(1)
            calibrate = Mock()
            predictions, exclusions = forecast(data, 2000, [2003], calibrate=calibrate)
            self.assertFalse(predictions)
            self.assertEqual(exclusions, [Blocked(2003, 2000, 'wolves', reason)])
            calibrate.assert_not_called()

    def test_delayed_observations_become_usable(self):
        data = synthetic()
        data[0]['release_date'] = '2003-01-01'
        forecasts, blocked = forecast(data, 2000, [2002, 2003], calibrate=lambda _: PARAMS)
        self.assertEqual(blocked, [Blocked(2002, 2000, 'elk', 'released_later')])
        self.assertEqual({p.origin for p in forecasts}, {2003})

    def test_scores_and_shared_targets(self):
        forecasts, _ = forecast(synthetic(), 2000, [2002,2003], calibrate=lambda _: PARAMS)
        scores = score(forecasts, {(2003,'elk'): 1030, (2004,'elk'):1050, (2003,'wolves'):None})
        self.assertEqual(len(scores), 3)
        self.assertEqual({r['n'] for r in scores.values()}, {2})
        self.assertEqual(scores['elk',1,'trend']['mae'], 5)
        self.assertEqual(scores['elk',1,'persistence']['mae'], 15)
        self.assertAlmostEqual(scores['elk',1,'persistence']['rmse'], 250**.5)

    def test_real_calibration_on_synthetic_counts(self):
        forecasts, blocked = forecast(synthetic(), 2000, [2004])
        self.assertFalse(blocked)
        self.assertEqual(len(forecasts), 18)
        self.assertTrue(all(p.predicted >= 0 for p in forecasts))

    def test_bad_windows(self):
        for origins, horizons in [([2000],[1]), ([2001,2001],[1]), ([2001],[0]), ([2001],[1,1])]:
            with self.assertRaises(ValueError):
                forecast(synthetic(), 2000, origins, horizons)

    def test_methods_only_score_common_years(self):
        from src.rolling import Prediction
        inputs = [Prediction(2000,1,'elk','a',110), Prediction(2001,1,'elk','a',150),
                  Prediction(2001,1,'elk','b',130), Prediction(2002,1,'elk','b',180)]
        outcomes = {(2001,'elk'):100, (2002,'elk'):140, (2003,'elk'):200}
        result = score(inputs, outcomes)
        self.assertEqual(result['elk',1,'a']['errors'], {2002:10})
        self.assertEqual(result['elk',1,'b']['errors'], {2002:-10})
        self.assertEqual(score([inputs[0], inputs[-1]], outcomes), {})
        with self.assertRaises(ValueError):
            score(inputs + inputs[:1], outcomes)

    def test_invalid_counts_rejected_but_zero_allowed(self):
        from src.rolling import Prediction
        for n in (-1, float('nan'), float('inf')):
            with self.assertRaises(ValueError):
                score([Prediction(2000,1,'elk','a',n)], {})
            with self.assertRaises(ValueError):
                score([Prediction(2000,1,'elk','a',0)], {(2001,'elk'):n})
        result = score([Prediction(2000,1,'elk','a',0)], {(2001,'elk'):0})
        self.assertEqual(result['elk',1,'a']['mae'], 0)
