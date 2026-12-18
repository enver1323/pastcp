"""Plug-in estimates for stating the inputs from a burn-in, and the states the paper uses.

A stated bound is an assumption: the plug-ins below estimate it on data that then carries no weight (or is read before the
run), and audits after the fact can only refute it. The rounding rules are those of the paper's runs.
"""
from __future__ import annotations

import math
from typing import Sequence

import numpy as np

from . import core

PLUGIN_LEVELS = (0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95)


def previous_level_labels(periods) -> np.ndarray:
    """The label known when period d starts: was period d - 1's mean score above the median of the (up to) 28 periods before
    it? 0 on the first two periods."""
    P = core.as_periods(periods)
    means = np.array([p.mean() for p in P])
    return np.array([int(d >= 2 and means[d - 1] > np.median(means[max(0, d - 29):d - 1])) for d in range(len(P))])


def bad_day_states(periods, q: float = 0.88, share: float = 0.2, lookback: int = 28) -> np.ndarray:
    """The state of the paper's account: a period is bad if more than `share` of the previous period's scores exceeded the
    q-quantile of the `lookback` periods before that one (False for the first lookback + 1 periods)."""
    P = core.as_periods(periods)
    bad = np.zeros(len(P), bool)
    for i in range(lookback + 1, len(P)):
        u = np.quantile(np.concatenate(P[i - lookback - 1:i - 1]), q)
        bad[i] = np.mean(P[i - 1] > u) > share
    return bad


def _dispersion_of(P, levels) -> float:
    b = len(P[0])
    x = np.concatenate(P)
    out = 1.0
    for a in levels:
        u = np.quantile(x, 1 - a)
        z = np.array([float(np.mean(p > u)) for p in P])
        qq = z.mean()
        if 0 < qq < 1 and len(z) > 2:
            out = max(out, float(b * np.mean(np.diff(z) ** 2) / 2 / (qq * (1 - qq))))
    return out


def dispersion(periods, levels: Sequence[float] = PLUGIN_LEVELS, recent: int | None = 112) -> float:
    """Plug-in for the dispersion phi of periods' miss counts: at pooled thresholds with the given tail levels, b times half
    the mean squared difference of successive periods' miss shares over q(1 - q); the largest over levels and over the whole
    past and its last `recent` periods; at least 1. Successive differences remove slow drift."""
    P = core.as_periods(periods)
    out = _dispersion_of(P, levels)
    if recent and len(P) > recent:
        out = max(out, _dispersion_of(P[-recent:], levels))
    return out


def label_gap(periods, labels, alpha: float, levels: Sequence[float] = (1.0, 0.5)) -> float:
    """Plug-in for the tail gap d between two labels' laws: at pooled thresholds with tail levels alpha x `levels`, the
    absolute difference between the labels' mean miss shares; the largest. +inf if a label has fewer than five periods."""
    P = core.as_periods(periods)
    lab = np.asarray(labels).astype(int)
    if min(int((lab == v).sum()) for v in (0, 1)) < 5:
        return np.inf
    x = np.concatenate(P)
    out = 0.0
    for lev in (alpha * f for f in levels):
        u = np.quantile(x, 1 - lev)
        z = np.array([float(np.mean(p > u)) for p in P])
        out = max(out, abs(float(z[lab == 1].mean() - z[lab == 0].mean())))
    return out


def stated_from_burn_in(burn_in, labels, alpha: float, factor: float = 1.25) -> tuple[float, float]:
    """(phi, d) stated from a burn-in as in the paper's fourth run: factor times the plug-ins, rounded up (phi to 0.1,
    d to 0.01)."""
    phi = math.ceil(10 * factor * dispersion(burn_in) - 1e-9) / 10
    gap = label_gap(burn_in, labels, alpha)
    return phi, (math.ceil(100 * factor * gap - 1e-9) / 100 if np.isfinite(gap) else np.inf)


def cycle_amplitude(periods, cycle_length: int = 7, q: float = 0.88, factor: float = 1.25, step: float = 0.005) -> float:
    """g: half the range of the coverage by place in the cycle at the pooled q-quantile, times factor, rounded up to step.
    Periods are taken to start at place 0."""
    P = core.as_periods(periods)
    n = len(P)
    u = np.quantile(np.concatenate(P), q)
    cov = np.array([np.mean(p <= u) for p in P])
    places = np.arange(n) % cycle_length
    psi = np.array([cov[places == j].mean() for j in range(cycle_length)]) - cov.mean()
    return math.ceil(factor * (psi.max() - psi.min()) / 2 / step - 1e-9) * step


def state_dispersion(periods, states, state, floor: float, factor: float = 1.25, first: int = 0, min_periods: int = 10) -> float:
    """phi_s: the dispersion plug-in on the periods in `state`, times factor, rounded up to 0.1, and at least `floor`
    (the pooled phi); nan with fewer than min_periods such periods."""
    P = core.as_periods(periods)
    st = np.asarray(states)
    days = [P[i] for i in range(first, len(P)) if st[i] == state]
    if len(days) < min_periods:
        return np.nan
    return max(floor, math.ceil(10 * factor * dispersion(days, recent=None) - 1e-9) / 10)


def stated_offsets(periods, states, level: float, first: int = 57, window: int = 28, factor: float = 1.25,
                   min_periods: int = 5, state_values: Sequence | None = None) -> dict:
    """c0(s): how much lower a window of `window` periods at `level` covered on the periods in state s than on all periods,
    times factor, rounded up to 0.01 (zero if not lower); evaluated on periods first..len-1. nan for a state with fewer than
    min_periods periods. state_values: the states to report (default: those that occur)."""
    P = core.as_periods(periods)
    n = len(P)
    cov = np.array([np.mean(P[i] <= np.quantile(np.concatenate(P[i - window:i]), level)) for i in range(first, n)])
    st = np.asarray(states)[first:n]
    out = {}
    for s in (np.unique(np.asarray(states)) if state_values is None else state_values):
        s = s.item() if hasattr(s, "item") else s
        if (st == s).sum() < min_periods:
            out[s] = np.nan
            continue
        d = cov.mean() - cov[st == s].mean()
        out[s] = 0.0 if d <= 0 else math.ceil(100 * factor * d - 1e-9) / 100
    return out
