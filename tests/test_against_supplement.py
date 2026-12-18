"""Equality with the paper's own experiment code, on random inputs.

Runs only when WHATPAST_SUPPLEMENT points to the folder of the supplement's code (whatpast_experiments.py, stated_drift.py,
confirmation4.py); the state-account checks also need WHATPAST_ADDITIONS (revision_state_menu.py).
"""
import math
import os
import sys

import numpy as np
import pytest

from whatpast import SDWF, SDWFPlus, StateCertificate, StatedDrift, WaterFilling, baselines, core, forecast, local_guard, plugins
from whatpast import plan_water_level

SUPP = os.environ.get("WHATPAST_SUPPLEMENT")
ADD = os.environ.get("WHATPAST_ADDITIONS")
pytestmark = pytest.mark.skipif(not SUPP, reason="set WHATPAST_SUPPLEMENT to the supplement's code folder")

if SUPP:
    sys.path.insert(0, os.path.abspath(SUPP))
    import confirmation4 as C4                      # noqa: E402
    import stated_drift as SD                       # noqa: E402
    import whatpast_experiments as W                # noqa: E402


def _days(seed, n=420, b=24, drift=2e-4, shock=0.3):
    rng = np.random.default_rng(seed)
    e = rng.standard_normal(n) * shock
    return [np.abs(1 + drift * i + e[i] + rng.standard_normal(b)) for i in range(n)]


def _synthetic(seed, world="steady", J=100, b=1000):
    rng = np.random.default_rng(seed)
    m = W.paths(world, J, rng)
    return [m[k] + rng.standard_normal(b) for k in range(J)], m


@pytest.mark.parametrize("seed", range(3))
def test_water_filling_theorem7(seed):
    P, m = _synthetic(seed)
    from scipy.special import ndtr
    costs = 2 * ndtr(np.abs(m[:-1] - m[-1]) / 2) - 1
    q, mu = W.wf_threshold(P, costs, 0.1, 0.1)
    c = WaterFilling(0.1, 0.1, costs, constant="theorem7").certify(P)
    assert c.threshold == q and c.water_level == mu


@pytest.mark.parametrize("seed,hoeffding", [(0, False), (1, True), (2, False)])
def test_sdwf(seed, hoeffding):
    P, _ = _synthetic(seed)
    q = W.sd_wf(P, 0.1, 0.1, M=2.0, hoeffding=hoeffding)
    assert SDWF(0.1, 0.1, M=2.0, hoeffding=hoeffding).certify(P).threshold == q


@pytest.mark.parametrize("world", ["steady", "stationary", "random walk"])
def test_sdwf_plus_scores(world):
    P, _ = _synthetic(4, world)
    q, info = W.sd_wf_plus(P, 0.1, 0.1, M=2.0, return_info=True)
    c = SDWFPlus(0.1, 0.1, M=2.0).certify(P)
    assert c.threshold == q
    if np.isfinite(q):
        assert c.water_level == info["mu"] and c.details["share"] == info["share"]


@pytest.mark.parametrize("kw", [dict(phi=2.0), dict(phi=1.5, labels=True, gap=0.02), dict(unit_period=True), dict(eta=0.005)])
def test_sdwf_plus_days(kw):
    args = dict(kw)
    if args.get("unit_period"):
        rng = np.random.default_rng(11)
        S = [rng.standard_normal(5) for _ in range(4000)]        # many short periods: each counts once
    elif args.get("labels"):
        S = _days(5, n=1500, drift=2e-5, shock=0.1)
    else:
        S = _days(5, n=700)
    labels = plugins.previous_level_labels(S)
    lab = labels if args.pop("labels", False) else None
    phi, gap = args.pop("phi", None), args.pop("gap", 0.0)
    q, info = W.sd_wf_plus(S, 0.2, 0.1, M=2.0, return_info=True, phi=phi, labels=lab, gap=gap, **args)
    c = SDWFPlus(0.2, 0.1, M=2.0, dispersion=phi, label_gap=gap, **args).certify(S, labels=lab)
    assert np.isfinite(q), "the case must certify, so that the comparison is not between two abstentions"
    assert c.threshold == q
    if np.isfinite(q):
        assert c.level == pytest.approx(1 - 0.2 + info["mu"] + 2 * args.get("eta", 0.0) + info["tau"])
        g = W.local_guard(S, info["rate"], 4 * info["active"], info["share"], 0.05, phi=phi)
        assert local_guard(S, info["rate"], 4 * info["active"], info["share"], 0.05, phi=phi) == g


@pytest.mark.parametrize("sig", [0.0, 0.05])
def test_stated_drift_is_the_fourth_runs_rule(sig):
    S = _days(6)
    lab = plugins.previous_level_labels(S)
    phi, gap = C4.stated(S, lab, 0.2)
    assert (phi, gap) == plugins.stated_from_burn_in(S[:180], lab[:180], 0.2)
    rule = StatedDrift(0.2, 0.1, 3e-4, dispersion=phi, label_gap=gap, allowance=sig)
    for i in (180, 250, 333, 419):
        q, info = SD.wf_day(S[:i], 0.2, 0.1, 3e-4, lab[:i], phi, gap, sig)
        c = rule.certify(S[:i], labels=lab[:i])
        assert c.threshold == q
        if np.isfinite(q):
            assert c.level == info["level"] and c.window == info["active"]


