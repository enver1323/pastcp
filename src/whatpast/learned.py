"""Costs learned under steady drift (Theorem 5, Corollary "SD-WF+", Proposition "reversal guard").

Data alone never certifies pooling (Theorem 4); a rule may learn the drift rate only under an axiom that ties the step into
the unseen period to drift that can be seen. Steady drift SD(M, ell): the largest step is at most M times the average rate
seen over the last 2 ell periods. Both M and ell are stated.
"""
from __future__ import annotations

import math

import numpy as np

from . import core
from .certificates import Certificate, _abstain

GRID_SDWF = 1e-6 * (2 ** 0.5) ** np.arange(0, 41)      # rate grid of SD-WF, ratio sqrt(2)


def floor_grid(floor: float, K: int = 40, first: float = 1.5, ratio: float = 2 ** 0.5, pi0: float = 0.5):
    """Rate grid of SD-WF+: first * floor * ratio^k, anchored at the deterministic floor of the rate bound, with confidence
    shares pi_0 and pi_k = (1 - pi_0) 6 / (pi^2 k^2) (a data-independent weighted union bound)."""
    k = np.arange(K)
    grid = first * floor * ratio ** k
    share = np.where(k == 0, pi0, (1 - pi0) * 6 / (math.pi ** 2 * np.maximum(k, 1) ** 2))
    return grid, share


class SDWF:
    """SD-WF (Theorem 5): the drift between the last two blocks of ell periods, a sampling radius, rounded up on a fixed
    grid, prices period j at (J + 1 - j) times that rate; water-filling at confidence delta / (2 |grid|)."""

    def __init__(self, alpha: float, delta: float, M: float = 2.0, ell: int | None = None, hoeffding: bool = False):
        self.alpha, self.delta, self.M, self.ell, self.hoeffding = alpha, delta, M, ell, hoeffding

    def certify(self, periods, **_) -> Certificate:
        P = core.as_periods(periods)
        J = len(P)
        a, delta = self.alpha, self.delta
        ell = self.ell or J // 2
        B1 = np.sort(np.concatenate(P[J - 2 * ell:J - ell]))
        B2 = np.sort(np.concatenate(P[J - ell:]))
        m = min(B1.size, B2.size)
        G = math.ceil(math.sqrt(m))
        e = math.sqrt(math.log(4 * G / (delta / 2)) / (2 * m)) + 1 / G
        Dhat = core.ks_distance(B1, B2)
        details = dict(Dhat=Dhat, radius=e, rate_hat=Dhat / ell)
        b0 = len(P[0])
        k = int(np.searchsorted(GRID_SDWF, self.M * (Dhat + 2 * e) / ell))
        if k >= GRID_SDWF.size:
            return _abstain(1 - a, J, b0, **details)
        Dbar = GRID_SDWF[k]
        lags = np.arange(J, 0, -1)
        bb = core.period_sizes(P)
        L = math.log(2 * GRID_SDWF.size / delta)
        if self.hoeffding:
            mu = core.water_level_hoeffding(lags * Dbar, bb, L)
        else:
            mu = core.solve_water_level(lags * Dbar, bb, lambda x: core.kappa2_two_sided(x, a, L))
        details.update(rate=Dbar)
        if not np.isfinite(mu) or 2 * mu >= a:
            return _abstain(1 - a, J, b0, water_level=mu, **details)
        w = np.clip(mu - lags * Dbar, 0, None)
        keep = np.where(w > 0)[0]
        x = np.concatenate([P[j] for j in keep])
        ww = np.concatenate([np.full(len(P[j]), w[j]) for j in keep])
        return Certificate(True, core.weighted_quantile(x, ww, 1 - a + mu), 1 - a, 1 - a + mu, mu, w, b0, details)


