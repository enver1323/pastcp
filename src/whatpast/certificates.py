"""Certificates with costs that are known or stated (Sections 3.2 and 3.4 of the paper).

Every rule takes the past as a list of periods (oldest first; each an array of scores, larger is worse) and returns a
:class:`Certificate`: a threshold on the next period's scores, the level at which it was read, and the level it promises.
"""
from __future__ import annotations

import functools
import math
from dataclasses import dataclass, field
from typing import Callable, Mapping, Sequence

import numpy as np

from . import core


# --------------------------------------------------------------------------------------------------------------- result
@dataclass
class Certificate:
    """What a rule returns for the next period.

    certified    whether a level is certified (False: the rule abstains and the threshold is +inf)
    threshold    the threshold on the next period's scores
    promise      the coverage promised with probability 1 - delta (1 - alpha, or 1 - alpha_s given a state)
    level        the level at which the weighted quantile was read (promise + margin)
    water_level  mu, the margin bought for drift and noise
    weights      per past period, oldest first (zero for periods that carry no weight)
    details      the terms of the level and the checks (tau, e_w, e_cyc, V, kappa2, ...)
    """
    certified: bool
    threshold: float
    promise: float
    level: float = np.nan
    water_level: float = np.nan
    weights: np.ndarray = field(default_factory=lambda: np.zeros(0))
    period_length: int = 1
    details: dict = field(default_factory=dict)

    @property
    def margin(self) -> float:
        """How far the level is raised above the promise."""
        return self.level - self.promise

    @property
    def window(self) -> int:
        """Number of past periods that carry weight."""
        return int((self.weights > 0).sum())

    @property
    def effective_scores(self) -> float:
        """Effective number of scores, 1 / sum_i p_i^2 over single scores with weight shares p_i."""
        w = self.weights[self.weights > 0]
        if w.size == 0:
            return 0.0
        return float(self.period_length * w.sum() ** 2 / (w ** 2).sum())

    def covers(self, scores) -> float:
        """Share of `scores` at or below the threshold."""
        return float(np.mean(np.asarray(scores, float) <= self.threshold))

    def interval(self, point_forecast):
        """Interval point_forecast -/+ threshold, for scores that are absolute residuals."""
        f = np.asarray(point_forecast, float)
        return f - self.threshold, f + self.threshold


def _abstain(promise: float, n: int, b: int, **details) -> Certificate:
    return Certificate(False, np.inf, promise, np.nan, details.pop("water_level", np.nan), np.zeros(n), b, details)


def _costs_for(costs, J: int) -> np.ndarray:
    """Costs per past period, oldest first, from an array (oldest first) or a function of the age (1 = most recent)."""
    if callable(costs):
        return np.array([float(costs(age)) for age in range(J, 0, -1)])
    c = np.asarray(costs, float)
    if c.shape != (J,):
        raise ValueError(f"costs must have one entry per past period ({J}), oldest first")
    return c


def imbalance(weights, places, cycle_length: int = 7) -> float:
    """sum_p |W_p / W - 1/P|: how unevenly the weights fall on the places of the cycle."""
    places = np.asarray(places).astype(int)
    w = np.bincount(places, weights=np.asarray(weights, float), minlength=cycle_length)
    return float(np.abs(w / w.sum() - 1.0 / cycle_length).sum())


