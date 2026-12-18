import math

import numpy as np
import pytest
from scipy.special import ndtr, ndtri

from whatpast import FixedWeights, StatedDrift, core


def test_weighted_quantile_matches_order_statistic_for_equal_weights():
    rng = np.random.default_rng(0)
    x = rng.standard_normal(999)
    for level in (0.1, 0.5, 0.8, 0.9):
        q = core.weighted_quantile(x, np.ones_like(x), level)
        assert np.mean(x <= q) >= level - 1e-12
        assert np.mean(x < q) < level
    assert core.weighted_quantile(x, np.ones_like(x), 1.0) == np.inf


def test_water_level_is_the_smallest_level_that_pays():
    costs = np.arange(200, 0, -1) * 1e-4
    mult = np.full(200, 24.0)
    k2 = lambda m: core.kappa2_one_sided(m, 0.2, math.log(10))
    mu = core.solve_water_level(costs, mult, k2)
    V = lambda m: float(np.sum(mult * np.clip(m - costs, 0, None) ** 2))
    assert V(mu) >= k2(mu)
    assert V(mu - 1e-6) < k2(mu - 1e-6)


def test_hoeffding_closed_form_agrees_with_bisection():
    costs = np.sort(np.random.default_rng(1).random(50) * 0.05)[::-1]
    mult = np.ones(50) * 100
    L = math.log(10)
    a = core.water_level_hoeffding(costs, mult, L)
    b = core.solve_water_level(costs, mult, lambda m: 0.5 * L)
    assert a == pytest.approx(b, abs=1e-8)


def test_stated_drift_window_of_section_3_4():
    """Section 3.4: b = 24, alpha = 0.2, phi = 2, no allowance, Delta = 3e-4 gives 155 periods and mu = 0.047."""
    P = [np.zeros(24) + i * 1e-9 for i in range(2000)]
    c = StatedDrift(0.2, 0.1, 3e-4, dispersion=2.0).certify(P)
    assert c.window == 155
    assert round(c.water_level, 3) == 0.047


@pytest.mark.parametrize("T,mu,window", [(90, 0.071, 236), (365, 0.076, 254)])
def test_many_targets_remark(T, mu, window):
    """Remark "many targets": at delta / T the water level rises to 0.071 on 236 days (a quarter) and 0.076 on 254 (a year)."""
    P = [np.zeros(24) for _ in range(2000)]
    c = StatedDrift(0.2, 0.1 / T, 3e-4, dispersion=2.0).certify(P)
    assert round(c.water_level, 3) == mu
    assert c.window == window


def test_theorem1_margin_of_the_direct_check():
    """The appendix's direct check: days of 24 scores sharing a Gaussian shock (variance share 0.06) and drifting by 0.001
    sd a day; uniform windows of 28, 56 and 112 days get margins 0.059, 0.046 and 0.042, all by the Bernstein radius."""
    tau2, eta, b, a, delta = 0.06, 0.001, 24, 0.2, 0.1
    zp, se = float(ndtri(0.8)), math.sqrt(1 - tau2)
    gx, gw = np.polynomial.hermite_e.hermegauss(80)
    gw = gw / gw.sum()

    def disp(off):
        pc = ndtr((off - math.sqrt(tau2) * gx) / se)
        G = float((gw * pc).sum())
        var = float((gw * (pc - G) ** 2).sum()) + float((gw * pc * (1 - pc)).sum()) / b
        return b * var / (G * (1 - G))
    for K, expected in ((28, 0.059), (56, 0.046), (112, 0.042)):
        k = np.arange(1, K + 1)
        costs = ndtr(zp + k * eta) - 0.8
        phi = max(disp(zp + kk * eta) for kk in k)
        m = core.theorem1_margin(np.ones(K), costs, a, delta, phi, b)
        assert round(m["margin"], 3) == expected
        assert m["branch"] == "Bernstein"


def test_fixed_weights_window_uses_theorem1():
    rng = np.random.default_rng(2)
    P = [rng.standard_normal(24) for _ in range(300)]
    rule = FixedWeights.uniform_window(0.2, 0.1, 56, 1e-4, dispersion=2.0)
    c = rule.certify(P)
    m = core.theorem1_margin(np.ones(56), np.arange(1, 57) * 1e-4, 0.2, 0.1, 2.0, 24)
    assert c.certified and c.window == 56
    assert c.margin == pytest.approx(m["margin"])


def test_corollary1_window_and_tolerance():
    kap = core.kappa(0.1, 0.1)
    u = core.uniform_window_for_drift(1e-5, kap)
    assert u["margin"] / u["water_filling_margin"] == pytest.approx(1.5 / 3 ** (1 / 3))   # 4% above water-filling
    t = core.drift_tolerance(u["margin"], kap)
    assert t["drift"] >= 1e-5 * (1 - 1e-9)
