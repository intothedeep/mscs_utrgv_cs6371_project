"""Hand-worked checks of analyze.py --selfcheck (M1-06, results/reviews/M1_recover_analyst.md 1).

Every expected value below was worked out on paper. None is taken from the functions under test.
The functions arrive as an argument (`rules`), so a changed analyze.py is what gets checked, and this
file never imports analyze.py (which may be running as __main__).
"""
from __future__ import annotations

from typing import Any

import numpy as np

__all__ = ["selfcheck", "prereg_selfcheck"]

TOL = 1e-9
# Cases B and C hold only while the tail t = (1 - level) / 2 lies inside one block of the
# Binomial(10, 1/2) table of analyst 1.2: P(K <= 1) = 11/1024 < t < P(K <= 2) = 56/1024.
# These bounds describe the test data, not the rule, so they may be typed here.
TAIL_LOW, TAIL_HIGH = 11 / 1024, 56 / 1024
MIN_RESAMPLES = 2000
TEN_SEEDS_C = [100.0] * 5 + [300.0] * 5

# Case D input: 10 distinct pairs, so no two draws tie (analyst 1.4).
D_CONTROL = np.array([101, 113, 97, 130, 88, 142, 105, 119, 93, 126], dtype=float)
D_TREATMENT = np.array([104, 105, 109, 135, 86, 151, 120, 113, 97, 133], dtype=float)


def _interval_lines(case: str, label: str, got: tuple[float, float], want: tuple[float, float]) -> list[str]:
    if abs(got[0] - want[0]) <= TOL and abs(got[1] - want[1]) <= TOL:
        return []
    return [f"bootstrap case {case}: {label} interval [{got[0]:.6f}, {got[1]:.6f}], "
            f"hand value [{want[0]:.6f}, {want[1]:.6f}]"]


def _bootstrap_case(case: str, control: np.ndarray, treatment: np.ndarray, point: float,
                    interval: tuple[float, float] | None, diff_interval: tuple[float, float] | None,
                    word: str, crit: dict, rules: Any) -> list[str]:
    rule = crit["decision_rule"]
    lo, hi, d_lo, d_hi = rules.bootstrap_interval(control, treatment, rule["n_resamples"],
                                                  rule["bootstrap_seed"], rule["interval_level"])
    bad: list[str] = []
    if interval is not None:
        bad += _interval_lines(case, "improvement", (lo, hi), interval)
    if diff_interval is not None:
        bad += _interval_lines(case, "difference", (d_lo, d_hi), diff_interval)
    got = rules.decide(lo, hi, crit["verdict"])
    if got != word:
        bad.append(f"bootstrap case {case}: verdict {got}, hand value {word}")
    if abs(rules.improvement(control, treatment) - point) > TOL:
        bad.append(f"bootstrap case {case}: point improvement {rules.improvement(control, treatment):.6f}, "
                   f"hand value {point}")
    return bad