class SDWFPlus:
    """SD-WF+ (Corollary "SD-WF+"): SD-WF with the one-sided constant, a rate grid anchored at the deterministic floor of the
    rate bound with weighted confidence shares, and the two-sample radius.

    dispersion  periods (equal sizes) are the observations, their counts within this times the binomial variance
                (Proposition "bounded dispersion"); None: each score is an observation.
    label_gap   with labels: the periods' laws depend on the past through a label known when the period starts, at most
                this far apart in the tail (Proposition "pooling across a label"); level + tau.
    eta         sufficiency gap (Corollary "dependent scores"): drift bound + 2 eta, level + 2 eta.
    unit_period each period counts as one observation (no dispersion bound).
    guard       abstain when the reversal guard fires (Proposition "reversal guard"): some pair of adjacent blocks inside
                the last guard_horizon x (periods with weight) differs by more than the rule's own rate bound allows.
    """

    def __init__(self, alpha: float, delta: float, M: float = 2.0, ell: int | None = None, eta: float = 0.0,
                 unit_period: bool = False, dispersion: float | None = None, label_gap: float = 0.0, n_labels: int = 2,
                 guard: bool = False, guard_horizon: float = 4.0, delta_g: float = 0.05):
        self.alpha, self.delta, self.M, self.ell, self.eta = alpha, delta, M, ell, eta
        self.unit_period, self.dispersion, self.label_gap, self.n_labels = unit_period, dispersion, label_gap, n_labels
        self.guard, self.guard_horizon, self.delta_g = guard, guard_horizon, delta_g

    def certify(self, periods, labels=None, Dhat: float | None = None, **_) -> Certificate:
        P = core.as_periods(periods)
        J = len(P)
        a, delta, M, eta = self.alpha, self.delta, self.M, self.eta
        ell = self.ell or J // 2
        phi = self.dispersion
        if self.label_gap > 0 and labels is None:
            raise ValueError("label_gap > 0 needs the past periods' labels")
        use_labels = labels if self.label_gap > 0 else None
        if Dhat is None and not self.unit_period:
            Dhat = core.ks_distance(np.sort(np.concatenate(P[J - 2 * ell:J - ell])), np.sort(np.concatenate(P[J - ell:])))
        if phi is not None:
            cells = 1 if use_labels is None else self.n_labels ** 2
            b = core.equal_size(P)
            r2 = core.ks2_radius_phi(ell, b, phi, delta / 2, cells) + 2 * eta
            floor = 2 * M * core.ks_radius_phi(ell, b, 1.0, delta) / ell
        else:
            m = ell if self.unit_period else min(sum(len(p) for p in P[J - 2 * ell:J - ell]), sum(len(p) for p in P[J - ell:]))
            r2 = core.ks2_radius(m, delta) + 2 * eta
            floor = 2 * M * core.ks_radius(m, delta) / ell
            if self.unit_period:
                Dhat = core.ks_period_average(P[J - 2 * ell:J - ell], P[J - ell:])
        rate = M * (Dhat + r2) / ell
        cert = self._at_rate(P, rate, floor, use_labels)
        cert.details.update(rate_bound=rate, ell=ell, Dhat=Dhat)
        if cert.certified and self.guard:
            fires, info = local_guard(P, rate, self.guard_horizon * cert.window, cert.details["share"], self.delta_g, phi=phi, return_info=True)
            cert.details.update(guard=info)
            if fires:
                return _abstain(1 - a, J, cert.period_length, water_level=cert.water_level, guard_fired=True, **cert.details)
        return cert

    def _at_rate(self, P, rate_upper, floor, labels) -> Certificate:
        J = len(P)
        a, delta, eta, phi = self.alpha, self.delta, self.eta, self.dispersion
        grid, share = floor_grid(floor)
        b0 = len(P[0])
        k = int(np.searchsorted(grid, rate_upper))
        if k >= grid.size:
            return _abstain(1 - a, J, b0, k=k)
        Dbar = grid[k]
        L = math.log(2 / (delta * share[k]))
        lags = np.arange(J, 0, -1)
        bb = np.ones(J) if self.unit_period else core.period_sizes(P)
        if phi is not None:
            kap = lambda m: core.kappa2_dispersion(m, a, L, phi, float(bb[0]))
        else:
            kap = lambda m: core.kappa2_one_sided(m, a, L)
        mu = core.solve_water_level(lags * Dbar, bb, kap)
        tau = 0.0
        if labels is not None and np.isfinite(mu):
            w = np.clip(mu - lags * Dbar, 0, None) * bb
            lab = np.asarray(labels).astype(int)
            tau = self.label_gap * (1.0 - min(float(w[lab == v].sum()) for v in range(self.n_labels)) / float(w.sum()))
        details = dict(k=k, L=L, rate=Dbar, share=float(share[k]), tau=tau)
        if not np.isfinite(mu) or 2 * mu + 4 * eta + 2 * tau >= a:
            return _abstain(1 - a, J, b0, water_level=mu, **details)
        w = np.clip(mu - lags * Dbar, 0, None)
        keep = np.where(w > 0)[0]
        x = np.concatenate([P[j] for j in keep])
        ww = np.concatenate([np.full(len(P[j]), w[j] / (len(P[j]) if self.unit_period else 1.0)) for j in keep])
        level = 1 - a + mu + 2 * eta + tau
        return Certificate(True, core.weighted_quantile(x, ww, level), 1 - a, level, mu, w, b0, details)


# --------------------------------------------------------------------------------------------------------------- guard
def local_pairs(J: int, active: int):
    """Pairs of adjacent blocks inside the last `active` periods: for h = 1, 2, 4, ... <= active / 2, blocks of h periods
    tiled backward from the present; each pair is (h, index of the first period of the earlier block)."""
    out, h = [], 1
    while 2 * h <= active:
        out += [(h, J - (i + 2) * h) for i in range(active // h - 1)]
        h *= 2
    return out


_RADIUS: dict = {}


def _pair_radius(h, b, phi, conf, tail="variance"):
    key = (h, b, phi, round(conf, 12), tail)
    if key not in _RADIUS:
        if phi is None:
            _RADIUS[key] = core.ks2_radius_at(h * b, conf)
        elif tail == "variance":
            _RADIUS[key] = core.ks2_radius_phi(h, b, phi, conf)
        else:
            _RADIUS[key] = core.ks2_radius_subgaussian(h, b, phi, conf)
    return _RADIUS[key]


def local_guard(periods, rate: float, horizon: float, share: float = 1.0, delta_g: float = 0.05, phi: float | None = None,
                return_info: bool = False, tail: str = "variance"):
    """Reversal guard with a horizon (Proposition "reversal guard"): fires when, for some pair of adjacent blocks of h periods
    inside the last `horizon` periods, the KS distance exceeds h * rate + radius (radius at confidence
    delta_g * share / pairs). tail="subgaussian" (with phi) gives the alarm, which no certificate relies on."""
    P = core.as_periods(periods)
    J = len(P)
    b = len(P[0])
    pairs = local_pairs(J, min(int(horizon), J))
    worst = (-np.inf, None)
    for h, s0 in pairs:
        d = core.ks_distance(np.sort(np.concatenate(P[s0:s0 + h])), np.sort(np.concatenate(P[s0 + h:s0 + 2 * h])))
        exc = d - _pair_radius(h, b, phi, delta_g * share / len(pairs), tail) - h * rate
        if exc > worst[0]:
            worst = (exc, h)
    fires = worst[0] > 0
    return (fires, dict(excess=worst[0], h=worst[1], pairs=len(pairs))) if return_info else fires