# --------------------------------------------------------------------------------------------------------------- known costs
class WaterFilling:
    """Water-filling with costs that are known (Theorem 1, Corollary 1(b)): weight (mu - c_j)_+ on period j at the smallest
    water level mu whose weights pay for the noise, threshold read at level 1 - alpha + mu (+ 2 eta).

    costs     per past period (array, oldest first) or a function of the age (1 = the most recent period): an upper
              bound on how far that period's law at the threshold lies from the target's.
    constant  "theorem1" (one-sided, the default), "theorem7" (the two-sided constant of the appendix's Theorem 7, used for
              the synthetic table), or "hoeffding" (closed form, no variance term).
    dispersion  if given, periods of equal size are the observations and their miss counts have at most this times the
              binomial variance (Proposition "bounded dispersion"); otherwise each score is an observation.
    eta       sufficiency gap: the period kernels lie within eta of the conditional laws (level + 2 eta).
    """

    def __init__(self, alpha: float, delta: float, costs, constant: str = "theorem1", dispersion: float | None = None,
                 eta: float = 0.0, mu_max: float = 0.5):
        if constant not in ("theorem1", "theorem7", "hoeffding"):
            raise ValueError("constant must be 'theorem1', 'theorem7' or 'hoeffding'")
        self.alpha, self.delta, self.costs, self.constant = alpha, delta, costs, constant
        self.dispersion, self.eta, self.mu_max = dispersion, eta, mu_max

    def certify(self, periods, **_) -> Certificate:
        P = core.as_periods(periods)
        J = len(P)
        c = _costs_for(self.costs, J)
        bb = core.period_sizes(P)
        L = math.log(1.0 / self.delta)
        a = self.alpha
        if self.dispersion is not None:
            b = core.equal_size(P)
            mu = core.solve_water_level(c, bb, lambda m: core.kappa2_dispersion(m, a, L, self.dispersion, float(b)), self.mu_max)
        elif self.constant == "hoeffding":
            mu = core.water_level_hoeffding(c, bb, L)
        elif self.constant == "theorem7":
            mu = core.solve_water_level(c, bb, lambda m: core.kappa2_two_sided(m, a, L), self.mu_max)
        else:
            mu = core.solve_water_level(c, bb, lambda m: core.kappa2_one_sided(m, a, L), self.mu_max)
        b0 = int(bb[0])
        if not np.isfinite(mu) or 2 * mu + 4 * self.eta >= a:
            return _abstain(1 - a, J, b0, water_level=mu)
        w = core.water_weights(mu, c)
        keep = np.where(w > 0)[0]
        x = np.concatenate([P[j] for j in keep])
        ww = np.concatenate([np.full(len(P[j]), w[j]) for j in keep])
        level = 1 - a + mu + 2 * self.eta
        return Certificate(True, core.weighted_quantile(x, ww, level), 1 - a, level, mu, w, b0, dict(costs=c))


class FixedWeights:
    """Any weights fixed in advance, certified at the margin of Theorem 1 (Corollary 1(a)): every rule "these weights at a
    raised level" is a certificate, for exactly the costs its margin leaves room for after noise.

    weights   per age (array, index 0 = the most recent period) or a function of the age; periods older than the array
              carry no weight.
    costs     as for WaterFilling.
    dispersion, period_length: Assumption 2 (period_length is taken from the data).
    qbar      bound on the miss probability on weighted periods (default alpha + max cost; 1 if only the averaged budget
              holds).
    """

    def __init__(self, alpha: float, delta: float, weights, costs, dispersion: float = 1.0, qbar: float | None = None,
                 max_margin: float | None = None):
        self.alpha, self.delta, self.weights, self.costs = alpha, delta, weights, costs
        self.dispersion, self.qbar = dispersion, qbar
        self.max_margin = alpha / 2 if max_margin is None else max_margin

    @classmethod
    def uniform_window(cls, alpha: float, delta: float, K: int, drift: float, **kw) -> "FixedWeights":
        """The last K periods with equal weight, costs k * drift."""
        return cls(alpha, delta, np.ones(K), lambda age: age * drift, **kw)

    def certify(self, periods, **_) -> Certificate:
        P = core.as_periods(periods)
        J = len(P)
        b = core.equal_size(P)
        if callable(self.weights):
            w = np.array([float(self.weights(age)) for age in range(J, 0, -1)])
        else:
            wa = np.asarray(self.weights, float)
            w = np.zeros(J)
            k = min(J, wa.size)
            w[J - k:] = wa[:k][::-1]
        c = _costs_for(self.costs, J)
        m = core.theorem1_margin(w, c, self.alpha, self.delta, self.dispersion, b, self.qbar)
        if m["margin"] >= self.max_margin:
            return _abstain(1 - self.alpha, J, b, **m)
        keep = np.where(w > 0)[0]
        level = 1 - self.alpha + m["margin"]
        q = core.weighted_quantile(np.concatenate([P[j] for j in keep]), np.repeat(w[keep], b), level)
        return Certificate(True, q, 1 - self.alpha, level, np.nan, w, b, m)


