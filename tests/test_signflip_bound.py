"""Exact finite checks of the conditional sign-flip bound; synthetic differences only."""
from fractions import Fraction
from itertools import product
import unittest


def exact_p(differences):
    """Two-sided exact paired sign-flip p-value, including ties."""
    observed = abs(sum(differences))
    count = sum(
        abs(sum(s * d for s, d in zip(signs, differences))) >= observed
        for signs in product((-1, 1), repeat=len(differences))
    )
    return Fraction(count, 2 ** len(differences))


class SignFlipBoundTests(unittest.TestCase):
    def test_exhaustive_small_vectors(self):
        checked = 0
        for n in range(1, 5):
            for rest in product(range(-2, 3), repeat=n):
                t = sum(rest)
                if t <= 0:
                    continue
                for a in range(1, 5):
                    before = exact_p((a, *rest))
                    after = exact_p((0, *rest))
                    extreme = sum(
                        sum(s * d for s, d in zip(signs, rest)) >= t + 2 * a
                        for signs in product((-1, 1), repeat=n)
                    )
                    self.assertEqual(before, after / 2 + Fraction(extreme, 2 ** n))
                    self.assertLess(before, after)
                    self.assertLessEqual(after, 2 * before)
                    checked += 1
        self.assertEqual(checked, 1340)

    def test_upper_bound_attained(self):
        rest = (1, 1, 1, 1, 1)
        self.assertEqual(exact_p((2, *rest)), Fraction(1, 32))
        self.assertEqual(exact_p((0, *rest)), Fraction(1, 16))

    def test_lower_bound_is_strict(self):
        rest = (4, -1)
        self.assertEqual(exact_p((1, *rest)), Fraction(3, 4))
        self.assertEqual(exact_p((0, *rest)), Fraction(1))

    def test_removal_need_not_cross_nominal_threshold(self):
        rest = (1,) * 6
        self.assertLess(exact_p((2, *rest)), Fraction(1, 20))
        self.assertLess(exact_p((0, *rest)), Fraction(1, 20))


if __name__ == '__main__':
    unittest.main()
