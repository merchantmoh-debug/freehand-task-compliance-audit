import statistics
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import sensitivity as s
from sensitivity import calculate


class SensitivityTests(unittest.TestCase):
    def test_conditional_arithmetic(self):
        r = calculate()
        self.assertEqual(r['classification'], 'CONDITIONAL_NOT_ACTUAL_RESCORE')
        self.assertAlmostEqual(float(r['output']['drop_pp']), 96 / 105, places=8)
        self.assertAlmostEqual(float(r['output']['corrected_freehand_percent']), 67.5 - 96 / 105, places=8)
        self.assertAlmostEqual(float(r['output']['percent_of_original_codex_gap_removed']), 100 * (96 / 105) / 3.9, places=8)

    def test_per_round_means(self):
        r = calculate()['per_round_check']
        self.assertAlmostEqual(float(r['means']['freehand']), (67.0 + 67.7 + 67.7) / 3, places=8)
        self.assertAlmostEqual(float(r['corrected_gap_pi_pp']), (67.0 + 67.7 + 67.7) / 3 - 96 / 105 - 66.5, places=8)

    def test_rescored_standard_error_matches_direct_computation(self):
        diffs = [96.0, 10.0, -5.0, 0.0, 3.0, 7.5, -2.0, 0.0, 12.0, -1.0]
        n = len(diffs)
        mean = statistics.fmean(diffs)
        se = statistics.stdev(diffs) / n ** 0.5
        changed = [0.0] + diffs[1:]
        expected = statistics.stdev(changed) / n ** 0.5
        self.assertAlmostEqual(s.rescored_standard_error(mean, se, n, 96.0, 0.0), expected, places=10)

    def test_approximation_is_labelled(self):
        r = calculate()['approximate_significance']
        self.assertEqual(r['classification'], 'APPROXIMATION_NOT_A_RECOMPUTED_TEST')
        self.assertAlmostEqual(r['corrected_delta_pp'], 3.9 - 96 / 105, places=5)


if __name__ == '__main__':
    unittest.main()