# --------------------------------------------------------------------------------------------------------------- stated costs
def _kappa2_stated(mu, alpha, L, phi, b, allowance, qbar, e_var=None):
    if allowance <= 0:
        return core.kappa2_dispersion(mu, alpha, L, phi, b)
    if e_var is None:
        return core.kappa2_allowance_bound(mu, alpha, L, phi, b, allowance, qbar)
    return core.kappa2_allowance(mu, alpha, L, phi, b, e_var, qbar)


@functools.lru_cache(maxsize=4096)
def _stated_water_level(n, b, alpha, L, drift, phi, allowance, qbar):
    """(mu, e_w, e_v, active) for a history of n periods, the allowance in the variance computed exactly from the weights
    (Proposition "dependence paid on average" (i)); the rule of the paper's fourth run."""
    cost = np.arange(n, 0, -1) * drift
    bb = np.full(n, float(b))
    if allowance == 0:
        mu = core.solve_water_level(cost, bb, lambda m: core.kappa2_dispersion(m, alpha, L, phi, float(b)))
        return (mu, 0.0, 0.0, int((mu > cost).sum())) if np.isfinite(mu) else (np.inf, 0.0, 0.0, 0)

    def solve(e):
        return core.solve_water_level(cost, bb, lambda m: core.kappa2_allowance(m, alpha, L, phi, b, e, qbar))
    mu = solve(0.0)
    if not np.isfinite(mu):
        return np.inf, 0.0, 0.0, 0
    v = np.clip(mu - cost, 0, None)
    e_v = allowance * math.sqrt(float((v ** 4).sum())) / float((v ** 2).sum())   # largest at the lower level
    mu = solve(e_v)
    if not np.isfinite(mu):
        return np.inf, 0.0, 0.0, 0
    v = np.clip(mu - cost, 0, None)
    return mu, allowance * math.sqrt(float((v ** 2).sum())) / float(v.sum()), e_v, int((v > 0).sum())


