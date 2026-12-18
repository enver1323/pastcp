"""The calculus of the paper: noise constants, the water level, and the margin of Theorem 1 for any weights.

Units. A *period* is a block of b scores (b = 1 for single scores). Weights are per period, oldest first. The "count" that
the noise constants are compared with is V = sum_j b_j v_j^2 (score units), so that a period of b scores that are
conditionally independent counts as b observations. With periods as the observations (shared shocks), the dispersion phi of
Proposition "bounded dispersion" enters the constant instead.
"""
from __future__ import annotations

import math
from typing import Callable, Sequence

import numpy as np

E2 = math.e - 2.0


# --------------------------------------------------------------------------------------------------------------- inputs
def as_periods(periods) -> list[np.ndarray]:
    """A list of 1-D float arrays, oldest period first, from a list of arrays or a 2-D array (periods x scores)."""
    if isinstance(periods, np.ndarray) and periods.ndim == 2:
        return [np.asarray(p, float) for p in periods]
    out = [np.asarray(p, float).ravel() for p in periods]
    if not out:
        raise ValueError("no past periods")
    return out


def period_sizes(periods: Sequence[np.ndarray]) -> np.ndarray:
    return np.array([len(p) for p in periods], float)


def equal_size(periods: Sequence[np.ndarray]) -> int:
    b = len(periods[0])
    if any(len(p) != b for p in periods):
        raise ValueError("this rule needs periods of equal size")
    return b


# --------------------------------------------------------------------------------------------------------------- quantiles
def weighted_quantile(x: np.ndarray, w: np.ndarray, level: float) -> float:
    """The smallest x at which the weighted empirical CDF reaches `level` (+inf for a level at or above 1)."""
    if level >= 1:
        return np.inf
    x = np.asarray(x, float)
    w = np.asarray(w, float)
    o = np.argsort(x)
    xs = x[o]
    cw = np.cumsum(w[o])
    cw /= cw[-1]
    k = np.searchsorted(cw, level - 1e-12)
    return float(xs[min(k, len(xs) - 1)])


def order_statistic(x: np.ndarray, level: float) -> float:
    """Order statistic ceil((n + 1) level) of x, the split-conformal threshold (+inf when it does not exist)."""
    x = np.asarray(x, float)
    n = x.size
    k = math.ceil((n + 1) * level)
    return np.inf if k > n else float(np.partition(x, k - 1)[k - 1])


def ks_distance(xs: np.ndarray, ys: np.ndarray) -> float:
    """Kolmogorov distance between the empirical CDFs of two sorted samples."""
    allv = np.concatenate([xs, ys])
    return float(np.abs(np.searchsorted(xs, allv, side="right") / xs.size - np.searchsorted(ys, allv, side="right") / ys.size).max())


def ks_period_average(P1: Sequence[np.ndarray], P2: Sequence[np.ndarray]) -> float:
    """Sup distance between the averages of the periods' empirical CDFs in two blocks (each period weighted equally)."""
    x1 = np.concatenate(P1)
    w1 = np.concatenate([np.full(len(p), 1.0 / (len(P1) * len(p))) for p in P1])
    x2 = np.concatenate(P2)
    w2 = np.concatenate([np.full(len(p), 1.0 / (len(P2) * len(p))) for p in P2])
    o1, o2 = np.argsort(x1), np.argsort(x2)
    x1, c1 = x1[o1], np.cumsum(w1[o1])
    x2, c2 = x2[o2], np.cumsum(w2[o2])
    allv = np.concatenate([x1, x2])
    F1 = np.concatenate([[0.0], c1])[np.searchsorted(x1, allv, side="right")]
    F2 = np.concatenate([[0.0], c2])[np.searchsorted(x2, allv, side="right")]
    return float(np.abs(F1 - F2).max())


# --------------------------------------------------------------------------------------------------------------- constants
def kappa2_two_sided(mu: float, alpha: float, L: float) -> float:
    """Theorem 7 (two-sided Bernstein form): min{1/2, 4(e-2)(alpha + mu)} L."""
    return min(0.5, 4 * E2 * (alpha + mu)) * L


def kappa2_one_sided(mu: float, alpha: float, L: float) -> float:
    """Theorem 1 / Corollary 1(b) with scores as observations: 2 L min{1/4, alpha + mu} (one-sided Freedman)."""
    return min(0.5, 2.0 * (alpha + mu)) * L