def test_plugins():
    S = _days(7)
    lab = plugins.previous_level_labels(S)
    means = np.array([s.mean() for s in S])
    assert list(lab) == [W._level_label(means, d) for d in range(len(S))]
    assert plugins.dispersion(S) == W.dispersion(S)
    assert plugins.label_gap(S, lab, 0.2) == W.label_gap(S, lab, 0.2)


def test_baselines():
    P, _ = _synthetic(8, J=60, b=200)
    x = np.concatenate(P)
    assert baselines.split_conformal(P, 0.1) == W.split_q(x, 0.1)
    assert baselines.pac_split(x, 0.1, 0.1) == W.pac_q(x, 0.1, 0.1)
    assert baselines.nexcp(P, 0.1) == W.nexcp_q(P, 0.1)
    assert baselines.nexcp_scores(P, 0.1) == W.nexcp_obs(P, 0.1)
    assert baselines.lepski_window(P, 0.1, 0.1) == W.lepski_q(P, 0.1, 0.1)
    thr, _ = baselines.aci_periods(P, 0.1, gamma=0.01, K=5, update="mean", quantile_method="higher", low=-np.inf)
    assert thr[-1] == W.aci_path(P, 0.1, 0.01, w=5)


def test_forecaster():
    rng = np.random.default_rng(9)
    A = np.abs(rng.standard_normal((24 * 260, 6))).cumsum(0) % 50
    total = A.sum(1)
    S1 = C4.scores(A, total, 2)
    S2 = forecast.column_scores(A, 2)
    assert len(S1) == len(S2) and all(np.array_equal(a, b) for a, b in zip(S1, S2))


@pytest.mark.skipif(not ADD, reason="set WHATPAST_ADDITIONS to the folder with revision_state_menu.py")
def test_state_account_rules():
    sys.path.insert(0, os.path.abspath(ADD))
    import revision_state_menu as M
    M.load_helpers(SUPP)
    S = _days(10, n=700)
    inp = M.series_inputs(S)
    bad = inp["bad"]
    assert np.array_equal(bad, plugins.bad_day_states(S))
    assert inp["g"] == plugins.cycle_amplitude(S[:180])
    assert inp["mu_p"] == plan_water_level(0.2, inp["phi"], 3e-4, 0.1, allowance=0.05) or (inp["mu_p"] != inp["mu_p"])
    mu_p = inp["mu_p"] if inp["mu_p"] == inp["mu_p"] else 0.064
    c0 = plugins.stated_offsets(S[:180], bad[:180], 0.8 + mu_p, state_values=(False, True))
    assert all((c0[s] == inp["c0"][s]) or (c0[s] != c0[s] and inp["c0"][s] != inp["c0"][s]) for s in (False, True))
    for s in (False, True):
        assert plugins.state_dispersion(S[:180], bad[:180], s, inp["phi"], first=29) == inp["phis"][s] or inp["phis"][s] != inp["phis"][s]
    places = np.arange(len(S)) % 7
    extras = {}
    for s in (False, True):
        sel = bad[29:180] == s
        extras[s] = inp["g"] * (M.imbalance(np.ones(int(sel.sum())), (np.arange(29, 180) % 7)[sel]) if sel.sum() else 1.0)
    shares = {s: max(float(np.mean(bad[29:180] == s)), 1e-3) for s in (False, True)}
    rule_s = StateCertificate.plan(shares, inp["phis"], 3e-4, 0.1, allowance=0.05, extras=extras, cycle=inp["g"])
    for s in (False, True):
        a, mu = inp["stated"][s]
        assert (rule_s.alphas.get(s), rule_s.water_levels.get(s)) == ((a, mu) if a == a else (None, None))
    pooled = StatedDrift(0.2, 0.1, 3e-4, dispersion=inp["phi"], allowance=0.05, cycle=inp["g"], water_level=inp["mu_p"])
    d = M.run_series(S, 0)
    n_pooled, n_state = 0, {False: 0, True: 0}
    for i in range(181, len(S)):                       # every day after the burn-in
        row = d[d.day == i].iloc[0]
        c = pooled.certify(S[180:i], places=places[180:i])
        assert c.certified == bool(row.pooled_cert)
        if c.certified:
            n_pooled += 1
            assert c.level == pytest.approx(row.pooled_level, abs=1e-12) and c.covers(S[i]) == row.pooled_cov
        cs = rule_s.certify(S[180:i], bad[180:i], bool(bad[i]), places=places[180:i])
        assert cs.certified == bool(row.state_cert)
        if cs.certified:
            n_state[bool(bad[i])] += 1
            assert cs.level == pytest.approx(row.state_level, abs=1e-12) and cs.covers(S[i]) == row.state_cov
    assert n_pooled > 100 and min(n_state.values()) > 10
