#!/usr/bin/env python3
"""Conditional arithmetic only, based on rounded published values in Freehand v1.

Nothing here is an observed rescore. Every output answers: if all three Freehand
FF5 runs were rescored to zero and nothing else changed, what would the published
aggregates become?
"""
import json
from decimal import Decimal as D
from statistics import NormalDist

N_TASKS = D(105)
FF5_MEAN = D('0.96')
# Table 2 means (Astra, ALE, 3 rounds) and Table 5 per-round scores.
TABLE2 = {'freehand': D('67.5'), 'codex': D('63.6'), 'pi': D('66.5')}
PER_ROUND = {
    'freehand': [D('67.0'), D('67.7'), D('67.7')],
    'codex': [D('65.6'), D('62.0'), D('63.1')],
    'pi': [D('65.1'), D('66.3'), D('68.1')],
}
# Table 11, Freehand vs Codex on ALE Astra: delta, 95% CI, unadjusted p.
CODEX_TEST = {'delta_pp': 3.9, 'ci_low': -0.0, 'ci_high': 8.2, 'p': 0.045}


def q(value: D) -> str:
    return str(value.quantize(D('0.000000001')))


def approximate_p(delta: float, se: float) -> float:
    z = abs(delta) / se
    return 2 * (1 - NormalDist().cdf(z))


def rescored_standard_error(mean: float, se: float, n: int, old_value: float, new_value: float) -> float:
    """Standard error of a mean of n paired task differences after one difference changes.

    Recovers the sum and the sum of squares from the reported mean and standard error,
    replaces one task difference and recomputes the sample standard error.
    """
    total = mean * n
    sum_sq = se * se * n * (n - 1) + n * mean * mean
    total2 = total - old_value + new_value
    sum_sq2 = sum_sq - old_value ** 2 + new_value ** 2
    mean2 = total2 / n
    var2 = (sum_sq2 - n * mean2 * mean2) / (n - 1)
    return (var2 / n) ** 0.5


def calculate():
    reduction = 100 * FF5_MEAN / N_TASKS
    corrected = TABLE2['freehand'] - reduction
    result = {
        'classification': 'CONDITIONAL_NOT_ACTUAL_RESCORE',
        'assumptions': [
            'FF5 mean belongs to same Astra ALE setting',
            'all three FF5 runs rescored to zero',
            '105 equally weighted tasks',
            'other scores unchanged',
            'published rounded scores used',
        ],
        'input': {
            'tasks': int(N_TASKS),
            'disputed_mean': str(FF5_MEAN),
            'freehand_percent': str(TABLE2['freehand']),
            'codex_percent': str(TABLE2['codex']),
            'pi_percent': str(TABLE2['pi']),
        },
        'output': {k: q(v) for k, v in {
            'drop_pp': reduction,
            'corrected_freehand_percent': corrected,
            'corrected_gap_codex_pp': corrected - TABLE2['codex'],
            'corrected_gap_pi_pp': corrected - TABLE2['pi'],
            'percent_of_original_codex_gap_removed': 100 * reduction / (TABLE2['freehand'] - TABLE2['codex']),
        }.items()},
    }
    # Same arithmetic from the per-round values (each itself rounded to 0.1).
    means = {k: sum(v) / D(len(v)) for k, v in PER_ROUND.items()}
    corrected_round = means['freehand'] - reduction
    result['per_round_check'] = {
        'source': 'Freehand v1 Table 5 per-round scores',
        'means': {k: q(v) for k, v in means.items()},
        'corrected_gap_codex_pp': q(corrected_round - means['codex']),
        'corrected_gap_pi_pp': q(corrected_round - means['pi']),
        'note': 'Per-round inputs are rounded to 0.1 pp, so a corrected Pi gap this small cannot be signed from published numbers.',
    }
    # Normal approximation to the effect on the paper's own paired test.
    t = CODEX_TEST
    z_reported = NormalDist().inv_cdf(1 - t['p'] / 2)
    se_from_p = t['delta_pp'] / z_reported
    se_from_ci = (t['ci_high'] - t['ci_low']) / (2 * 1.959963984540054)
    n = int(N_TASKS)
    ff5_diff_pp = float(100 * FF5_MEAN)  # Freehand 0.96 vs Codex 0.00 on this task
    corrected_delta = t['delta_pp'] - float(reduction)
    variants = {}
    for label, se in (('se_from_reported_p', se_from_p), ('se_from_reported_ci', se_from_ci)):
        se2 = rescored_standard_error(t['delta_pp'], se, n, ff5_diff_pp, 0.0)
        variants[label] = {
            'reported_se_pp': round(se, 6),
            'rescored_se_pp': round(se2, 6),
            'approx_p_after_rescore': round(approximate_p(corrected_delta, se2), 4),
        }
    result['approximate_significance'] = {
        'classification': 'APPROXIMATION_NOT_A_RECOMPUTED_TEST',
        'source': 'Freehand v1 Table 11, ALE GPT-6-astra, Freehand vs Codex',
        'reported': t,
        'method': ('Treat the paired comparison as a mean of 105 task-level differences with a normal '
                   'approximation. Recover the standard error from the reported p-value and, separately, '
                   'from the reported 95% interval; replace the FF5 difference of +96 pp with 0 and '
                   'recompute the mean and standard error.'),
        'corrected_delta_pp': round(corrected_delta, 6),
        'variants': variants,
        'limits': ('The paper used task-level sign-flip permutation and a two-level cluster bootstrap. '
                   'Rounding of the reported delta, p-value and interval also affects these numbers. '
                   'An exact answer needs the per-task, per-round records.'),
    }
    return result


if __name__ == '__main__':
    print(json.dumps(calculate(), indent=2))
