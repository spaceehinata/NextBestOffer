import unittest
from src.experiment import simulate_ab


class ExperimentTests(unittest.TestCase):
    def test_randomized_experiment_result_valid(self):
        result = simulate_ab(n_per_arm=800, baseline_rate=.18, relative_lift=.08, seed=11)
        self.assertEqual(result["n_per_arm"], 800)
        self.assertTrue(0 <= result["observed_control"] <= 1)
        self.assertTrue(0 <= result["observed_treatment"] <= 1)
        self.assertLessEqual(result["ci_lower"], result["ci_upper"])
        self.assertTrue(0 <= result["two_sided_p_value"] <= 1)
        self.assertAlmostEqual(result["assumed_true_treatment"], .18 * 1.08)

    def test_bad_probability_rejected(self):
        with self.assertRaises(ValueError):
            simulate_ab(n_per_arm=800, baseline_rate=.9, relative_lift=.5)