class StatedDrift:
    """The stated-drift certificate (Section 3.4): nothing is learned; the user states how far the law may move.

    The period k back costs k * drift. With periods of b scores as the observations, the user also states

      dispersion   phi: a period's miss count has at most phi times the binomial variance (shared shocks);
      label_gap    d: periods whose label differs (e.g. "the previous period's mean was above its 28-period median") are
                   displaced by at most d; the level rises by tau = d (1 - smallest label's share of the weight);
      allowance    sigma: what the past says beyond the label averages to at most sigma ||w||_2 / ||w||_1 (level + e_w);
      cycle        g: a period lies within g of its cycle (e.g. a week of P = 7 days); the level rises by
                   e_cyc = g sum_p |W_p / W - 1/P|, paid on the realised weights.

    Weights (mu - k drift)_+, so the window is mu / drift periods; the threshold is the weighted quantile at
    1 - alpha + mu + tau + e_w + e_cyc. The rule abstains when mu + tau + e_w + e_cyc reaches alpha / 2.
    On the event that the stated bounds hold for the weights in use, the threshold covers at least 1 - alpha of the target's
    cycle given its label, with probability 1 - delta.

    water_level  None: solved from the history length (the paper's Run S). A number: fixed in advance (e.g. by
                 :func:`plan_water_level`), then checked on the realised weights (the rules of the state account).
    log_confidence  L; log(1 / delta) by default.
    """

    def __init__(self, alpha: float, delta: float, drift: float, dispersion: float = 1.0, label_gap: float = 0.0,
                 allowance: float = 0.0, cycle: float = 0.0, cycle_length: int = 7, qbar: float = 1.0,
                 water_level: float | None = None, n_labels: int = 2, log_confidence: float | None = None):
        if drift < 0 or dispersion < 1:
            raise ValueError("drift must be >= 0 and dispersion >= 1")
        self.alpha, self.delta, self.drift, self.dispersion = alpha, delta, drift, dispersion
        self.label_gap, self.allowance, self.cycle, self.cycle_length = label_gap, allowance, cycle, cycle_length
        self.qbar, self.fixed_mu, self.n_labels = qbar, water_level, n_labels
        self.L = math.log(1.0 / delta) if log_confidence is None else log_confidence

    def certify(self, periods, labels: Sequence[int] | None = None, places: Sequence[int] | None = None, **_) -> Certificate:
        """periods: the past, oldest first, equal sizes. labels: each past period's label (needed if label_gap > 0).
        places: each past period's place in the cycle, e.g. day index mod 7 (needed if cycle > 0)."""
        P = core.as_periods(periods)
        J = len(P)
        b = core.equal_size(P)
        a = self.alpha
        for name, arr in (("labels", labels), ("places", places)):
            if arr is not None and len(arr) != J:
                raise ValueError(f"{name} must have one entry per past period ({J})")
        if self.fixed_mu is None:
            n = min(J, int(math.ceil(0.5 * a / self.drift)) + 1) if self.drift > 0 else J
            mu, e_w, e_v, active = _stated_water_level(n, b, a, self.L, self.drift, float(self.dispersion), float(self.allowance), float(self.qbar))
            if not np.isfinite(mu):
                return _abstain(1 - a, J, b, water_level=mu)
            v_act = np.clip(mu - np.arange(active, 0, -1) * self.drift, 0, None)
            V, k2 = b * float((v_act ** 2).sum()), np.nan
        else:
            mu = float(self.fixed_mu)
            v_all = np.clip(mu - np.arange(J, 0, -1) * self.drift, 0, None)
            active = int((v_all > 0).sum())
            if active == 0:
                return _abstain(1 - a, J, b, water_level=mu)
            v_act = v_all[J - active:]
            V = b * float((v_act ** 2).sum())
            k2 = _kappa2_stated(mu, a, self.L, self.dispersion, b, self.allowance, self.qbar)
            e_w = self.allowance * math.sqrt(float((v_act ** 2).sum())) / float(v_act.sum()) if self.allowance > 0 else 0.0
            e_v = np.nan
            if V < k2:
                return _abstain(1 - a, J, b, water_level=mu, V=V, kappa2=k2)
        tau = 0.0
        if self.label_gap > 0:
            if labels is None:
                raise ValueError("label_gap > 0 needs the past periods' labels")
            lab = np.asarray(labels)[len(labels) - active:].astype(int)
            tau = self.label_gap * (1.0 - min(float(v_act[lab == u].sum()) for u in range(self.n_labels)) / float(v_act.sum()))
        e_cyc = 0.0
        if self.cycle > 0:
            if places is None:
                raise ValueError("cycle > 0 needs the past periods' places in the cycle")
            e_cyc = self.cycle * imbalance(v_act, np.asarray(places)[len(places) - active:], self.cycle_length)
        details = dict(tau=tau, e_w=e_w, e_v=e_v, e_cyc=e_cyc, V=V, kappa2=k2)
        if mu + tau + e_w + e_cyc >= a / 2:
            return _abstain(1 - a, J, b, water_level=mu, **details)
        level = 1 - a + mu + tau + e_w + e_cyc
        q = core.weighted_quantile(np.concatenate(P[J - active:]), np.repeat(v_act, b), level)
        w = np.zeros(J)
        w[J - active:] = v_act
        return Certificate(True, q, 1 - a, level, mu, w, b, details)


def plan_water_level(alpha: float, dispersion: float, drift: float, delta: float = 0.1, share: float = 1.0,
                     n_states: int = 1, allowance: float = 0.0, extra: float = 0.0, period_length: int = 24,
                     qbar: float = 1.0, start: float = 0.005, step: float = 0.0005) -> float:
    """A water level fixed in advance: the smallest mu on a grid at which a state seen in a share `share` of periods meets
    V >= kappa^2 in expectation, provided mu + e + extra < alpha / 2 (e the allowance on those weights); nan otherwise.
    With n_states = K the confidence is log(K / delta), as Theorem 2 needs. `extra` reserves room for terms paid later
    (e.g. the cycle's)."""
    L = math.log(n_states / delta)
    horizon = int(math.ceil(0.5 * alpha / drift)) + 1 if drift > 0 else 100000
    k = np.arange(1, horizon + 1)
    b = period_length
    for mu in np.arange(start, alpha / 2, step):
        v = np.clip(mu - k * drift, 0, None)
        if b * share * float((v ** 2).sum()) >= _kappa2_stated(mu, alpha, L, dispersion, b, allowance, qbar):
            e = allowance * math.sqrt(float((v ** 2).sum())) / (math.sqrt(share) * float(v.sum())) if allowance > 0 else 0.0
            return float(mu) if mu + e + extra < alpha / 2 else np.nan
    return np.nan


