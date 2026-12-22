import unittest
from unittest.mock import patch

from src.model import advance
from src.recovery import TRUTH, experiment, future_mae, simulate


class RecoveryTests(unittest.TestCase):
    def test_equilibrium_does_not_identify_growth_and_capacity(self):
        # Both parameter sets give 0.1 per capita elk growth at this density.
        alternate = (.3, 7500, 20, .2)
        for params in (TRUTH, alternate):
            self.assertEqual(advance((5000, 50), params), (5000, 50))
        self.assertNotEqual(advance((5000, 25), TRUTH), advance((5000, 25), alternate))

    def test_survey_error_cannot_affect_future_latent_states(self):
        latent, measured = simulate((9000,40), TRUTH, 25, .05, 0)
        changed, noisy = simulate((9000,40), TRUTH, 25, .05, .05)
        self.assertEqual(latent, measured)
        self.assertEqual(latent, changed)
        self.assertNotEqual(latent, noisy)
        self.assertEqual((changed[:21], noisy[:21]), simulate((9000,40), TRUTH, 20, .05, .05))

    def test_clean_recursive_forecast(self):
        latent, _ = simulate((9000,40), TRUTH, 25)
        self.assertEqual(future_mae(latent[20], TRUTH, latent[21:]), (0,0))

    @patch('src.recovery.fit', return_value=TRUTH)
    def test_fit_only_sees_training_observations(self, mocked):
        self.assertEqual(len(list(experiment())), 8)
        self.assertEqual(mocked.call_count, 4)
        for call, (process, survey) in zip(mocked.call_args_list,
                                          [(0,0), (.05,0), (0,.05), (.05,.05)]):
            _, training = simulate((9000,40), TRUTH, 20, process, survey)
            self.assertEqual(call.args[0], training)
