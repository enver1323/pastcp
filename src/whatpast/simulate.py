"""The synthetic worlds of the paper, where coverage given the past can be computed exactly.

Scores of period j are N(m_j, 1), i.i.d. within a period; the target is period J + 1. Coverage of a threshold q given the
past is Phi(q - m_{J+1}).
"""
from __future__ import annotations

import numpy as np
from scipy.special import ndtr

WORLDS = ("stationary", "steady", "oscillating", "random walk", "late break")


def mean_path(world: str, J: int, rng: np.random.Generator | None = None) -> np.ndarray:
    """Means m_1..m_{J+1}. steady: 0.005 j; oscillating: 0.25 sin(2 pi j / 20); random walk: steps N(0, 0.01^2);
    late break: a shift of 0.3 in the target period only."""
    j = np.arange(1, J + 2)
    if world == "stationary":
        return np.zeros(J + 1)
    if world == "steady":
        return 0.005 * j
    if world == "oscillating":
        return 0.25 * np.sin(2 * np.pi * j / 20)
    if world == "random walk":
        rng = rng or np.random.default_rng()
        return np.cumsum(0.01 * rng.standard_normal(J + 1))
    if world == "late break":
        m = np.zeros(J + 1)
        m[-1] = 0.3
        return m
    raise ValueError(f"unknown world {world!r}; one of {WORLDS}")


def simulate_past(world: str, J: int = 100, b: int = 1000, rng: np.random.Generator | None = None):
    """(periods, means): J past periods of b scores and the J + 1 means (the last is the target's)."""
    rng = rng or np.random.default_rng()
    m = mean_path(world, J, rng)
    return [m[k] + rng.standard_normal(b) for k in range(J)], m


def true_costs(means: np.ndarray) -> np.ndarray:
    """Exact Kolmogorov distance of each past period's law to the target's: 2 Phi(|m_j - m_{J+1}| / 2) - 1."""
    return 2 * ndtr(np.abs(means[:-1] - means[-1]) / 2) - 1


def coverage_given_past(threshold: float, target_mean: float) -> float:
    """Phi(q - m_{J+1}); 1 for an infinite threshold."""
    return float(ndtr(threshold - target_mean)) if np.isfinite(threshold) else 1.0
