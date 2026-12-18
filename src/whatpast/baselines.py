"""Baselines of the paper, one-sided thresholds on scores. None of them certifies a level for the past in hand."""
from __future__ import annotations

import bisect
import math

import numpy as np
from scipy import stats

from . import core


def split_conformal(periods, alpha: float) -> float:
    """Order statistic ceil((n + 1)(1 - alpha)) of all past scores."""
    return core.order_statistic(np.concatenate(core.as_periods(periods)), 1 - alpha)


def window(periods, alpha: float, K: int) -> float:
    """Split conformal on the last K periods."""
    return core.order_statistic(np.concatenate(core.as_periods(periods)[-K:]), 1 - alpha)


def pac_split(scores, alpha: float, delta: float) -> float:
    """PAC split conformal (valid given the calibration data for i.i.d. scores): the k-th order statistic with k - 1 the
    (1 - delta)-quantile of Bin(n, 1 - alpha)."""
    x = np.asarray(scores, float).ravel()
    n = x.size
    k = int(stats.binom.ppf(1 - delta, n, 1 - alpha)) + 1
    return np.inf if k > n else float(np.partition(x, k - 1)[k - 1])


def nexcp(periods, alpha: float, rho: float = 0.9) -> float:
    """NexCP with weights rho^lag per period and a unit point mass at +inf."""
    P = core.as_periods(periods)
    J = len(P)
    x = np.concatenate(P)
    w = np.concatenate([np.full(len(p), rho ** (J - j)) for j, p in enumerate(P)])
    return core.weighted_quantile(np.append(x, np.inf), np.append(w, 1.0), 1 - alpha)


def nexcp_scores(periods, alpha: float, rho: float = 0.99, keep: int = 20) -> float:
    """NexCP as in the paper's real-data runs: weights rho^age per score over the last `keep` periods, point mass at +inf."""
    x = np.concatenate(core.as_periods(periods)[-keep:])
    w = rho ** np.arange(x.size, 0, -1, dtype=float)
    return core.weighted_quantile(np.append(x, np.inf), np.append(w, 1.0), 1 - alpha)


def lepski_window(periods, alpha: float, delta: float) -> tuple[float, int]:
    """A Lepski-type window (after Han et al., 2024): windows of 1, 2, 4, ... periods and the whole past, chosen by a
    Goldenshluger-Lepski comparison of KS distances; split conformal on the chosen window. Returns (threshold, window)."""
    P = core.as_periods(periods)
    J = len(P)
    ks = sorted(set([2 ** i for i in range(int(math.log2(J)) + 1)] + [J]))
    F = {k: np.sort(np.concatenate(P[J - k:])) for k in ks}
    psi = {k: math.sqrt(math.log(2 * len(ks) / delta) / (2 * F[k].size)) for k in ks}
    best, kbest = np.inf, ks[0]
    for k in ks:
        phi = max([max(0.0, core.ks_distance(F[i], F[k]) - psi[i] - psi[k]) for i in ks if i <= k])
        if phi + psi[k] < best:
            best, kbest = phi + psi[k], k
    return core.order_statistic(F[kbest], 1 - alpha), kbest


def aci_periods(periods, alpha: float, gamma: float = 0.005, K: int = 28, target=None, update: str = "sum",
                quantile_method: str = "linear", low: float = 0.0) -> tuple[np.ndarray, np.ndarray]:
    """ACI with one threshold per period ("day ahead"): the quantile of the last K periods' scores at the working level.

    update="sum": the period's per-score updates applied together at its end (the paper's real-data runs, step per score);
    update="mean": one update per period by the period's miss share (the synthetic study, gamma per period).
    low: the threshold when the working level reaches 1 (0 for absolute residuals; -inf for scores of any sign).
    target: miss level aimed at per period (default alpha).
    Returns (thresholds, coverage) of length n + 1: entry t is the threshold for period t (entry n for the next, unseen,
    period, whose coverage is nan); nan for the first K."""
    P = core.as_periods(periods)
    n = len(P)
    tg = np.full(n + 1, alpha) if target is None else np.append(np.asarray(target, float), alpha)
    thr, cov = np.full(n + 1, np.nan), np.full(n + 1, np.nan)
    lev = float(tg[K]) if update == "sum" else alpha
    for i in range(K, n + 1):
        w = np.concatenate(P[i - K:i])
        if lev <= 0:
            q = np.inf
        elif lev >= 1:
            q = low
        else:
            q = float(np.quantile(w, min(1.0, 1 - lev), method=quantile_method))
        thr[i] = q
        if i == n:
            break
        miss = P[i] > q
        cov[i] = 1.0 - float(miss.mean())
        lev += gamma * (float((tg[i] - miss).sum()) if update == "sum" else (tg[i] - float(miss.mean())))
    return thr, cov


def aci_scores(x, alpha: float, gamma: float = 0.005, window_size: int = 28 * 24, warmup: int = 24, target=None) -> np.ndarray:
    """ACI updated after every score, on the quantile of the last `window_size` scores. Returns 1 where covered."""
    x = np.asarray(x, float)
    n = len(x)
    tg = np.full(n, alpha) if target is None else np.asarray(target, float)
    cov = np.full(n, np.nan)
    lev = float(tg[warmup])
    win = sorted(x[:warmup].tolist())
    for t in range(warmup, n):
        if t > window_size:
            del win[bisect.bisect_left(win, x[t - window_size - 1])]
        if lev <= 0:
            q = np.inf
        elif lev >= 1:
            q = 0.0
        else:
            pos = (len(win) - 1) * (1 - lev)
            lo = int(pos)
            hi = min(lo + 1, len(win) - 1)
            q = win[lo] + (pos - lo) * (win[hi] - win[lo])
        err = float(x[t] > q)
        cov[t] = 1.0 - err
        lev += gamma * (tg[t] - err)
        bisect.insort(win, x[t])
    return cov
