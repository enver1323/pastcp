"""What no rule can do: the counts and lower bounds of Sections 3.3 and 3.4.

These bound every rule that is valid over a class of worlds, not only the certificates of this package. Scores are
independent (b = 1) unless a period length is given; over periods with dispersion up to phi every lower bound holds with
b / phi in place of b (Proposition "dispersion lower bound").
"""
from __future__ import annotations

import math

import numpy as np

from . import core


def V(eps: float, costs, mult=None) -> float:
    """V(eps) = sum_k mult_k (eps - c_k)_+^2: the information within cost eps."""
    c = np.asarray(costs, float)
    m = np.ones_like(c) if mult is None else np.asarray(mult, float)
    return float(np.sum(m * np.clip(eps - c, 0, None) ** 2))


def what_past_is_needed(costs, alpha: float, delta: float, mult=None) -> dict:
    """Theorem 3 for observations with costs c_k (to the target).

    enough  the smallest eps with V(eps) >= 4(e-2)(alpha + eps) L and 2 eps < alpha: water-filling certifies a margin eps
            and over-covers by at most 2 eps (nan if none).
    needed  the largest eps <= alpha / 2 with V(eps) <= alpha (1 - alpha) L_delta / 4, where
            L_delta = log(1 / (4 delta (1 - delta))) (at least L / 2 for delta <= 1/16): every valid rule over-covers by
            2 eps / 3 at the stationary world with probability at least 1/2. Needs delta < 1/2.
    needed_pinsker  the same with V(eps) <= alpha (1 - alpha) / 4 and probability at least 1/2 - delta (the first form of
            the proof, which Theorems 4 and 6 use).
    """
    c = np.asarray(costs, float)
    m = np.ones_like(c) if mult is None else np.asarray(mult, float)
    L = math.log(1 / delta)
    enough = core.solve_water_level(c, m, lambda e: 4 * core.E2 * (alpha + e) * L, mu_max=alpha)
    enough = enough if np.isfinite(enough) and 2 * enough < alpha else np.nan
    def largest(target):
        if target <= 0:
            return 0.0
        e = core.solve_water_level(c, m, lambda _: target, mu_max=alpha)
        return min(e, alpha / 2) if np.isfinite(e) else alpha / 2
    pinsker = largest(alpha * (1 - alpha) / 4)
    needed = largest(alpha * (1 - alpha) * confidence_factor(delta) / 4) if delta < 0.5 else 0.0
    return dict(enough=enough, needed=needed, overcoverage_needed=2 * needed / 3, needed_pinsker=pinsker,
                overcoverage_needed_pinsker=2 * pinsker / 3)


def confidence_factor(delta: float) -> float:
    """L_delta = log(1 / (4 delta (1 - delta))) = 2 kl(1/2, delta): the confidence term of Theorem 3(b). It is at least
    log(1 / delta) / 2 for delta <= 1/16 and zero at delta = 1/2."""
    return math.log(1.0 / (4.0 * delta * (1.0 - delta)))


def observations_needed(eps: float, alpha: float, delta: float | None = None) -> float:
    """About alpha log(1/delta) / eps^2 observations within cost eps are needed for a margin eps (Theorem 3, up to
    constants; without delta, the count at a fixed confidence, alpha / eps^2)."""
    return alpha * (math.log(1 / delta) if delta is not None else 1.0) / eps ** 2


def oracle_rate(alpha: float, drift: float, delta: float | None = None) -> float:
    """Corollary 3(i): under drift at rate Delta per observation, over a history of at least eps / Delta steps, the
    certifiable error is of order (alpha log(1/delta) Delta)^(1/3) (without delta: at a fixed confidence)."""
    return (alpha * (math.log(1 / delta) if delta is not None else 1.0) * drift) ** (1.0 / 3.0)


def first_visit(alpha: float, nearest_cost: float) -> float:
    """Corollary 3(ii): with the nearest observation at cost c_min, every valid rule over-covers by 2/3 min(c_min, alpha/2)
    at the stationary world, with probability 1 - delta."""
    return 2.0 / 3.0 * min(nearest_cost, alpha / 2)


def resolution(alpha: float, period_length: int) -> float:
    """Theorem 4: with tau_b = sqrt(alpha (1 - alpha) / (4 b)), a rule that is honest over a class containing shifts of size
    tau <= min(tau_b, alpha / 2) in the last period over-covers by 2 tau / 3 at the stationary world with probability
    >= 1/2 - delta: data alone never certifies pooling below this resolution. Returns min(tau_b, alpha / 2)."""
    return min(math.sqrt(alpha * (1 - alpha) / (4 * period_length)), alpha / 2)


def no_adaptation(alpha: float, period_length: int, drift_bound: float) -> float:
    """Theorem 6(a): over all worlds with steps up to Delta_0, every honest rule over-covers by 2 h0 / 3 at the stationary
    world, h0 = min{(3 alpha (1 - alpha) Delta_0 / (4 b))^(1/3), alpha / 2}. Returns h0."""
    return min((3 * alpha * (1 - alpha) * drift_bound / (4 * period_length)) ** (1.0 / 3.0), alpha / 2)


def price_of_steadiness(alpha: float, period_length: int, drift: float, M: float, J: int) -> dict:
    """Theorem 6(b): at the linear-drift world, every rule honest over SD(M, ell) over-covers by 2 h / 3 with probability
    >= 1/2 - delta, h = m (M - 1) drift, m = min{J, floor((alpha / (2 b (M-1)^2 drift^2))^(1/3))}; valid when
    (J + 1) drift + h <= alpha / 2."""
    b = period_length
    m = min(J, int(math.floor((alpha / (2 * b * (M - 1) ** 2 * drift ** 2)) ** (1.0 / 3.0))))
    h = m * (M - 1) * drift
    return dict(m=m, h=h, overcoverage=2 * h / 3, applies=bool(m >= 1 and (J + 1) * drift + h <= alpha / 2))