def kappa2_dispersion(mu: float, alpha: float, L: float, phi: float, b: float) -> float:
    """Proposition "bounded dispersion" (i), score units: min{b kappa_-^2, 2 (alpha + mu)(phi + mu b / 3) L}. Periods of b
    scores are the observations and a period's miss count has at most phi times the binomial variance."""
    return min(b * kappa2_one_sided(mu, alpha, L), 2.0 * (alpha + mu) * (phi + mu * b / 3.0) * L)


def kappa2_allowance(mu: float, alpha: float, L: float, phi: float, b: float, e_var: float, qbar: float = 1.0) -> float:
    """Proposition "dependence paid on average" (i), score units: 2 (phi (alpha + mu + e') + mu b qbar / 3) L, where e' is
    the allowance in the variance term."""
    return 2.0 * (phi * (alpha + mu + e_var) + mu * b * qbar / 3.0) * L


def kappa2_allowance_bound(mu: float, alpha: float, L: float, phi: float, b: float, allowance: float, qbar: float = 1.0) -> float:
    """The same constant with the variance allowance bounded before the weights are known: e' <= sigma mu sqrt(b / kappa^2)
    whenever V >= kappa^2, solved as a fixed point. Used by rules whose water level is fixed in advance."""
    k2 = 2.0 * (phi * (alpha + mu) + mu * b * qbar / 3.0) * L
    for _ in range(50):
        k2 = 2.0 * (phi * (alpha + mu + allowance * mu * math.sqrt(b / k2)) + mu * b * qbar / 3.0) * L
    return k2


# --------------------------------------------------------------------------------------------------------------- radii
def _grid_sizes(n: int) -> np.ndarray:
    return np.unique(np.round(np.logspace(0.3, math.log10(max(n, 3)), 200)).astype(int))


def ks_radius(m: int, delta: float) -> float:
    """One-block uniform deviation for two blocks of m scores at confidence delta/2 (grid size chosen to minimise it)."""
    G = _grid_sizes(m)
    return float((np.sqrt(np.log(8 * G / delta) / (2 * m)) + 1 / G).min())


def ks2_radius(m: int, delta: float) -> float:
    """Two-sample deviation of two blocks of m scores at confidence delta/2."""
    G = _grid_sizes(m)
    return float((np.sqrt(np.log(8 * G / delta) / m) + 2 / G).min())


def ks2_radius_at(m: int, conf: float) -> float:
    """Two-sample radius that holds with probability 1 - conf: sqrt(log(4G/conf)/m) + 2/G."""
    G = _grid_sizes(m)
    return float((np.sqrt(np.log(4 * G / conf) / m) + 2 / G).min())


def ks2_radius_phi(m: int, b: int, phi: float, conf: float, cells: int = 1) -> float:
    """Two-sample radius for blocks of m periods of b scores whose counts have at most phi times the binomial variance."""
    G = _grid_sizes(m * b)
    Lg = np.log(4 * G / conf)
    if cells == 1:
        return float(min((np.sqrt(phi * Lg / (m * b)) + 2 * Lg / (3 * m) + 2 / G).min(), ks2_radius_at(m, conf)))
    return float((np.sqrt(phi * Lg / (m * b)) + 2 * Lg / (3 * m) + 2 * cells / G).min())


def ks2_radius_subgaussian(m: int, b: int, phi: float, conf: float) -> float:
    """The two-sample radius if period counts were sub-Gaussian (used only by the alarm, which no certificate relies on)."""
    G = _grid_sizes(m * b)
    Lg = np.log(4 * G / conf)
    return float(min((np.sqrt(phi * Lg / (m * b)) + 2 / G).min(), ks2_radius_at(m, conf)))


def ks_radius_phi(m: int, b: int, phi: float, delta: float) -> float:
    """One-block radius under dispersion phi (confidence delta/2 for both blocks)."""
    G = _grid_sizes(m * b)
    Lg = np.log(8 * G / delta)
    return float(min((np.sqrt(phi * Lg / (2 * m * b)) + 2 * Lg / (3 * m) + 1 / G).min(), ks_radius(m, delta)))


# --------------------------------------------------------------------------------------------------------------- water level
def solve_water_level(costs, mult, kappa2: Callable[[float], float], mu_max: float = 0.5) -> float:
    """Smallest water level mu with sum_j mult_j (mu - c_j)_+^2 >= kappa2(mu), for a nondecreasing kappa2 (bracketing and
    bisection). +inf when no level up to mu_max above the smallest cost meets it."""
    c = np.asarray(costs, float)
    m = np.asarray(mult, float)
    c0 = float(c.min())

    def V(mu):
        return float(np.sum(m * np.clip(mu - c, 0, None) ** 2))
    lo, hi = c0, c0 + 1e-9
    while V(hi) < kappa2(hi):
        lo, hi = hi, (hi - c0) * 2 + c0 + 1e-6
        if hi > mu_max + c0 + 1:
            return np.inf
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if V(mid) >= kappa2(mid):
            hi = mid
        else:
            lo = mid
    return hi


