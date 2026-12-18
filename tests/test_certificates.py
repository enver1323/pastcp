import numpy as np
import pytest

from whatpast import (SDWF, SDWFPlus, StateCertificate, StatedDrift, WaterFilling, baselines, bounds, plan_water_level,
                      plugins, run_online, simulate, summary)


def _fail_rate(rule_factory, world, R=150, J=60, b=200, seed=0, alpha=0.1):
    rng = np.random.default_rng(seed)
    fails = 0
    for _ in range(R):
        P, m = simulate.simulate_past(world, J, b, rng)
        c = rule_factory(m).certify(P)
        fails += simulate.coverage_given_past(c.threshold, m[-1]) < 1 - alpha
    return fails / R


@pytest.mark.parametrize("world", ["stationary", "steady", "oscillating"])
def test_water_filling_with_true_costs_is_valid(world):
    rate = _fail_rate(lambda m: WaterFilling(0.1, 0.1, simulate.true_costs(m)), world)
    assert rate <= 0.1 + 3 * np.sqrt(0.09 / 150)


def test_split_conformal_fails_under_steady_drift():
    rng = np.random.default_rng(3)
    covs = []
    for _ in range(50):
        P, m = simulate.simulate_past("steady", 100, 1000, rng)
        covs.append(simulate.coverage_given_past(baselines.split_conformal(P, 0.1), m[-1]))
    assert np.mean(np.array(covs) < 0.9) > 0.9


def test_sdwf_plus_valid_under_steady_drift():
    rate = _fail_rate(lambda m: SDWFPlus(0.1, 0.1), "steady", J=100, b=1000, R=40)
    assert rate <= 0.1


def test_sdwf_runs_and_reports_its_rate():
    P, _ = simulate.simulate_past("steady", 100, 1000, np.random.default_rng(4))
    c = SDWF(0.1, 0.1).certify(P)
    assert c.certified and c.details["rate"] > 0 and c.window <= 100


def test_stated_drift_needs_labels_for_a_gap():
    P = [np.random.default_rng(i).standard_normal(24) for i in range(300)]
    with pytest.raises(ValueError):
        StatedDrift(0.2, 0.1, 3e-4, label_gap=0.05).certify(P)


def test_stated_drift_pays_label_and_cycle_terms():
    rng = np.random.default_rng(5)
    P = [rng.standard_normal(24) for _ in range(400)]
    labels = plugins.previous_level_labels(P)
    places = np.arange(400) % 7
    plain = StatedDrift(0.2, 0.1, 3e-4, dispersion=2.0).certify(P)
    rich = StatedDrift(0.2, 0.1, 3e-4, dispersion=2.0, label_gap=0.05, allowance=0.05, cycle=0.03).certify(P, labels=labels, places=places)
    assert rich.certified
    d = rich.details
    assert d["tau"] > 0 and d["e_w"] > 0 and d["e_cyc"] >= 0
    assert rich.level == pytest.approx(0.8 + rich.water_level + d["tau"] + d["e_w"] + d["e_cyc"])
    assert rich.level > plain.level


def test_stated_drift_abstains_when_drift_is_too_large():
    P = [np.zeros(24) for _ in range(2000)]
    assert not StatedDrift(0.2, 0.1, 5e-3, dispersion=2.0).certify(P).certified


def test_fixed_water_level_checks_the_realised_weights():
    mu = plan_water_level(0.2, 2.0, 3e-4, 0.1, allowance=0.05)
    rule = StatedDrift(0.2, 0.1, 3e-4, dispersion=2.0, allowance=0.05, water_level=mu)
    short = rule.certify([np.zeros(24) for _ in range(20)])
    long = rule.certify([np.zeros(24) + 1e-9 * i for i in range(400)])
    assert not short.certified and long.certified and long.water_level == mu


def test_state_certificate_uses_same_state_periods_only():
    rng = np.random.default_rng(6)
    n = 900
    states = rng.random(n) < 0.2
    P = [rng.standard_normal(24) * (2.0 if s else 1.0) for s in states]
    rule = StateCertificate.plan({False: 0.8, True: 0.2}, {False: 2.0, True: 2.0}, 3e-4, allowance=0.05)
    past, st = P[:-1], states[:-1]
    for target in (False, True):
        c = rule.certify(past, st, target)
        if c.certified:
            assert np.all(c.weights[st != target] == 0)
            assert c.promise == 1 - rule.alphas[target]
    assert rule.alphas[True] >= rule.alphas[False]


def test_run_online_and_summary():
    rng = np.random.default_rng(7)
    P = [rng.standard_normal(24) for _ in range(500)]
    df = run_online(P, StatedDrift(0.2, 0.1, 3e-4, dispersion=2.0), start=200)
    s = summary(df, 200, 0.8)
    assert len(df) == 300 and s["certified"] == 1.0 and s["coverage"] > 0.8


def test_bounds_are_ordered():
    costs = np.arange(5000, 0, -1) * 1e-6
    t = bounds.what_past_is_needed(costs, 0.1, 0.1)
    assert t["needed"] <= t["enough"]
    assert bounds.price_of_steadiness(0.1, 1000, 1e-4, 2.0, 100)["applies"]
    assert bounds.resolution(0.1, 1000) == pytest.approx(np.sqrt(0.09 / 4000))


def test_lower_bound_confidence():
    # Theorem 3(b) with the binary divergence: the needed count grows with log(1/delta); the Pinsker form does not
    assert bounds.confidence_factor(0.1) == pytest.approx(np.log(1 / 0.36))
    assert bounds.confidence_factor(1 / 16) >= np.log(16) / 2
    costs = np.arange(5000, 0, -1) * 1e-6
    a = bounds.what_past_is_needed(costs, 0.1, 0.1)
    b = bounds.what_past_is_needed(costs, 0.1, 0.001)
    assert a["needed_pinsker"] == pytest.approx(b["needed_pinsker"])
    assert b["needed"] > a["needed"] >= a["needed_pinsker"]
    assert b["needed"] <= b["enough"]
    assert bounds.resolution(0.1, 1) == pytest.approx(0.05)          # the cap alpha / 2 of Theorem 4
    assert bounds.oracle_rate(0.1, 1e-4, 0.01) > bounds.oracle_rate(0.1, 1e-4)
