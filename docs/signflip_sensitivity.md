# Exact conditional sensitivity of the paired sign-flip test

This note supersedes the normal approximations in the v0.2.0 audit. It is a mathematical result about the test described in [Freehand v1, Appendix G.1](https://arxiv.org/html/2612.02442v1), not a recomputed test on Microsoft's run records.

## Assumptions and result

Let the paired task-level differences (Freehand minus Codex, averaging repetitions within each task) contain a disputed positive difference `a > 0`. Let `T > 0` be the sum of all other observed differences. Suppose the disputed difference is replaced by zero and every other difference remains unchanged. In the reported FF5 scenario, these assumptions correspond to an approximately 96-point task difference and a remaining sum near 313.5 percentage points across 104 tasks.

Write `p` for the original exact two-sided sign-flip probability and `q` for the exact probability after the replacement. The result is:

**p < q ≤ 2p.**

This concerns the exhaustive randomization distribution, not a particular finite Monte Carlo realization or a multiplicity-adjusted p-value.

## Proof

Let R denote the sum of the other task differences under independent uniform random signs. Its distribution is symmetric. Before the replacement, the observed sum is T + a and the randomized sum is R + s·a, where s is an independent uniform sign. Conditioning on s and using symmetry gives

```
p = P(R >= T) + P(R >= T + 2a).
q = 2 P(R >= T).
```

Since T > 0 and a > 0, the second tail is a subset of the first, giving q ≤ 2p and q ≥ p. The observed all-positive sign assignment places positive probability at R = T, so the inclusion is strict in the tail probabilities: q > p. Ties are included, matching the paper's stated absolute-value threshold. Scaling sums by a fixed task count does not change either test.

## Interpretation for the FF5 case

The published unadjusted p-value is 0.045, estimated using 50,000 random sign assignments and a plus-one correction. The Holm-adjusted p-value is 0.856. The exact original probability is not published, so multiplying the reported 0.045 by two does not establish an exact numerical upper bound on the corrected p-value. Nor does the relation determine whether the corrected unadjusted p-value crosses 0.05. That requires the paired task-level records. The adjusted result was already above 0.05.

The conditional mean reduction of 96 / 105 percentage points is unaffected by this correction to the statistical interpretation. The historical normal-approximation outputs remain archived for transparency; they should not be used to infer the exact corrected test.

## Executable checks

Run `python -m unittest discover -s tests -p test_signflip_bound.py -v`. The tests enumerate complete sign distributions using exact rational arithmetic on 1,340 synthetic vectors satisfying the assumptions, verify both inequalities and the tail identity, and include examples of a doubled p-value and a rescore that does not cross 0.05. These checks corroborate the algebra; they use no original Freehand scores or trajectories.