def water_level_hoeffding(costs, mult, L: float) -> float:
    """Hoeffding branch only, in closed form: smallest mu with sum mult (mu - c)_+^2 >= L / 2."""
    c = np.asarray(costs, float)
    o = np.argsort(c)
    cs, ms = c[o], np.asarray(mult, float)[o]
    k2 = 0.5 * L
    S0, S1, S2 = np.cumsum(ms), np.cumsum(ms * cs), np.cumsum(ms * cs * cs)
    disc = S1 ** 2 - S0 * (S2 - k2)
    mu_k = (S1 + np.sqrt(np.clip(disc, 0, None))) / S0
    nxt = np.append(cs[1:], np.inf)
    ok = (disc >= 0) & (mu_k >= cs) & (mu_k <= nxt)
    return float(mu_k[np.argmax(ok)]) if ok.any() else np.inf


def water_weights(mu: float, costs) -> np.ndarray:
    """The weights of water-filling: (mu - c_j)_+ (Corollary 1(b))."""
    return np.clip(mu - np.asarray(costs, float), 0, None)


# --------------------------------------------------------------------------------------------------------------- Theorem 1
def theorem1_margin(weights, costs, alpha: float, delta: float, dispersion: float = 1.0, period_length: int = 1,
                    qbar: float | None = None) -> dict:
    """The margin of Theorem 1 for any weights fixed in advance (depending on age alone): mean cost plus noise r_w / W.

    weights, costs: per period (any order, matched). period_length b and dispersion phi as in Assumption 2.
    qbar: bound on the miss probability on weighted periods; alpha + max cost by default (Theorem 1), 1 if only the
    averaged budget (eq. 2) is assumed.
    Returns dict(margin, mean_cost, noise, radius, branch).
    """
    w = np.asarray(weights, float)
    c = np.asarray(costs, float)
    if w.shape != c.shape:
        raise ValueError("weights and costs must have the same shape")
    keep = w > 0
    w, c = w[keep], c[keep]
    if w.size == 0:
        raise ValueError("all weights are zero")
    L = math.log(1.0 / delta)
    W = float(w.sum())
    if qbar is None:
        qbar = alpha + float(c.max())
    S = min(float(np.sum(w ** 2 * (alpha + c))), 0.25 * float(np.sum(w ** 2)))
    r1 = math.sqrt(2 * L * S)
    varpi = L * qbar * float(w.max()) / 3.0
    r2 = varpi + math.sqrt(varpi ** 2 + 2 * L * dispersion * S / period_length)
    r = min(r1, r2)
    mean_cost = float(np.sum(w * c)) / W
    return dict(margin=mean_cost + r / W, mean_cost=mean_cost, noise=r / W, radius=r, branch="sub-Gaussian" if r1 <= r2 else "Bernstein")


# --------------------------------------------------------------------------------------------------------------- Corollary 1
def kappa(alpha: float, delta: float, dispersion: float = 1.0, period_length: int = 1, max_cost: float = 0.0) -> float:
    """kappa of Corollary 1(a): sqrt(2 L phi min{alpha + max cost, 1/4} / b)."""
    return math.sqrt(2 * math.log(1 / delta) * dispersion * min(alpha + max_cost, 0.25) / period_length)


def uniform_window_for_drift(drift: float, kap: float) -> dict:
    """Corollary 1(c): for costs k * drift and kappa held fixed, the best uniform window and its margin, and water-filling's
    margin (3 kappa^2 drift)^(1/3) for comparison."""
    K = (kap / drift) ** (2.0 / 3.0)
    return dict(window=K, margin=1.5 * (kap ** 2 * drift) ** (1.0 / 3.0), water_filling_margin=(3 * kap ** 2 * drift) ** (1.0 / 3.0))


def drift_tolerance(margin: float, kap: float) -> dict:
    """Corollary 1(d): at a margin m, the window (3 kappa / 2m)^2 tolerates the most drift, 8 m^3 / (27 kappa^2) per period."""
    return dict(window=(1.5 * kap / margin) ** 2, drift=8 * margin ** 3 / (27 * kap ** 2))