class StateCertificate:
    """The certificate given a state (Theorem 2): the target's state is known when the period starts; only past periods in
    the same state carry weight, and the claim is coverage of the next period's law given its state, at a level that may
    differ by state.

    alphas, water_levels, dispersions: per state, fixed from what is known before the periods certified (see
    :meth:`plan`). Other inputs as for StatedDrift. The confidence is log(K / delta) for K states.
    """

    def __init__(self, alphas: Mapping, water_levels: Mapping, dispersions: Mapping, drift: float, delta: float = 0.1,
                 allowance: float = 0.0, cycle: float = 0.0, cycle_length: int = 7, qbar: float = 1.0, n_states: int = 2):
        self.alphas, self.water_levels, self.dispersions = dict(alphas), dict(water_levels), dict(dispersions)
        self.drift, self.delta, self.allowance, self.cycle, self.cycle_length = drift, delta, allowance, cycle, cycle_length
        self.qbar, self.n_states = qbar, n_states
        self.L = math.log(n_states / delta)

    @classmethod
    def plan(cls, shares: Mapping, dispersions: Mapping, drift: float, delta: float = 0.1, allowance: float = 0.0,
             extras: Mapping | None = None, alphas: Sequence[float] = (0.20, 0.25, 0.30, 0.35, 0.40), n_states: int = 2,
             period_length: int = 24, **kw) -> "StateCertificate":
        """Per state, the smallest alpha on the grid that a state seen in that share of periods can pay for, and its water
        level (Theorem 3's count); states that no alpha pays for are left out (the rule abstains there)."""
        al, mus = {}, {}
        for s, pi in shares.items():
            for a in alphas:
                mu = plan_water_level(a, dispersions[s], drift, delta, pi, n_states, allowance, (extras or {}).get(s, 0.0), period_length)
                if mu == mu:
                    al[s], mus[s] = a, mu
                    break
        return cls(al, mus, dispersions, drift, delta, allowance, n_states=n_states, **kw)

    def certify(self, periods, states: Sequence, target_state, places: Sequence[int] | None = None, **_) -> Certificate:
        """periods: the past, oldest first, equal sizes; states: each past period's state; target_state: the next period's."""
        P = core.as_periods(periods)
        J = len(P)
        b = core.equal_size(P)
        s = target_state
        if s not in self.alphas:
            return _abstain(np.nan, J, b, reason="no level stated for this state")
        a, mu, phi = self.alphas[s], self.water_levels[s], self.dispersions[s]
        st = np.asarray(states)
        if st.shape[0] != J or (places is not None and len(places) != J):
            raise ValueError("states (and places) need one entry per past period")
        v = np.clip(mu - np.arange(J, 0, -1) * self.drift, 0, None) * (st == s)
        keep = v > 0
        if not keep.any():
            return _abstain(1 - a, J, b, water_level=mu)
        V = b * float((v ** 2).sum())
        k2 = _kappa2_stated(mu, a, self.L, phi, b, self.allowance, self.qbar)
        e = self.allowance * math.sqrt(float((v ** 2).sum())) / float(v.sum()) if self.allowance > 0 else 0.0
        e_cyc = 0.0
        if self.cycle > 0:
            if places is None:
                raise ValueError("cycle > 0 needs the past periods' places in the cycle")
            e_cyc = self.cycle * imbalance(v[keep], np.asarray(places)[keep], self.cycle_length)
        details = dict(e_w=e, e_cyc=e_cyc, V=V, kappa2=k2)
        if V < k2 or mu + e + e_cyc >= a / 2:
            return _abstain(1 - a, J, b, water_level=mu, **details)
        level = 1 - a + mu + e + e_cyc
        idx = np.where(keep)[0]
        q = core.weighted_quantile(np.concatenate([P[j] for j in idx]), np.repeat(v[keep], b), level)
        return Certificate(True, q, 1 - a, level, mu, v, b, details)
