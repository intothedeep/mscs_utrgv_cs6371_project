"""Readings of `analyze.py --headroom` (DESIGN 6.2 item 8, Table 8; D-026, D-027).

This module computes the readings of prereg/S1_headroom.json: pooled shares, ratios, bootstrap
intervals, sigma and the report-only diagnostics. It picks no Table 8 row: the actions are decided in
analyze.py, so the recorded analyze.py sha holds the rule. Numpy only (D-011).
"""
from __future__ import annotations

import re
from typing import Any

import numpy as np

import schema as S

__all__ = ["distribution_readings", "late_phase_contrasts"]

TURNOVER_DENOMINATOR = re.compile(r"collected / (\d+)")   # the criteria file writes it in a sentence


def _column(runs: list[dict[str, str]], name: str) -> np.ndarray:
    """One column of the runs as floats. An empty cell raises: S1 fills every column used here."""
    return np.array([float(r[name]) for r in runs])


def _interval(values: np.ndarray, settings: dict) -> tuple[float, float]:
    pct = [100 * (1 - settings["interval_level"]) / 2, 100 * (1 - (1 - settings["interval_level"]) / 2)]
    lo, hi = np.percentile(values, pct)
    return float(lo), float(hi)


def _indices(n: int, settings: dict, rng: np.random.Generator) -> np.ndarray:
    return rng.integers(0, n, size=(settings["n_resamples"], n))


def ratio_of_sums(num: np.ndarray, den: np.ndarray, settings: dict) -> dict[str, float]:
    """sum(num) / sum(den) with a percentile bootstrap over the seed index (a fresh generator)."""
    idx = _indices(len(num), settings, np.random.default_rng(settings["bootstrap_seed"]))
    lo, hi = _interval(num[idx].sum(axis=1) / den[idx].sum(axis=1), settings)
    return {"value": float(num.sum() / den.sum()), "ci_low": lo, "ci_high": hi}


def _crossed(reading: dict[str, float], lines: list[float]) -> list[float]:
    return [x for x in lines if reading["ci_low"] <= x <= reading["ci_high"]]


def _late_drop(runs: list[dict[str, str]]) -> np.ndarray:
    """Per seed: (collected_8min - collected_4min) - (collected - collected_8min). D-027."""
    c4, c8, c = (_column(runs, n) for n in (S.C.collected_4min, S.C.collected_8min, S.C.collected))
    return (c8 - c4) - (c - c8)


def _spread(values: np.ndarray) -> dict[str, float]:
    return {"mean": float(values.mean()), "min": float(values.min()), "max": float(values.max())}


def _pickup_shares(runs: list[dict[str, str]]) -> dict[str, Any]:
    names = (S.C.pickup_near_share_1m, S.C.pickup_near_prev_same_robot_share_1m)
    if any(r.get(n, "") == "" for r in runs for n in names):
        return {"available": False, "why": "pickup share columns are empty in these runs"}
    return {"available": True, **{n: _spread(_column(runs, n)) for n in names}}


def distribution_readings(runs: list[dict[str, str]], crit: dict) -> dict[str, Any]:
    """All readings of one distribution from its complete S1 runs (seed order)."""
    st, th = crit["interval_settings"], crit["thresholds"]
    n_dep = _column(runs, S.C.n_departures)
    share = ratio_of_sums(_column(runs, S.C.share_random) * n_dep, n_dep, st)
    ratio = ratio_of_sums(_column(runs, S.C.search_s), _column(runs, S.C.travel_s), st)
    collected = _column(runs, S.C.collected)
    sigma = float(np.std(collected, ddof=1))
    denom = float(TURNOVER_DENOMINATOR.search(
        crit["reported_diagnostics"]["late_phase_reading"]["turnover"]["definition"])[1])
    drop = _late_drop(runs)
    return {
        "n_runs": len(runs),
        "share_random_pooled": {**share, "line": th[S.C.share_random],
                                "crossed_lines": _crossed(share, [th[S.C.share_random]])},
        "search_travel_ratio": {**ratio, "lines": [th["search_travel_low"], th["search_travel_high"]],
                                "crossed_lines": _crossed(ratio, [th["search_travel_low"],
                                                                  th["search_travel_high"]])},
        "sigma_collected": sigma, "is_zero_spread": sigma == 0.0,
        "late_phase": {"mean_mid_minus_late": float(drop.mean())},
        "turnover": {**_spread(collected / denom), "denominator": denom,
                     "reference_marks": crit["reported_diagnostics"]["late_phase_reading"]
                     ["turnover"]["reference_marks"]},
        "pickup_clustering": _pickup_shares(runs),
    }


def late_phase_contrasts(runs_by_dist: dict[str, list[dict[str, str]]], crit: dict) -> list[dict]:
    """drop(d) - drop(first distribution) for every other d, each seed index resampled independently."""
    st = crit["interval_settings"]
    base, *others = [d for d in crit["distributions"] if d in runs_by_dist]
    out = []
    for d in others:
        rng = np.random.default_rng(st["bootstrap_seed"])
        a, b = _late_drop(runs_by_dist[d]), _late_drop(runs_by_dist[base])
        ia, ib = _indices(len(a), st, rng), _indices(len(b), st, rng)
        lo, hi = _interval(a[ia].mean(axis=1) - b[ib].mean(axis=1), st)
        word = ("late slowdown specific to this layout" if lo > 0 else
                "no late slowdown specific to this layout" if hi >= 0 else
                "interval below 0 (opposite sign, no word in the criteria file)")
        out.append({"contrast": f"drop({d}) - drop({base})", "value": float(a.mean() - b.mean()),
                    "ci_low": lo, "ci_high": hi, "reading": word})
    return out