def _stream_cases(crit: dict, rules: Any) -> list[str]:
    """Case D: no hand number. The output must follow the seed and the resample count."""
    rule = crit["decision_rule"]
    n, seed, level = rule["n_resamples"], rule["bootstrap_seed"], rule["interval_level"]

    def run(count: int, s: int) -> tuple[float, ...]:
        return rules.bootstrap_interval(D_CONTROL, D_TREATMENT, count, s, level)

    bad = []
    if run(n, seed) != run(n, seed):
        bad.append("bootstrap case D1: the same seed and count gave two different intervals")
    if run(n, seed) == run(n, seed + 1):
        bad.append("bootstrap case D2: a changed seed gave the same interval (seed is ignored)")
    if run(n, seed) == run(n // 2, seed):
        bad.append("bootstrap case D3: a changed resample count gave the same interval (count is ignored)")
    return bad


def selfcheck(crit: dict, rules: Any) -> list[str]:
    """Failure lines. Empty list = pass.

    Hand-worked Wilcoxon example (done on paper, not taken from the function):
      d = [2, -1, 2, 3, -3, 4, 5, 5], no zero, n = 8
      |d| sorted 1 | 2 2 | 3 3 | 4 | 5 5  ->  ranks 1 | 2.5 2.5 | 4.5 4.5 | 6 | 7.5 7.5
      positive: 2, 2, 3, 4, 5, 5 -> W+ = 2.5 + 2.5 + 4.5 + 6 + 7.5 + 7.5 = 30.5
      (negative: 1, 3 -> W- = 1 + 4.5 = 5.5; W+ + W- = 36 = 8 * 9 / 2)
      mean = 8 * 9 / 4 = 18
      var  = 8 * 9 * 17 / 24 - 3 * (2^3 - 2) / 48 = 51 - 0.375 = 50.625
      z    = (30.5 - 18) / sqrt(50.625) = 12.5 / 7.11513 = 1.7568
      p    = 2 * (1 - Phi(1.7568)) = 0.0789 (normal table: Phi(1.75) = 0.95994, Phi(1.76) = 0.96080)
    Holm example: p = [0.01, 0.04, 0.03], m = 3 -> sorted .01 .03 .04
      3 * .01 = .03 | max(.03, 2 * .03 = .06) = .06 | max(.06, 1 * .04) = .06
      so adjusted = [0.03, 0.06, 0.06] in input order.
    Bootstrap cases A to D: analyst file 1.4. Cases B and C use 10 seeds of two pair types, 5 each.
    A resample is then fixed by K, the number of type X draws. The percentile points fall inside one
    K block, so the interval is exact for any seed:
      B: control 100 x5, 300 x5, treatment 110 x5, 300 x5. improvement = 5K / (15 - K), K = 2 and 8,
         so [10/13, 40/7]. difference = K, so [2, 8]. point 100 * 5 / 200 = 2.5.
      C: treatment 110 x5, 310 x5. Every pair differs by 10, so the difference interval is [10, 10].
         improvement = 50 / (15 - K), so [50/13, 50/7]. point 100 * 10 / 200 = 5.
    """
    bad: list[str] = []
    w_plus, n, z, p = rules.wilcoxon(np.array([2, -1, 2, 3, -3, 4, 5, 5], dtype=float))
    if not (w_plus == 30.5 and n == 8 and abs(z - 1.7568) < 5e-4 and abs(p - 0.0789) < 5e-4):
        bad.append(f"wilcoxon: got W+={w_plus} n={n} z={z:.4f} p={p:.4f}, hand value 30.5 8 1.7568 0.0789")
    if not np.allclose(rules.holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06]):
        bad.append(f"holm: got {rules.holm([0.01, 0.04, 0.03])}, hand value [0.03, 0.06, 0.06]")

    base = 100.0 + 5.0 * np.arange(20)
    # Case A: q = 1.2 c gives improvement 20 in every resample, so the interval is [20, 20].
    bad += _bootstrap_case("A improves", base, 1.2 * base, 20.0, (20.0, 20.0), None, "improves", crit, rules)
    bad += _bootstrap_case("A worse", base, 0.8 * base, -20.0, (-20.0, -20.0), None, "worse", crit, rules)
    # Not resolved: the interval of a +-10 swing around equal means must hold 0.
    control, treatment = np.full(20, 100.0), np.tile([110.0, 90.0], 10)
    bad += _bootstrap_case("not resolved", control, treatment, 0.0, None, None, "not resolved", crit, rules)
    rule = crit["decision_rule"]
    lo, hi, _, _ = rules.bootstrap_interval(control, treatment, rule["n_resamples"],
                                            rule["bootstrap_seed"], rule["interval_level"])
    if not lo < 0 < hi:
        bad.append(f"bootstrap case not resolved: interval [{lo:.4f}, {hi:.4f}] does not hold 0")

    tail = (1 - rule["interval_level"]) / 2
    if TAIL_LOW < tail < TAIL_HIGH and rule["n_resamples"] >= MIN_RESAMPLES:
        control = np.array(TEN_SEEDS_C)
        bad += _bootstrap_case("B", control, np.array([110.0] * 5 + [300.0] * 5), 2.5,
                               (10 / 13, 40 / 7), (2.0, 8.0), "improves", crit, rules)
        bad += _bootstrap_case("C", control, np.array([110.0] * 5 + [310.0] * 5), 5.0,
                               (50 / 13, 50 / 7), (10.0, 10.0), "improves", crit, rules)
    else:
        bad.append(f"hand cases B, C not valid for level {rule['interval_level']}, "
                   f"{rule['n_resamples']} resamples (need 11/1024 < tail < 56/1024 and >= {MIN_RESAMPLES})")
    return bad + _stream_cases(crit, rules)


def prereg_selfcheck(crit: dict, rules: Any) -> list[str]:
    """selfcheck plus the control input `identical arms` of rules/research.md 7 item 3 (M4-13).

    Clear gain and clear loss are cases `A improves` and `A worse` of selfcheck. Identical arms had no case.
    Every resample then gives improvement 0 and difference 0, so both intervals are [0, 0] and the word is
    the fallback (not resolved) for any criteria file."""
    base = 100.0 + 5.0 * np.arange(20)
    same = _bootstrap_case("identical arms", base, base.copy(), 0.0, (0.0, 0.0), (0.0, 0.0),
                           "not resolved", crit, rules)
    return selfcheck(crit, rules) + same
